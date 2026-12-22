# Citely

Search lecture notes for relevant passages and inspect the original page. Citely ranks text locally with BM25, a keyword ranking algorithm. It returns excerpts with normalized whitespace, matched terms and page numbers. It does not generate answers. No model key or cloud account is needed.

![Citely showing the best matching page for "What is a hash collision?"](screenshot.png)

## Start on a Mac

Open a terminal and run these commands one at a time with Python 3.9 or later. Sample notes, pasted notes and text files need no packages.

```sh
git clone https://github.com/Prasham6581/Citely.git
cd Citely
python3 demo.py
python3 demo.py "What is a hash collision?"
python3 -m unittest -v
python3 evaluate.py
python3 app.py
```

Open **http://127.0.0.1:8766** in your browser. Leave Terminal open. Press Control+C to stop. If the port is in use, close the earlier server or change 8766 at the bottom of app.py. Opening index.html directly will not start the Python server.

### Optional PDF support

Stop the server, run the following in the same folder, then refresh the browser. Installation needs an internet connection. Later you only need the last command.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```

Choose a trusted, unlocked PDF with selectable text, up to 8 MB, 120 pages and 600,000 extracted characters. Page 1 means the first physical PDF page, even if it is a cover. Scanned pages need OCR first. Multi-column text may extract out of order. An empty page still counts toward page numbers. In a TXT file or pasted notes, put three dashes (---) on a separate line between pages.

## A 60-second demo

1. The included notes open with a search for hash collisions. Expand page 3 to inspect the source.
2. Try “How does BFS find shortest paths?” and check page 4.
3. Try “Where is the exam room?” The search declines it because the notes have too little keyword overlap.
4. Ask “Which graph traversal uses a queue?” The sample returns page 1 even though the labeled answer is page 4. Page 1 shares many keywords. This is a useful example of why word matching can fail.
5. Load your own notes. Only use material you are allowed to share in any published demo.

## Reproduce the evaluation

```sh
python3 evaluate.py
python3 evaluate.py --threshold 0.7
```

The supplied questions.csv contains 25 questions with page labels and 5 without supporting pages. Page 0 means the program should decline to return a match. The first metric counts top-ranked pages matching the label. The second counts correctly declined questions. Both rankers use the same minimum query-term coverage.

| Method at 0.50 coverage | Correct first page | Correct declines |
|---|---:|---:|
| Distinct word overlap | 23/25 | 5/5 |
| BM25 | 23/25 | 5/5 |

This is a small, hand-written example on eight sample pages. The two methods tie. It does not measure generated answer accuracy or performance on real classes. Try a realistic set before making a performance claim.

To evaluate your own notes, create a private folder called private. Put UTF-8 notes in private/notes.txt using the page separator above. Put your own CSV in private/questions.csv using the same header. Quote questions containing commas. Use one-based page numbers. Label the questions before looking at predictions and include some plausible questions with no source.

```sh
python3 evaluate.py --notes private/notes.txt --questions private/questions.csv
```

## Design and limitations

A page is split into 85-word windows with 20 words of overlap. Each window is scored separately. BM25 gives rare terms more weight and moderates the effects of term frequency and passage length. The app returns up to three distinct pages. A passage must match at least half the distinct, non-stopword query terms. This rule can miss synonyms or show pages that do not actually answer the question.

The document lives in the browser tab and is sent to the local Python process for each search. Rebuilding the index on each query keeps state simple at the expense of speed on larger notes. The app does not save the notes to a database. Refresh to reset the session. The bundled development server is for local use only. PDF parsing is an optional separate integration.
