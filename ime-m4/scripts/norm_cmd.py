import sys
from pathlib import Path

p = Path(sys.argv[1])
t = p.read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\n", "\r\n")
p.write_bytes(t.encode("ascii"))
print("normalized", p, p.stat().st_size)
