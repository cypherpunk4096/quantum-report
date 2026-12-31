#!/usr/bin/env python3
"""One-off: add the evidence section (how RSA and elliptic-curve keys break, with a runnable demo)."""
import json, pathlib, re
R = pathlib.Path(__file__).resolve().parent.parent
P = R / "index.html"; s = P.read_text()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:70]); s = s.replace(a, b)

css = '''
/* v3: evidence section */
.steps{counter-reset:st;list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:12px;margin:8px 0 24px}
.steps li{counter-increment:st;border:1px solid var(--rule);background:var(--sheet);border-radius:4px;padding:14px 16px;margin:0;font-size:.96rem;line-height:1.55}
.steps li::before{content:"Step " counter(st);display:block;font-family:var(--display);font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;color:var(--accent);margin-bottom:6px}
.steps li.q{border-color:var(--accent);background:var(--accent-soft)}
.demo{border:1px solid var(--rule);background:var(--sheet);border-radius:4px;padding:18px;margin:8px 0 26px}
.demo .row{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:14px}
.demo button{font-family:var(--display);font-size:.84rem;font-weight:700;color:var(--sheet);background:var(--accent);border:0;border-radius:4px;padding:10px 16px;cursor:pointer}
.demo button:hover{filter:brightness(1.1)}
.demo button:focus-visible{outline:2px solid var(--ink);outline-offset:2px}
.demo pre{margin:0;min-height:11.5em;background:var(--paper);white-space:pre-wrap;overflow-wrap:anywhere}
.demo p{font-size:.9rem;color:var(--muted);margin:12px 0 0}
td.yr{font-family:var(--display);font-weight:700;white-space:nowrap}
</style>'''
rep('</style>', css)

E = lambda t: t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
listing = E('''def period_from_measurement(y, Q, a, N):
    # y/Q is close to j/r, so the continued fraction of y/Q reveals the period r
    r = Fraction(y, Q).limit_denominator(N - 1).denominator
    for m in range(1, 9):
        if pow(a, r * m, N) == 1:
            return r * m

# RSA: the period gives the factors, the factors give the private key
p = gcd(pow(a, r // 2, N) - 1, N);  q = N // p
d = pow(e, -1, (p - 1) * (q - 1))
forged = pow(hash_of_message, d, N)          # verifies under the victim's public key

# Elliptic curve: the measured pair (c, d) satisfies d = c·k mod n
k = d * pow(c, -1, n) % n                    # the private key, from one measurement
assert ec_mul(k, G) == public_key''')

