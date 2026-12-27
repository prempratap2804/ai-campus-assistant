# Campus Syllabus Assistant

A local question-answering demo over the 147-page Pondicherry University B.Tech AI and Data Science syllabus. It retrieves passages with BM25 and answers using Qwen2.5 0.5B Instruct through llama.cpp. Each answer includes a PDF page reference or an abstention.

## Start on Windows x64

Install Python 3.11 or newer and use PowerShell from this folder. The first setup needs internet access for approximately 520 MB of model and runtime downloads plus Python dependencies. Subsequent runs work offline. Download speed determines whether setup finishes within ten minutes.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe setup.py
.\.venv\Scripts\python.exe src/assistant.py
```

Ask a question such as “How many semesters does the regular B.Tech programme span?” Type an empty line to exit. To run one question directly, use

```powershell
.\.venv\Scripts\python.exe src/assistant.py --question "What is the minimum aggregate percentage for general academic-stream admission?"
```

The setup downloads pinned files and checks their SHA-256 hashes. The model is approximately 0.6 billion parameters and published under Apache 2.0. The CPU runtime starts on the laptop and closes when the assistant exits. No paid API or cloud inference is used.

## Evaluate

```powershell
.\.venv\Scripts\python.exe src/evaluate.py
.\.venv\Scripts\python.exe src/score_universities.py
.\.venv\Scripts\python.exe src/test_assistant.py
```

Evaluation runs the same 25 questions twice, changing only the number of retrieved passages from one to three. It writes fresh results and automatic summaries. The included reviewed results and summaries describe the recorded run. Review new answers manually before reporting unsupported claims. The review script is locked to the recorded results.

The recorded run achieved 52% reviewed accuracy with one passage and 48% with three. Mean response times were 1.636 and 3.033 seconds respectively. Peak sampled server memory was 774.5 MiB across both runs. Unsupported claim rates were 20% and 40%. See [reviewed results](evaluation/reviewed_results.csv) and [failure notes](docs/evaluation-notes.md).

## Files

- `data/syllabus.pdf` and `data/pages.json` contain the source and page-indexed text.
- `src/assistant.py` runs retrieval and local inference.
- `evaluation/questions.json` contains the 25 questions and reference criteria.
- `evaluation/results.csv` contains both measured runs. `reviewed_results.csv` adds manual judgments.
- `universities/ranking.csv` contains 25 scored universities and source links.
- `docs/pitch.md` contains the three-minute narration and demo plan.
- `docs/demo.mp4` contains a narrated demonstration using recorded outputs.
- `docs/project-note.md` contains the one-page project note.

## Sources and limitations

The [Pondicherry University syllabus](https://www.pondiuni.edu.in/wp-content/uploads/2024/04/Syllabus_Affiliated_Eng_B.Tech_.-Artificial-Intelligence-Data-Science-2022-23-Revised-on-17042024.pdf) is for the 2022–23 curriculum. Page references use the PDF viewer page count, starting at 1. The document’s printed numbers differ.

The [Qwen model](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF) and [llama.cpp](https://github.com/ggml-org/llama.cpp/releases/tag/b13729) are downloaded separately. For other operating systems, supply a compatible llama-server executable and GGUF via `--server` and `--model`.

University scores use [NIRF 2025 University rankings](https://www.nirfindia.org/Rankings/2025/UniversityRanking.html) and linked university programme pages. The score is 80% of the NIRF score plus up to 20 points for AI teaching evidence. A named AI, ML or data science degree or specialization earns 20 points. A computing curriculum with AI or ML courses earns 10. This is a shortlist for outreach, with campus-level readiness and procurement needs still unverified. See [scoring notes](universities/method.md).

The small model can misread tables and cite irrelevant pages. A citation alone does not establish correctness. The demo uses synthetic narration and recorded evaluation answers. Review the video and replace the narration with your own voice if your submission requires it.

## Troubleshooting

If setup fails, check internet access and rerun it. A checksum mismatch stops setup. If the server cannot start, check that Windows x64 is supported and the runtime files remain together. Close other memory-heavy applications if the model cannot load. Run `python src/extract.py` only when rebuilding the included page index.
