"""Local Relate feasibility probe using fictional audit records."""
import argparse
import json

import relate

FIXTURE = """
CREATE
  (publish:Decision {id: 'publish-export'}),
  (retain:Decision {id: 'retain-metadata'}),
  (approve:Review {id: 'export-review'}),
  (archive:Review {id: 'metadata-review'}),
  (sample:Evidence {id: 'redaction-sample'}),
  (schedule:Evidence {id: 'retention-check'}),
  (:Evidence {id: 'unreferenced-note'}),
  (publish)-[:BASED_ON]->(approve),
  (retain)-[:BASED_ON]->(archive),
  (approve)-[:BASED_ON]->(sample),
  (archive)-[:BASED_ON]->(schedule),
  (archive)-[:BASED_ON]->(sample)
"""

IMPACT = """
MATCH (d:Decision)-[:BASED_ON]->(r:Review)-[:BASED_ON]->(e:Evidence {id: $id})
RETURN DISTINCT d.id AS decision, r.id AS review, e.id AS evidence
ORDER BY decision, review
"""


def impact(database, evidence_id):
    with relate.connect(database, read_only=True) as conn:
        exists = conn.execute(
            "MATCH (e:Evidence {id: $id}) RETURN e.id", {"id": evidence_id}
        ).fetchone()
        paths = conn.execute(IMPACT, {"id": evidence_id}).fetchall()
    return {"evidence_found": exists is not None, "paths": [dict(row) for row in paths]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database")
    parser.add_argument("operation", choices=("seed", "impact"))
    parser.add_argument("evidence_id", nargs="?")
    args = parser.parse_args()
    if args.operation == "seed":
        from pathlib import Path

        if Path(args.database).exists():
            parser.error("Seed requires a new database path.")
        with relate.connect(args.database) as conn:
            conn.execute(FIXTURE)
    elif args.evidence_id:
        print(json.dumps(impact(args.database, args.evidence_id), indent=2))
    else:
        parser.error("Impact requires an evidence ID.")


if __name__ == "__main__":
    main()
