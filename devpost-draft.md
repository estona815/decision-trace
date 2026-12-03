# Decision Trace

**When evidence changes, see which decisions need a second look.**

A team approves a customer-data export and renews a metadata retention policy. Both reviews cite the same redaction sample. Later, the sample is withdrawn. The team needs to know which decisions it supports and why.

Decision Trace traces those dependencies in a local Relate database. Enter an evidence ID and get each affected decision alongside the review that links it to the evidence. The output distinguishes an unknown record from a known record that no decision currently references.

## How Relate drives the workflow

Cypher traverses Decision → Review → Evidence edges in a saved graph. In the fictional fixture, the redaction sample leads to two decisions through two different reviews. A separate retention check leads to one decision. The program reopens the database read-only for each lookup, so a reviewer can reproduce the example without creating an account or providing an API key.

## What we verified

On macOS ARM64 with Python 3.9, a clean environment installed Relate 1.5.0, seeded a fresh database, and reproduced four expected lookup results. The prototype handles explicit two-hop dependencies. It does not determine whether evidence is true, discover dependencies absent from the graph, or change decision status.

## AI contribution

Codex assisted with implementation, synthetic fixtures, documentation, and verification. The running prototype uses Relate and does not call a language model.
