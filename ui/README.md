# Interactive UI

A small web page for the motif finder. It runs on your own computer only.

## Start it
```bash
python ui/app.py
```
Your browser opens at <http://127.0.0.1:8000/>. Stop it with `Ctrl+C`.
Options: `--port 8080`, `--no-browser`. No extra packages are needed.

## What you can do
1. Type or paste a DNA sequence and a motif (or click an example, or **Random DNA**).
2. Click **Find motif** (or press Ctrl+Enter).
3. See the number of matches, the comparisons, and how much of the worst case was used.
4. See the sequence with every match highlighted (overlaps in a darker colour); click a start position to highlight one match.
5. Open the step-by-step trace to see every comparison the algorithm made.

"Clean input" is a UI convenience: it uppercases and removes spaces and line breaks
before calling the core. The core itself still rejects lowercase. Untick it to see
the strict behaviour.

## How it is built
```
ui/app.py          tiny local web server (standard library only)
ui/service.py      one function, run_search(), that calls the core public API
ui/static/index.html   the page (HTML + CSS + JavaScript, no libraries)
```
Layering: `page -> app.py -> service.py -> core API`. The page does no matching;
every number comes from `find_motifs` and `trace_search`. The core never imports
anything from `ui/`.

Safety limits: the server listens on 127.0.0.1 only; searches whose worst case
exceeds 5,000,000 comparisons are refused; the trace is limited to small inputs
and the first 200 start positions.
