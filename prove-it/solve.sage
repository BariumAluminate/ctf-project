import json
import sys

def solve_pol(target, ts, p):
    F = GF(p)
    R = PolynomialRing(GF(p), 'x')
    x = R.gen()
    f = sum((x ** (7 - i) * target[i]) for i in range(len(target)))
    solution = (f - F(int(ts))).roots(multiplicities=False)
    return solution

raw = sys.stdin.read().strip()
if not raw:
    raise ValueError("no data received on stdin")

req = json.loads(raw)
mode, payload = req["mode"], req["payload"]

if mode == "dlog":
    res = solve_dlog_mod_p(payload["ss0"], payload["as0"], payload["p"])
elif mode == "pol":
    res = solve_pol(payload["target"], payload["ts"], payload["p"])
else:
    raise ValueError(f"Unknown mode: {mode}")

out = [int(x) for x in res] if isinstance(res, (list, tuple)) else int(res)
print(json.dumps({"result": out}), flush=True)