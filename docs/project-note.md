# Project note

## Tools

Python, pypdf and a page-indexed JSON file prepare the syllabus. A lightweight BM25 retriever selects passages. Qwen2.5 0.5B Instruct runs as a quantized GGUF through llama.cpp on the CPU. The client requests structured answers and displays their source pages. psutil samples server memory. CSV files hold evaluation and university scoring data.

## Time spent

The assisted preparation and testing session took approximately 18 minutes of elapsed time. This includes research, implementation and evaluation runs. Candidate review, installation on another laptop and personal video recording time have not been measured.

## Week one

First, validate the assistant with faculty questions and manually check every cited page. Next, improve table extraction and measure the effect on the same test set. Finally, pilot with a small approved syllabus collection and collect feedback on answer usefulness. Agree on data ownership, update frequency and success criteria with the university before expanding the pilot.
