# Prove it Part 2
- There's 2 thing to solve yesterday:
	- ${\sum ^{len(target)} _{i = 0} ({s^{7 - i}}* target[i] ) - {ts} = kp}$, find s
	- ${as[0] = (ss[0])^\alpha \mod p}$ , find $\alpha$
- So today we will check the SageMath document. Link of the document: https://doc.sagemath.org/html/en/tutorial/
- The document seems not to have the function we need. But as I checked, there's document in SageMath local.
- I mean, there's a discrete math part, and there's a cryptography part in https://doc.sagemath.org/html/en/prep/quickstarts/graphs-and-discrete.html#cryptoed
	- But it still don't have what I need
- Let's search about how to find $\alpha$ from the equation $y = x^\alpha \mod p$
	- In my search, I found this: https://en.wikipedia.org/wiki/Baby-step_giant-step
	- In fact, the baby-step giant-step algorithm is to find $\alpha$ in ${\alpha ^ x = \beta}$
		- We have a group G of order n, a generator alpha and element beta
		- Let m is ceiling of square root n
		- For j in range(0, m), compute $a^j$ and store pair $(j, a^j)$ in a table
		- Compute $a^{-m}$
		- Let ${\gamma = \beta}$
		- for i in range(0, m):
			- Check if $\gamma$ is the $a^j$ in any pair in the table
			- If so, return im+j
			- If not, $\gamma = \gamma a^{-m}$
	- Also, as I check in SageMath tutorial ![DIscrete Log](asset/discrete_log.png)
	- So this problem is solved. Code:
	  ``` python
        def solve_dlog_mod_p(ss0, as0, p):
            F = GF(p)
            return discrete_log(F(as0), F(ss0))
        ```
- Now let's solve the first part
	- As I check in https://vi.wikipedia.org/wiki/S%E1%BB%91_h%E1%BB%8Dc_m%C3%B4_%C4%91un, there's an interesting part: ![Lagrange](asset/larange.png)
	- Even though we can't solve it with just this, but we know it can be called as f(x) = 0 (mod p)
	- In the writeup, the author has mentioned about the roots() function. Let's check the document about roots(): ![root function](asset/roots.png)
	- Now we knows roots will help us to find s if we can define what kind of equation ${\sum ^{len(target)} _{i = 0} ({s^{7 - i}}* target[i] ) - {ts} = kp}$ is.
	- In the write up, he call this equation P.\<x> = PolynomialRing(Zmod(p)). So what is polynomal Ring? What is Zmod?
		- Polynomal Ring: ![Def](asset/polynomialRing.png)
		- Zmod: It's a function to create a ring of modulus of n. I have searched about another way to do, it is GF(p)\[]
		- So to solve this, the code we must rewrite the equation:
		  ${\sum ^{len(target)} _{i = 0} ({s^{7 - i}}* target[i] ) - {ts} = 0 \mod p}$
		- Code:
		  ``` python
            def solve_pol(target, ts, p):
                R = PolynomialRing(GF(p), 'x')
                x = R.gen()
                f = sum((x ** (7 - i) * target[i]) for i in range(0, 7))
                solution = (f - ts).roots(multiplicities=False)
                return solution
		  ```
- After writing these function, let's code the solve program:
	- First, get the s and alpha\*s:
	  ```python
        p = remote("127.0.0.1", 5000)
        p.recvuntil('Powers of s: ')
        s = p.recvline().strip().decode()
        s = [int(x) for x in s[1:-1].split(",")]

        p.recvuntil('Powers of alpha*s: ')
        a = p.recvline().strip().decode()
        a = [int(x) for x in a[1:-1].split(",")]
	  ```
	- And now try to find alpha. Uhm, it seems to be too big. We need another way.
	- It's 11:00 PM, so let's call it a day
