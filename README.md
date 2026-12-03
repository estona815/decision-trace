# Decision Trace

Find which decisions to revisit when a review's evidence becomes unreliable.
The example models a fictional export approval and retention review that share
a redaction sample. Both decisions need review if that sample is withdrawn.

## How it uses Relate

Decision Trace uses Relate in single-file mode. The complete fictional graph
fits in one small file that a reviewer can open read-only in a new process
and pass directly to the CLI or the local browser demo. The saved graph lives
at `data/decisions.rl`. It contains two decisions, two reviews and three
evidence records. Five `BASED_ON` edges connect decisions to reviews and
reviews to evidence.

## Install

Use Python 3.9 or later and create an isolated environment. The commands below
were checked on macOS arm64.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
```

## Inspect the included graph

From the repository root, use the saved graph directly.

```sh
python decision_trace.py data/decisions.rl impact redaction-sample
python demo.py data/decisions.rl
```

The first command returns both affected decisions and the review linking each
decision to the evidence. The second starts a local demo. Open
[Decision Trace](http://127.0.0.1:8080/) and use **Trace impact** to try another
evidence ID. Stop the demo with Ctrl+C.

## Rebuild the graph from the synthetic fixture

Use a new pathname to create a separate graph with the same records.

```sh
python decision_trace.py decisions.rl seed
python decision_trace.py decisions.rl impact redaction-sample
python decision_trace.py decisions.rl impact retention-check
python decision_trace.py decisions.rl impact unreferenced-note
python decision_trace.py decisions.rl impact unknown
```

The first lookup returns both `publish-export` and `retain-metadata`, with
their separate reviews. The second returns only `retain-metadata`. The third
returns an existing evidence record with no dependent decisions. The fourth
reports an unknown record. The seed command requires a new path. Impact
queries reopen the saved database read-only.

The tool uses Relate to store and query `Decision → Review → Evidence` edges.
No account or API key is needed for the runtime. The fixture is synthetic.
The current prototype traces direct two-hop dependencies. It does not
invalidate decisions automatically or assess whether an evidence item is true.

Codex helped implement the prototype, prepare the synthetic records, and run
the verification.
