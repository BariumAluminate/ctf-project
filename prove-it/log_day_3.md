# Prove-it Part 3
This solution is refered to https://wednesdei.com/ctf/lactf24/
- As we knows yesterday, we need to solve 2 equation:
	- ${\sum ^{len(target)} _{i = 0} ({s^{7 - i}}* target[i] ) - {ts} = kp}$, find s
	- ${as[0] = (ss[0])^\alpha \mod p}$ , find $\alpha$
- In fact, we just need to solve the first one. As I wrote yesterday, the solution for the first one is
  ```python
  def solve_pol(target, ts, p):
    R = PolynomialRing(GF(p), 'x')
    x = R.gen()
    f = sum((x ** (7 - i) * target[i]) for i in range(0, 7))
    solution = (f - ts).roots(multiplicities=False)
    return solution
  ```
- We can easily get ts by trying the wrong answer in the first try. And the reason why I said we don't need to find $\alpha$ is:
	- After getting s from that code, we will get the ts in the second run
	- Then setting h = ss\[0], ${f = h ^ {ts} \mod p}$.
	- We have ${fa = f^\alpha \mod p}\rightarrow{fa = h^{ts * \alpha} \mod p}\rightarrow{fa = {(h^{\alpha})^{ts}}\mod p = {(ss[0]^\alpha)^{ts}\mod p} = as[0]^{ts}\mod p}$
- So the code to solve this problem:
  First is solve.sage
  ```python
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
  ```
  And this is solve.py
  ```python
    import subprocess
    import json
    from pwn import remote
    from pathlib import Path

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
    s1 = call_sage("pol", {'target': t1, 'ts': ts1, 'p': p})[0]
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
  ```
- And the anwer the program gives us: you made it! here you got lactf{2kp_1s_ov3rr4t3d}
- After testing some more times, I realize a bug in this solve program. In some case where the sage file found 2 roots, it will take the smaller, leading to smaller ts2 and the result will be wrong. So to fix this, we will choose the one whose size is the nearest to 128 bits (this solution is suggested by the write up). So this is the fixed version:
  ```python
  ...
k = call_sage("pol", {'target': t1, 'ts': ts1, 'p': p})
s1 = min(k, key = lambda x : abs(128 - log2(x)))
  ...
  ```
  - After running the program 10 times, I can confirm this is the correct version. Explain the reason:
	  - In the server.py file, there's a line:
    ```python
        s = random.getrandbits(128)
    ```