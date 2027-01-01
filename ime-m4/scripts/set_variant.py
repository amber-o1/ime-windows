import sys, json
from pathlib import Path
# usage: set_variant.py <variant-json>
v = json.loads(sys.argv[1])
base = {
  "switches/@3/reset": 0,
  "translator/max_sentences": 3,
}
base.update(v)
lines = ["# ime-windows M4 grammar experiment variant", "patch:"]
for k, val in base.items():
    lines.append('  "%s": %s' % (k, json.dumps(val) if not isinstance(val, str) else val))
Path(r"E:/WorkBuddyData/2026-12-31-10-48-41/ime-m4/exp/rime-m4gram/rime_ice.custom.yaml").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
print("\n".join(lines))
