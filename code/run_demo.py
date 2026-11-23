"""Usage: python3 code/run_demo.py [diagram.json]  -- validate clean diagram, then each mutation type."""
import sys
from erval import model, rules, mutate

d = model.load(sys.argv[1] if len(sys.argv) > 1 else "data/toy/shop.json")
print("CLEAN:", rules.verdict(d)["valid"])
hit = tot = 0
for i, t in enumerate(mutate.TYPES):
    res = mutate.mutate(d, t, __import__("random").Random(i))
    if not res:
        print(f"{t:28s} (not applicable)"); continue
    m, lab = res
    v = rules.verdict(m)
    found = any(f["rule"] == t for f in v["findings"])
    tot += 1; hit += found
    print(f"{t:28s} detected={found}  flags={[f['rule'] for f in v['findings']]}")
print(f"rule-based recall on applicable mutations: {hit}/{tot}")
