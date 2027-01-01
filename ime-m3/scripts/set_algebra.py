"""Rewrite the M3 patch yaml with a list of extra algebra rules (experiment helper)."""
import sys
from pathlib import Path

base = Path(__file__).resolve().parent.parent / "fix" / "rime_ice.custom.yaml"
BASE_TEXT = '''# ime-windows M3 rule/generation fixes for rime_ice.
# Base M2 fixes (emoji default off, max_sentences 3) + M3 additions.
patch:
  "switches/@3/reset": 0
  "translator/max_sentences": 3
{extra}'''
rules = [r for r in sys.argv[2:] if r.strip()]
if rules:
    lines = ["  # M3 extra speller algebra rules (appended in order)"]
    for r in rules:
        lines.append('  "speller/algebra/@after last": "%s"' % r.replace('"', '\\"'))
    extra = "\n".join(lines) + "\n"
else:
    extra = ""
base.write_text(BASE_TEXT.format(extra=extra), encoding="utf-8", newline="\n")
print("yaml rewritten with", len(rules), "rules")
