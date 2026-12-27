"""Download pinned Windows x64 CPU runtime and model once."""
import hashlib
import os
from pathlib import Path
import platform
import shutil
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parent
RUNTIME = ROOT / ".runtime"
ASSETS = [
    ("llama.zip", "https://github.com/ggml-org/llama.cpp/releases/download/b13729/llama-b13729-bin-win-cpu-x64.zip",
     "3b6294cce190079e62d8d331557991d0ce88108451f1d34b4b187679eb6e1f4a"),
    ("model.gguf", "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf",
     "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db"),
]


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main():
    if platform.system() != "Windows" or platform.machine().lower() not in ("amd64", "x86_64"):
        raise SystemExit("This setup targets Windows x64. On other systems supply a llama-server build and GGUF with --server and --model.")
    RUNTIME.mkdir(exist_ok=True)
    for name, url, expected in ASSETS:
        target = RUNTIME / name
        if target.exists() and digest(target) == expected:
            continue
        temporary = RUNTIME / (name + ".part")
        print(f"Downloading {name} ...", flush=True)
        req = urllib.request.Request(url, headers={"User-Agent": "campus-assistant-setup"})
        with urllib.request.urlopen(req, timeout=180) as source, temporary.open("wb") as dest:
            shutil.copyfileobj(source, dest)
        if digest(temporary) != expected:
            temporary.unlink()
            raise SystemExit(f"Checksum mismatch for {name}.")
        os.replace(temporary, target)
    with zipfile.ZipFile(RUNTIME / "llama.zip") as archive:
        archive.extractall(RUNTIME / "llama")
    if not (RUNTIME / "llama/llama-server.exe").is_file():
        raise SystemExit("Runtime archive did not contain the expected executable.")
    print("Local runtime and model ready.")


if __name__ == "__main__":
    main()
