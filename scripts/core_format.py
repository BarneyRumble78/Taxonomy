"""House format for a cores file: one condition, one source and one binding per line."""
import json
from pathlib import Path


def write(path, data):
    d = lambda v: json.dumps(v, ensure_ascii=False)
    head = [key for key in data if key != "cores"]
    lines = ["{"] + [f" {d(key)}: {d(data[key])}," for key in head] + [' "cores": [']
    for n, core in enumerate(data["cores"]):
        scalar = [key for key in core if key not in ("structure", "roles", "assumptions", "guarantee", "sources", "bindings")]
        lines += ["  {", "   " + ", ".join(f"{d(key)}: {d(core[key])}" for key in scalar) + ",",
                  f'   "structure": {d(core["structure"])},', f'   "roles": {d(core["roles"])},', '   "assumptions": [']
        lines += [f"    {d(a)}" + ("," if i < len(core["assumptions"]) - 1 else "") for i, a in enumerate(core["assumptions"])]
        lines += ["   ],", f'   "guarantee": {d(core["guarantee"])},']
        if "sources" in core:
            lines += ['   "sources": [']
            lines += [f"    {d(s)}" + ("," if i < len(core["sources"]) - 1 else "") for i, s in enumerate(core["sources"])]
            lines += ["   ],"]
        lines += ['   "bindings": [']
        lines += [f"    {d(b)}" + ("," if i < len(core["bindings"]) - 1 else "") for i, b in enumerate(core["bindings"])]
        lines += ["   ]", "  }" + ("," if n < len(data["cores"]) - 1 else "")]
    lines += [" ]", "}"]
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")
    assert json.loads(Path(path).read_text(encoding="utf-8")) == data
