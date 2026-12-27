"""Local syllabus QA using BM25 and a llama.cpp CPU server."""
import argparse
import collections
import json
import math
import os
from pathlib import Path
import re
import socket
import subprocess
import threading
import time
import urllib.request

import psutil

ROOT = Path(__file__).resolve().parents[1]
STOP = set("a an the is are of to in for and or on what which how many does do from with by be can all as at it its".split())


def tokens(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]


class Retriever:
    def __init__(self):
        pages = json.loads((ROOT / "data/pages.json").read_text(encoding="utf-8"))
        self.chunks = []
        for page in pages:
            words = page["text"].split()
            for start in range(0, len(words), 145):
                text = " ".join(words[start:start + 170])
                if len(text) >= 45:
                    self.chunks.append((page["page"], text))
        self.counts = [collections.Counter(tokens(t)) for _, t in self.chunks]
        self.lengths = [sum(c.values()) for c in self.counts]
        self.avg = sum(self.lengths) / len(self.lengths)
        df = collections.Counter(w for c in self.counts for w in c)
        n = len(self.counts)
        self.idf = {w: math.log(1 + (n - f + .5) / (f + .5)) for w, f in df.items()}

    def search(self, question, k):
        terms = set(tokens(question))
        scores = []
        for i, c in enumerate(self.counts):
            norm = 1.2 * (.25 + .75 * self.lengths[i] / self.avg)
            score = sum(self.idf.get(w, 0) * c[w] * 2.2 / (c[w] + norm)
                        for w in terms if c[w])
            scores.append((score, i))
        ranked = sorted(scores, key=lambda x: (-x[0], x[1]))
        return [{"page": self.chunks[i][0], "text": self.chunks[i][1], "score": round(s, 3)}
                for s, i in ranked[:k] if s > 0]


class LocalModel:
    def __init__(self, server, model):
        self.server, self.model = str(server), str(model)
        self.proc = None
        self.peak_mb = 0
        self.stop_event = threading.Event()

    def __enter__(self):
        if not Path(self.server).is_file() or not Path(self.model).is_file():
            raise FileNotFoundError("Run setup.py first or provide --server and --model.")
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        self.url = f"http://127.0.0.1:{port}"
        self.proc = subprocess.Popen(
            [self.server, "-m", self.model, "--host", "127.0.0.1", "--port", str(port),
             "--ctx-size", "4096", "--threads", str(min(4, os.cpu_count() or 2)),
             "--n-gpu-layers", "0"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.monitor = threading.Thread(target=self._monitor, daemon=True)
        self.monitor.start()
        deadline = time.monotonic() + 180
        while time.monotonic() < deadline:
            if self.proc.poll() is not None:
                self.__exit__(None, None, None)
                raise RuntimeError("llama-server exited. Check runtime and model compatibility.")
            try:
                with urllib.request.urlopen(self.url + "/health", timeout=2) as response:
                    if response.status == 200:
                        return self
            except OSError:
                time.sleep(.5)
        self.__exit__(None, None, None)
        raise TimeoutError("Local model did not start within 180 seconds.")

    def _monitor(self):
        while not self.stop_event.is_set():
            try:
                p = psutil.Process(self.proc.pid)
                rss = sum(x.memory_info().rss for x in [p] + p.children(recursive=True))
                self.peak_mb = max(self.peak_mb, rss / 1024 ** 2)
            except (psutil.Error, AttributeError):
                pass
            self.stop_event.wait(.1)

    def answer(self, question, passages):
        context = "\n\n".join(f"[p.{p['page']}] {p['text']}" for p in passages)
        system = ("Answer using only the supplied syllabus passages. Return a JSON object "
                  "with answer and page. The page is the integer shown on the supporting "
                  "passage. If the answer is absent, set answer to Not found in the document "
                  "and page to 0. Keep the answer short.")
        schema = {"type": "object", "properties": {
            "answer": {"type": "string"},
            "page": {"type": "integer", "enum": [0] + sorted({p["page"] for p in passages})}},
            "required": ["answer", "page"], "additionalProperties": False}
        body = json.dumps({"model": "local", "temperature": 0, "max_tokens": 180,
                           "response_format": {"type": "json_object", "schema": schema},
                           "messages": [{"role": "system", "content": system},
                                        {"role": "user", "content": f"Passages:\n{context}\n\nQuestion: {question}"}]}).encode()
        req = urllib.request.Request(self.url + "/v1/chat/completions", data=body,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=180) as response:
            raw = json.load(response)["choices"][0]["message"]["content"].strip()
        try:
            result = json.loads(raw)
            answer = result["answer"].strip().rstrip(".")
            page = int(result["page"])
        except (ValueError, KeyError, TypeError):
            return "Not found in the document."
        if page and page in {p["page"] for p in passages}:
            return f"{answer} [p.{page}]"
        return "Not found in the document."

    def __exit__(self, *_):
        self.stop_event.set()
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait()


def paths(parser):
    parser.add_argument("--server", default=str(ROOT / ".runtime/llama/llama-server.exe"))
    parser.add_argument("--model", default=str(ROOT / ".runtime/model.gguf"))


def main():
    parser = argparse.ArgumentParser()
    paths(parser)
    parser.add_argument("--top-k", type=int, default=1, choices=range(1, 6))
    parser.add_argument("--question")
    args = parser.parse_args()
    retrieval = Retriever()
    with LocalModel(args.server, args.model) as model:
        while True:
            question = args.question or input("Question (blank to exit): ").strip()
            if not question:
                break
            passages = retrieval.search(question, args.top_k)
            print(model.answer(question, passages))
            for p in passages:
                print(f"PDF page {p['page']}: {p['text'][:250]}…")
            if args.question:
                break


if __name__ == "__main__":
    main()