evid = [
 ("1994", "The algorithm.", "Peter Shor shows that a quantum computer factors integers and computes discrete logarithms in polynomial time. Every later result is an engineering estimate of the same algorithm.", "https://arxiv.org/abs/quant-ph/9508027", "Shor, SIAM J. Comput. 1997"),
 ("2001, 2012", "It runs on hardware, at toy size.", "15 is factored on a nuclear-magnetic-resonance machine in 2001 and 21 on a photonic one in 2012. Both circuits were simplified using knowledge of the answer, and 21 is still the commonly cited record for Shor's algorithm on real hardware.", "https://en.wikipedia.org/wiki/Integer_factorization_records", "Integer factorization records"),
 ("2017", "Elliptic curves need fewer qubits than RSA.", "A 256-bit elliptic-curve discrete logarithm is estimated at about 2,330 logical qubits, fewer than RSA-2048 needs. Shorter keys are easier for Shor, which reverses the classical picture.", "https://arxiv.org/abs/1706.06752", "Roetteler, Naehrig, Svore, Lauter"),
 ("2019", "RSA-2048 in hours.", "Estimated at 8 hours with 20 million noisy physical qubits.", "https://arxiv.org/abs/1905.09749", "Gidney and Ekerå"),
 ("2025", "The same key with twenty times fewer qubits.", "Estimated at under a week with under one million noisy qubits, on the same hardware assumptions as 2019.", "https://arxiv.org/abs/2505.15917", "Gidney"),
 ("2026", "Bitcoin's own curve.", "Google Quantum AI, with Ethereum Foundation and Stanford researchers, estimates secp256k1 at about 1,200 logical qubits and 90 million Toffoli gates, under 500,000 physical qubits on superconducting hardware.", "https://eprint.iacr.org/2026/625", "IACR ePrint 2026/625"),
 ("2026", "The standards body sets dates.", "NIST IR 8547 is reported final: RSA, ECDSA, EdDSA and Diffie-Hellman are deprecated after 2030 and disallowed after 2035, whatever the key size.", "https://csrc.nist.gov/pubs/ir/8547/final", "NIST IR 8547"),
]
section = ('''<section id="evidence">
  <p class="sec">Evidence</p>
  <h2>How they break: the evidence</h2>
  <p class="key">RSA and elliptic-curve signatures have had a known, efficient break since 1994. What is missing is a machine large enough to run it, and the size it needs keeps falling.</p>
  <div class="col">
    <p>Both families rest on one kind of problem: a function that repeats with a secret period. Finding that period is slow on any ordinary computer. A quantum computer finds it quickly, and ordinary arithmetic turns the period into the private key. A public key is all the attacker needs.</p>
    <h3>RSA, in four steps</h3>
  </div>
  <ol class="steps">
    <li>Take the public modulus N and pick any number a. The sequence a, a², a³, … mod N repeats with some period r. The period is the secret.</li>
    <li class="q"><strong>The quantum step.</strong> Compute a<sup>x</sup> mod N for every x at once, then apply a quantum Fourier transform. The measurement lands near a multiple of Q/r.</li>
    <li>Read r off the measured number with continued fractions. This is schoolbook arithmetic.</li>
    <li>gcd(a<sup>r/2</sup> ± 1, N) gives the two primes. The primes give the private exponent, and the attacker can sign as the owner.</li>
  </ol>
  <div class="col">
    <h3>Elliptic curves: Bitcoin, Ethereum, ed25519</h3>
    <p>A public key is Q = k·G, where k is the private key. The function f(a, b) = a·G + b·Q does not change when you step by (k, −1), so its period is the private key itself. The same quantum step, in two dimensions, measures a pair (c, d) with d = c·k. One division gives k.</p>
    <p>A public key is exposed whenever a Bitcoin output is spent, in every Taproot output, with the first transaction of an Ethereum account, and in every Algorand ed25519 address.</p>
    <h3>Run it</h3>
    <p>The buttons below run both attacks in your browser against toy keys: the textbook 12-bit RSA key N = 3233, and a 7-bit curve with Bitcoin's own equation y² = x³ + 7. The quantum step is simulated, and a simulation pays the exponential cost that a quantum computer avoids. That is why the keys are tiny. Everything after the measurement is the real mathematics at any size.</p>
  </div>
  <div class="demo">
    <div class="row"><button type="button" id="run-rsa">Break the RSA key</button><button type="button" id="run-ec">Break the curve key</button></div>
    <pre id="demo-out" aria-live="polite">Press a button. Each run picks new random values, so the numbers change.</pre>
    <p>Nothing leaves this page. The same program in Python, with no dependencies: <a href="break_demo.py">break_demo.py</a>.</p>
  </div>
  <div class="col">
    <h3>The part that is ordinary arithmetic</h3>
    <p>These lines are from <a href="break_demo.py">break_demo.py</a>. Nothing in them is quantum. Once the measurement exists, a laptop finishes the job.</p>
  </div>
<pre>''' + listing + '''</pre>
  <div class="col"><h3>The record</h3></div>
  <div class="tablewrap"><table>
    <thead><tr><th>Year</th><th>What was shown</th><th>Source</th></tr></thead>
    <tbody>
''' + "".join(f'      <tr><td class="yr">{y}</td><td><strong>{t}</strong> {d}</td><td class="src"><a href="{u}">{n}</a></td></tr>\n' for y,t,d,u,n in evid) + '''    </tbody>
  </table></div>
  <div class="col">
    <h3>What this does not show</h3>
    <ul>
      <li><strong>No machine today can break a real key.</strong> RSA-2048 and secp256k1 have not been broken by a quantum computer. The largest numbers factored with Shor's algorithm on hardware are 15 and 21.</li>
      <li><strong>The estimates are estimates.</strong> They assume error rates and error correction that have been demonstrated only at small scale. The Google authors withheld their circuits and published a zero-knowledge proof of the counts.</li>
      <li><strong>Ciphers and hashes are a different case.</strong> Grover's algorithm gives a square-root speed-up and nothing more: searching a 256-bit key still takes about 2<sup>128</sup> steps.</li>
    </ul>
    <p>"Broken" in this report means the first sense only: the algorithm is known, it is efficient, and it is waiting for hardware. Signatures made today stay on public ledgers for good, which is why the wait is not a reason to do nothing.</p>
  </div>
</section>

''')
rep('<section id="architecture">', section + '<section id="architecture">')
rep('    <li><a href="#architecture">', '    <li><a href="#evidence">How they break</a></li>\n    <li><a href="#architecture">')
rep('<p class="note">From CP2048-QR, <code>STANDARD.md</code> §1.2.</p>', '<p class="note">From CP2048-QR, <code>STANDARD.md</code> §1.2. The <a href="#evidence">next section</a> shows how the breaks work, with code.</p>')

# FAQ + structured data
q = "Has a quantum computer broken RSA or Bitcoin?"
a = "No. The largest numbers factored with Shor's algorithm on real hardware are 15 and 21, and no machine today can break RSA-2048 or secp256k1. What exists is the algorithm, published in 1994, and resource estimates that keep falling: under one million noisy qubits for RSA-2048 (2025) and under 500,000 for Bitcoin's curve (2026)."
rep('<h3>What is harvest now, decrypt later?</h3>', f'<h3>{q}</h3>\n    <p>{a} See <a href="#evidence">the evidence</a>.</p>\n    <h3>What is harvest now, decrypt later?</h3>')
m = re.search(r'<script type="application/ld\+json">(.*?)</script>', s, flags=re.S)
ld = json.loads(m.group(1)); ld[1]["mainEntity"].append({"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}})
ld[0]["hasPart"] = {"@type":"SoftwareSourceCode","name":"break_demo.py","codeRepository":"https://cypherpunk.pythai.net/break_demo.py","programmingLanguage":"Python","description":"A dependency-free simulation of Shor's algorithm breaking a toy RSA key and a toy elliptic-curve key."}
s = s.replace(m.group(1), json.dumps(ld, ensure_ascii=False))

n = 0
def num(mm):
    global n; n += 1
    return f'<p class="sec">{n:02d} · {mm.group(1).split("·")[-1].strip()}</p>'
s = re.sub(r'<p class="sec">([^<]*)</p>', num, s)

js = (R / "tools" / "demo.js").read_text()
rep('<script>\n// highlight the section', '<script>\n' + js + '</script>\n<script>\n// highlight the section')
P.write_text(s); print(len(s), n)
