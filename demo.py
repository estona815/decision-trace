"""Serve the Decision Trace fixture on localhost."""
import argparse
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from decision_trace import impact


def render(database, evidence_id):
    result = impact(database, evidence_id)
    if result["paths"]:
        by_decision = {}
        for path in result["paths"]:
            by_decision.setdefault(path["decision"], []).append(path["review"])
        rows = []
        for decision, reviews in by_decision.items():
            paths = "".join(f"<span>via {escape(review)}</span>" for review in reviews)
            rows.append(f"<li><strong>{escape(decision)}</strong>{paths}</li>")
        count = len(by_decision)
        noun = "decision" if count == 1 else "decisions"
        status = f"<h2>{count} affected {noun}</h2><ul>{''.join(rows)}</ul>"
    elif result["evidence_found"]:
        status = "<h2>No dependent decisions</h2><p>This evidence exists in the graph.</p>"
    else:
        status = "<h2>Evidence not found</h2><p>Check the evidence ID and try again.</p>"

    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Decision Trace</title>
<style>
body {{margin:auto;max-width:44rem;padding:3rem 1.5rem;background:#f4f2ec;color:#132923;font:1rem/1.5 system-ui}}
h1 {{font:clamp(2.6rem,8vw,5rem)/1 Georgia;margin:0}}
form {{display:flex;flex-wrap:wrap;align-items:end;gap:.6rem;margin:2rem 0}}
label {{display:grid;flex:1;gap:.3rem}}
input,button {{font:inherit;padding:.6rem;border:1px solid #315448;border-radius:.25rem}}
button {{background:#224737;color:white}}
section {{padding:1rem 1.5rem;background:white;border-radius:.6rem}}
li {{margin:.65rem 0}} li span {{display:block;color:#315448}}
</style>
<main><h1>Decision Trace</h1><p>Find decisions that depend on a piece of evidence.</p>
<form method="get"><label>Evidence ID<input name="evidence" maxlength="80" required
value="{escape(evidence_id, quote=True)}"></label><button>Trace impact</button></form>
<p>Try <a href="/?evidence=redaction-sample">the shared redaction sample</a> or
<a href="/?evidence=unreferenced-note">an unreferenced note</a>.</p>
<section><p>Evidence <strong>{escape(evidence_id)}</strong></p>{status}</section>
<p>Fictional audit records queried from a local Relate database.</p></main></html>"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            url = urlsplit(self.path)
            if url.path != "/":
                self.send_error(404)
                return
            evidence_id = parse_qs(url.query).get("evidence", ["redaction-sample"])[0]
            if len(evidence_id) > 80:
                self.send_error(400)
                return
            body = render(args.database, evidence_id).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        server.serve_forever()


if __name__ == "__main__":
    main()
