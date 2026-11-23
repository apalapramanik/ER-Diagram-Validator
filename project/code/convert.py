"""Usage: python3 code/convert.py <diagram> [out.json]
Formats: .json  .sql (DDL)  .sqlite/.db  .puml/.plantuml  .mmd/.mermaid
Converts to the ER JSON schema, then runs the Method 1 validator."""
import sys
from erval.importers import load_any
from erval import model, rules

d = load_any(sys.argv[1])
if len(sys.argv) > 2:
    model.save(d, sys.argv[2])
v = rules.verdict(d)
print(f"{d['name']}: {len(d['entities'])} entities, {len(d['relationships'])} relationships, valid={v['valid']}")
for w in d.get("warnings", []):
    print(" ! import warning:", w)
for f in v["findings"]:
    print(" -", f["rule"], f["element"], "|", f["message"], "| fix:", f["fix"])
