import subprocess
import json
from pwn import remote
from pathlib import Path
from math import log2

SAGE_BIN = "/home/barium/miniforge3/envs/sage/bin/sage"
SOLVER_FILE = str(Path(__file__).resolve().with_name("solve.sage"))

def call_sage(mode: str, payload: dict):
    proc = subprocess.run(
        [SAGE_BIN, SOLVER_FILE],
        input=json.dumps({"mode": mode, "payload": payload}),
        capture_output=True,
        text=True,
        check=True,
    )
    lines = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    return json.loads(lines[-1])["result"]


p = 171687271187362402858253153317226779412519708415758861260173615154794651529095285554559087769129718750696204276854381696836947720354758929262422945910586370154930700427498878225153794722572909742395687687136063410003254320613429926120729809300639276228416026933793038009939497928563523775713932771366072739767

r = remote("127.0.0.1", 5000)
r.recvuntil(b'Powers of s: ')
s = r.recvline().strip().decode()
s = [int(x) for x in s[1:-1].split(",")]

r.recvuntil(b'Powers of alpha*s: ')
a = r.recvline().strip().decode()
a = [int(x) for x in a[1:-1].split(",")]

r.recvuntil(b'Coefficients of target polynomial: ')
t1 = r.recvline().strip().decode()
t1 = [int(x) for x in t1[1:-1].split(",")]
r.sendlineafter(b'give me your evaluation of f(s) > ', b'3')
r.sendlineafter(b'give me your evaluation of h(s) > ', b'3')
r.sendlineafter(b'give me your evaluation of f(alpha * s) > ', b'3')
ts1 = r.recvline().strip().decode().split('was ')[1]
k = call_sage("pol", {'target': t1, 'ts': ts1, 'p': p})
s1 = min(k, key = lambda x : abs(128 - log2(x)))
with open("test.txt", 'w') as f:
    f.write(str(t1) + '\n')
    f.write(ts1+ '\n')
    f.write(str(p)+ '\n')
h = s[0]
r.recvuntil(b'Coefficients of target polynomial: ')
t2 = r.recvline().strip().decode()
t2 = [int(x) for x in t2[1:-1].split(",")]

ts2 = sum([(pow(s1,7 - i, p) * t2[i]) % p for i in range(len(t2))]) % p
f = pow(h, ts2, p)
fa = pow(a[0], ts2, p)

r.sendlineafter(b'give me your evaluation of f(s) > ', str(f).encode())
r.sendlineafter(b'give me your evaluation of h(s) > ', str(h).encode())
r.sendlineafter(b'give me your evaluation of f(alpha * s) > ', str(fa).encode())

ans = r.recvline().decode()
print(ans)
r.close()