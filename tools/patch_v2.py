#!/usr/bin/env python3
"""One-off: turn the first report page into the live cypherpunk.pythai.net page (readability, SEO, guide, FAQ)."""
import json, pathlib, re
P = pathlib.Path(__file__).resolve().parent.parent / "index.html"
s = P.read_text()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:70])
    s = s.replace(a, b)

SITE = "https://cypherpunk.pythai.net/"
DESC = ("A public guide to quantum compliance architecture: the CP2048-QR conformance tiers, the cypherpunk4096 "
        "rules for post-quantum-ready contracts, working Falcon, ML-KEM and ML-DSA code, and the ongoing work in BANKON BTC WaaS.")
FAQ = [
 ("What is quantum compliance?",
  "Quantum compliance means every place a system checks a signature can change its signature scheme without moving the assets it protects. In the cypherpunk4096 standard that is three checkable rules: signatures are passed as bytes, ERC-1271 contract signers are accepted, and the verifier can be replaced behind a published timelock."),
 ("Is Bitcoin quantum-resistant?",
  "No. Bitcoin signs with secp256k1, which Shor's algorithm breaks. BIP-360 is a draft that hides public keys until spend and adds no post-quantum signature. Until Bitcoin itself changes, the honest label for Bitcoin signing is classical, and the work that can be done now is around the signature: hybrid ML-KEM custody, post-quantum approval quorums and sealed backups."),
 ("Is Ethereum quantum-resistant?",
  "No. Ordinary Ethereum accounts sign with secp256k1. Account abstraction (ERC-4337, EIP-7702 and the proposed EIP-8141) makes the signature scheme replaceable, which is the step called Tier-A or quantum-ready. A post-quantum scheme still has to be put behind it."),
 ("Which chain do these standards use for post-quantum accounts?",
  "Algorand. Its state proofs have been signed with Falcon since 2022 and native Falcon-1024 accounts are live on mainnet as an opt-in. Algorand's consensus voting is still classical, so a claim of quantum resistance there must name the account layer."),
 ("What is harvest now, decrypt later?",
  "An adversary records encrypted data and signatures today and keeps them until a quantum computer can break the keys. It is why long-lived secrets need post-quantum protection before such a computer exists."),
 ("What is crypto-agility?",
  "Crypto-agility means the signature scheme is a replaceable part and is never hard-wired into the protocol it secures. It is the first requirement of CP2048-QR, because post-quantum schemes will themselves be replaced one day."),
 ("What is the difference between quantum-ready and quantum-resistant?",
  "Quantum-ready means the system can swap in a post-quantum scheme but still runs a classical one. Quantum-resistant means a post-quantum scheme is running now on the layer being described. CP2048-QR calls the first Tier-A and the second Tier-Q, and forbids using the second word for the first thing."),
 ("Does AES-256 or SHA-256 need replacing?",
  "No. Grover's algorithm only halves their effective strength, which leaves AES-256 at about 128 bits. The standards keep AES-256, SHA-256, SHA-512, SHA-3 and HKDF unchanged and concentrate the migration on signatures and key exchange."),
 ("How do I certify my own project?",
  "Publish five lines for each rail you run on: the tier, the signature scheme and whether it is hybrid, the symmetric and hash core, the key custody model, and the path to a post-quantum scheme. Then run the three C5 checks on every interface that verifies a signature. Both standards are CC0 and need no permission."),
]
ld = [
 {"@context":"https://schema.org","@type":"TechArticle","headline":"Quantum compliance architecture: label it by what it runs",
  "description":DESC,"url":SITE,"mainEntityOfPage":SITE,"image":SITE+"og.png","datePublished":"2026-12-23","dateModified":"2026-12-24",
  "inLanguage":"en","license":"https://creativecommons.org/publicdomain/zero/1.0/",
  "author":{"@type":"Person","name":"Professor Codephreak","url":"https://github.com/Professor-Codephreak"},
  "publisher":{"@type":"Organization","name":"cypherpunk4096","url":"https://github.com/cypherpunk4096",
               "sameAs":["https://github.com/cypherpunk2048","https://bankon.pythai.net"]},
  "about":["Post-quantum cryptography","Crypto-agility","Falcon","ML-KEM","ML-DSA","Bitcoin custody","Account abstraction"],
  "isBasedOn":["https://github.com/cypherpunk2048/quantum-standard","https://github.com/cypherpunk4096/standard"]},
 {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
   {"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in FAQ]},
]
head = f'''<title>Quantum Compliance Architecture: Post-Quantum Standards | cypherpunk4096</title>
<meta name="claude:search" content="A public guide reviewing the cypherpunk2048 and cypherpunk4096 GitHub organizations as a reference for quantum compliance architecture. It explains the CP2048-QR conformance tiers, the cypherpunk4096 quantum compliance rules, the working code behind them, the ongoing post-quantum work in the BANKON BTC WaaS vault, a guide to the codebases and a FAQ. A long-form standards-paper page with a side contents list, a tier ladder diagram and status tables, also describable as a post-quantum cryptography readiness guide.">
<meta name="description" content="{DESC}">
<meta name="author" content="Professor Codephreak">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<meta name="keywords" content="quantum compliance, quantum resistance, post-quantum cryptography, crypto-agility, CP2048-QR, cypherpunk2048, cypherpunk4096, Falcon-1024, FN-DSA, ML-KEM, ML-DSA, harvest now decrypt later, Bitcoin quantum, BANKON BTC WaaS, ERC-1271, EIP-8141">
<link rel="canonical" href="{SITE}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="alternate" type="text/markdown" href="REPORT.md" title="This report as markdown">
<link rel="alternate" type="text/plain" href="llms.txt" title="llms.txt">
<meta name="theme-color" content="#0f131b">
<meta property="og:type" content="article">
<meta property="og:site_name" content="cypherpunk.pythai.net">
<meta property="og:title" content="Quantum compliance architecture: label it by what it runs">
<meta property="og:description" content="Two open standards, working post-quantum code, and an honest status table. A guide from cypherpunk2048 and cypherpunk4096.">
<meta property="og:url" content="{SITE}">
<meta property="og:image" content="{SITE}og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Quantum compliance architecture. A three-step ladder: Tier-C classical, Tier-A crypto-agile, Tier-Q quantum-native.">
<meta property="article:published_time" content="2026-12-23">
<meta property="article:author" content="Professor Codephreak">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Quantum compliance architecture: label it by what it runs">
<meta name="twitter:description" content="Two open standards, working post-quantum code, and an honest status table.">
<meta name="twitter:image" content="{SITE}og.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'''
s = re.sub(r'<title>.*?</title>\s*<meta name="claude:search"[^>]*>', lambda m: head, s, count=1, flags=re.S)

css = '''
/* v2: readability. Sans body, larger leading, side contents on wide screens, key lines, glossary, guide, FAQ. */
:root{--body:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue","Noto Sans",Arial,sans-serif}
body{font-size:18.5px;line-height:1.72}
.wrap{max-width:74rem}
.col{max-width:39rem}
h2,h3{font-family:var(--body);letter-spacing:-.012em}
h2{font-size:clamp(1.5rem,3.4vw,2rem);font-weight:750}
h3{font-size:1.14rem;margin-top:38px}
li{margin-bottom:10px}
p{margin-bottom:18px}
table{font-size:.95rem;line-height:1.5}
th,td{padding:12px 16px}
section{scroll-margin-top:16px}
.key{font-size:1.14rem;line-height:1.55;font-weight:600;border-left:4px solid var(--accent);padding:2px 0 2px 16px;margin:0 0 24px;max-width:39rem}
.skip{position:absolute;left:-999px;top:8px;background:var(--sheet);padding:8px 12px;border:1px solid var(--rule);font-family:var(--display);font-size:.8rem}
.skip:focus{left:12px;z-index:5}
nav.toc ol{font-size:.8rem}
nav.toc a{color:var(--ink)}
nav.toc a.on{color:var(--accent);font-weight:700}
@media (min-width:1080px){
  .shell{display:grid;grid-template-columns:13.5rem minmax(0,1fr);gap:56px;align-items:start}
  nav.toc{border-bottom:0;position:sticky;top:0;max-height:100vh;overflow-y:auto;padding:44px 0 20px}
  nav.toc ol{flex-direction:column;flex-wrap:nowrap;gap:9px;padding:0}
  nav.toc .toch{display:block}
  main>section:first-of-type{padding-top:44px}
}
nav.toc .toch{display:none;font-family:var(--display);font-size:.7rem;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);margin:0 0 14px}
dl.terms{display:grid;grid-template-columns:repeat(auto-fit,minmax(17rem,1fr));gap:12px;margin:8px 0 26px}
dl.terms div{border:1px solid var(--rule);background:var(--sheet);border-radius:4px;padding:14px 16px}
dl.terms dt{font-family:var(--display);font-size:.84rem;font-weight:700;color:var(--accent);margin-bottom:4px}
dl.terms dd{margin:0;font-size:.96rem;line-height:1.55}
.orgs{display:grid;grid-template-columns:repeat(auto-fit,minmax(19rem,1fr));gap:16px;margin:8px 0 28px}
.org{border:1px solid var(--rule);background:var(--sheet);border-radius:4px;padding:18px 20px}
.org h3{margin:0 0 4px;font-family:var(--display);font-size:1.05rem}
.org p{font-size:.96rem;margin:0 0 12px;color:var(--muted)}
.org ul{list-style:none;padding:0;margin:0;font-size:.95rem}
.org li{margin:0;padding:8px 0;border-top:1px solid var(--rule);line-height:1.45}
.org li a{font-family:var(--display);font-size:.86rem;font-weight:700}
td.go a{font-family:var(--display);font-size:.8rem;display:block;margin-bottom:4px;overflow-wrap:anywhere}
.faq h3{margin-top:30px}
.faq p{max-width:39rem}
.cite{font-family:var(--display);font-size:.82rem;background:var(--sheet);border:1px solid var(--rule);border-radius:4px;padding:14px 16px;overflow-wrap:anywhere;max-width:39rem}
.top a.cta{display:inline-block;font-family:var(--display);font-size:.84rem;font-weight:700;text-decoration:none;border:1.5px solid var(--accent);border-radius:4px;padding:9px 14px;margin:0 10px 10px 0}
.top a.cta.fill{background:var(--accent);color:var(--sheet)}
.ctas{margin:22px 0 0}
</style>'''
rep('</style>', css)

rep('<body>\n', '<body>\n<a class="skip" href="#summary">Skip to the report</a>\n')
rep('<p class="by">Professor Codephreak · <a href="https://bankon.pythai.net">bankon.pythai.net</a></p>',
    '<p class="by">By Professor Codephreak · <a href="https://bankon.pythai.net">bankon.pythai.net</a> · about 12 minutes to read</p>\n'
    '    <p class="ctas"><a class="cta fill" href="https://github.com/cypherpunk2048/quantum-standard">Read CP2048-QR</a>'
    '<a class="cta" href="https://github.com/cypherpunk4096/standard">Read the cypherpunk4096 standard</a>'
    '<a class="cta" href="#guide">Guide to the codebases</a></p>')

toc = [("summary","Summary"),("terms","Terms in plain words"),("why-now","Why now"),("architecture","The architecture"),
       ("checks","What to check"),("code","Working code"),("btc-waas","BANKON BTC WaaS"),("status","Status, as declared"),
       ("forward","Forward path"),("guide","Guide to the codebases"),("adopt","Adopt it"),("faq","Questions"),("sources","Sources")]
s = re.sub(r'<nav class="toc".*?</nav>\s*<main class="wrap">',
    lambda m: '<div class="wrap shell">\n<nav class="toc" aria-label="Contents">\n  <p class="toch">Contents</p>\n  <ol>\n'
    + "".join(f'    <li><a href="#{i}">{t}</a></li>\n' for i,t in toc) + '  </ol>\n</nav>\n\n<main>', s, count=1, flags=re.S)
rep('</main>', '</main>\n</div>')

keys = {
 "summary":"Two open standards, working code, and a rule against overclaiming. Start here if you have two minutes.",
 "why-now":"Signatures and key exchange break. Ciphers and hashes hold. Data recorded today can be opened later.",
 "architecture":"One standard tells you where a system stands. The other tells you how to build so it can move up.",
 "checks":"Compliance here is something you publish and test, and anyone can repeat the test.",
 "code":"Three public codebases show the rules applied: a key tool, a timelock and a reference token.",
 "btc-waas":"Bitcoin's own signature cannot change yet, so the vault moves everything around it to post-quantum primitives.",
 "status":"No label in this table is higher than what the code runs.",
 "forward":"The work ahead, in the order the roadmap gives it.",
 "adopt":"You need no permission and no vendor. Publish your tiers and test your interfaces.",
 "sources":"Everything above traces to a public repository or a primary source.",
}
for sid, k in keys.items():
    m = re.search(r'(<section id="%s">.*?</h2>)' % sid, s, flags=re.S); assert m, sid
    s = s.replace(m.group(1), m.group(1) + f'\n  <p class="key">{k}</p>', 1)

terms = [
 ("Shor's algorithm","The quantum method that breaks RSA and elliptic-curve keys. It is the reason today's signatures have an expiry date."),
 ("Grover's algorithm","A quantum speed-up for brute-force search. It halves the strength of ciphers and hashes, which AES-256 and SHA-256 can afford."),
 ("Post-quantum cryptography (PQC)","Schemes that run on ordinary computers and are believed to resist quantum attack."),
 ("ML-KEM (FIPS 203)","The NIST standard for agreeing on a secret key. Formerly Kyber."),
 ("ML-DSA (FIPS 204)","The main NIST standard for signatures. Formerly Dilithium."),
 ("FN-DSA / Falcon (FIPS 206, pending)","A compact lattice signature. Algorand uses it for state proofs and post-quantum accounts."),
 ("SLH-DSA (FIPS 205)","A signature built only from hash functions. Large, and conservative. Formerly SPHINCS+."),
 ("Hybrid","A classical scheme and a post-quantum scheme used together, so breaking one alone is not enough."),
 ("Crypto-agility","The signature scheme is a replaceable part and is never welded into the protocol."),
 ("Harvest now, decrypt later","Recording encrypted data and signatures today in order to break them once a quantum computer exists."),
 ("ERC-1271","The Ethereum rule that lets a contract, such as a smart account or multisig, act as a signer."),
 ("Tier-Q · Tier-A · Tier-C","The CP2048-QR labels: post-quantum live, classical but replaceable, classical and fixed."),
]
terms_html = ('<section id="terms">\n  <p class="sec">Terms</p>\n  <h2>Terms in plain words</h2>\n'
  '  <p class="key">Twelve terms carry the whole report. Skip this if you know them.</p>\n  <dl class="terms">\n'
  + "".join(f'    <div><dt>{t}</dt><dd>{d}</dd></div>\n' for t,d in terms) + '  </dl>\n</section>\n\n')
rep('<section id="why-now">', terms_html + '<section id="why-now">')

G = "https://github.com/"
def L(repo, path=None, text=None):
    url = G + repo + (f"/blob/HEAD/{path}" if path else "")
    return f'<a href="{url}">{text or (repo.split("/")[1] + ("/" + path if path else ""))}</a>'
guide_rows = [
 ("Understand the threat", L("cypherpunk2048/quantum-standard","STANDARD.md") , "Section 1: adversaries, and what breaks against what holds."),
 ("Label my own system", L("cypherpunk2048/quantum-standard","STANDARD.md") + L("cypherpunk2048/quantum-standard","RAILS.md"), "Sections 4 and 6 give the tiers and the five lines to publish. RAILS.md is a worked example over six rails."),
 ("Write a contract that can migrate", L("cypherpunk4096/standard","technical.md") + L("cypherpunk4096/liqlocker"), "C5 states the three checks. LIQlocker shows the no-signature route in zero-import Solidity."),
 ("Make a post-quantum Algorand account", L("cypherpunk4096/dmnemonic","docs/QUANTUM.md") + L("cypherpunk4096/dmnemonic","docs/USAGE.md"), "The derivation, the tool, and the rule about never crossing readings."),
 ("Protect Bitcoin custody now", L("cypherpunk4096/BANKONBTCWaaS","bankon-vault/SECURITY.md") + L("cypherpunk4096/BANKONBTCWaaS","bankon-vault/README.md"), "The declared posture, hybrid ML-KEM custody and the ML-DSA quorum. Diagnostics build, pending audit."),
 ("Follow the Ethereum path", L("cypherpunk2048/standards","eip.md") + L("cypherpunk2048/standards","erc.md"), "Account abstraction from ERC-4337 to EIP-8141, read against the tiers."),
 ("Plan a migration", L("cypherpunk2048/quantum-standard","ROADMAP.md"), "Near term, the 2026 to 2029 window, hybrid then pure, and the long horizon."),
 ("Check the claims", L("cypherpunk2048/quantum-standard","REFERENCES.md"), "The NIST, Algorand and Ethereum sources the standard rests on."),
 ("Point an agent or a model at it", f'<a href="https://raw.githubusercontent.com/cypherpunk4096/map/main/llms.txt">map/llms.txt</a>' + L("cypherpunk4096/standard","llms.txt"), "Machine-readable entry points to every public repository and to the standard."),
]
def org(name, tag, repos):
    return (f'    <div class="org">\n      <h3><a href="{G}{name}">github.com/{name}</a></h3>\n      <p>{tag}</p>\n      <ul>\n'
      + "".join(f'        <li>{L(name + "/" + r)}<br>{d}</li>\n' for r,d in repos) + '      </ul>\n    </div>\n')
guide_html = ('<section id="guide">\n  <p class="sec">Guide</p>\n  <h2>Guide to the codebases</h2>\n'
  '  <p class="key">Pick what you want to do. Each row links to the file to read first.</p>\n'
  '  <div class="tablewrap"><table>\n    <thead><tr><th>I want to</th><th>Read first</th><th>What you will find</th></tr></thead>\n    <tbody>\n'
  + "".join(f'      <tr><td><strong>{a}</strong></td><td class="go">{b}</td><td>{c}</td></tr>\n' for a,b,c in guide_rows)
  + '    </tbody>\n  </table></div>\n  <div class="col"><h3>The two organizations</h3></div>\n  <div class="orgs">\n'
  + org("cypherpunk2048", "The baseline, 2 to the 11th. Code is law, keys are identity, verification replaces trust.", [
      ("quantum-standard","CP2048-QR: the quantum-resistance standard, rail map, roadmap and references."),
      ("standards","A project-agnostic EIP and ERC reference, with EIP-8141 mapped to the tiers."),
      ("x402-rails","Payment rails anchored on the definitive EIPs."),
      ("chronos","Promised time with a measured confidence interval."),
      ("chronos.oracle","Time-truth instruments for block-denominated measurement.")])
  + org("cypherpunk4096", "The strict superset, 2 to the 12th. Five commitments, all or nothing.", [
      ("standard","The standard, with checkable requirements in technical.md and a note for machines in llms.txt."),
      ("dmnemonic","Algorand keys, Shamir sharding and Falcon-1024 post-quantum master phrases."),
      ("BANKONBTCWaaS","Wallets, diagnostics and a vault for your own Bitcoin Core node. Diagnostics build."),
      ("liqlocker","The ownerless timelock that never parses a signature."),
      ("scientific","SCIEN·TIFIC, the reference deployment at one address on every chain."),
      ("LUVwallet","An ERC-4337 smart account and custody handoff."),
      ("bitcoin","Bitcoin Core pinned at v31.0, the node version BANKON BTC WaaS ships against."),
      ("map","The map of every public repository, with llms.txt for agents.")])
  + '  </div>\n</section>\n\n')
rep('<section id="adopt">', guide_html + '<section id="adopt">')

faq_html = ('<section id="faq" class="faq">\n  <p class="sec">Questions</p>\n  <h2>Questions people ask</h2>\n'
  '  <p class="key">Short answers, each consistent with the standards above.</p>\n  <div class="col">\n'
  + "".join(f'    <h3>{q}</h3>\n    <p>{a}</p>\n' for q,a in FAQ) + '  </div>\n</section>\n\n')
rep('<section id="sources">', faq_html + '<section id="sources">')

rep('<p class="note">The outside status lines in section 02',
    '<h3>Cite or link this report</h3>\n    <p class="cite">Professor Codephreak. Quantum compliance architecture: label it by what it runs. cypherpunk2048 and cypherpunk4096, 23 December 2026. https://cypherpunk.pythai.net/</p>\n'
    '    <p>The same text is available as <a href="REPORT.md">markdown</a> and as <a href="llms.txt">llms.txt</a>. The report is CC0, like the standards it describes.</p>\n'
    '    <p class="note">The outside status lines under Why now')

# section labels: renumber in document order
n = 0
def num(m):
    global n; n += 1
    lab = m.group(1).split("·")[-1].strip()
    return f'<p class="sec">{n:02d} · {lab}</p>'
s = re.sub(r'<p class="sec">([^<]*)</p>', num, s)

rep('<p>Professor Codephreak · bankon.pythai.net · github.com/cypherpunk2048 · github.com/cypherpunk4096</p>',
    '<p><a href="https://github.com/cypherpunk2048">github.com/cypherpunk2048</a> · <a href="https://github.com/cypherpunk4096">github.com/cypherpunk4096</a> · <a href="https://bankon.pythai.net">bankon.pythai.net</a> · <a href="https://github.com/Professor-Codephreak">Professor Codephreak</a></p>\n'
    '    <p>CC0. Adopt it, extend it, hold the line. <a href="#summary">Back to top</a></p>')
rep('</body>', '''<script>
// highlight the section being read in the contents list
(function(){var L={};document.querySelectorAll('nav.toc a').forEach(function(a){L[a.getAttribute('href').slice(1)]=a});
if(!('IntersectionObserver' in window))return;
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){for(var k in L)L[k].classList.remove('on');if(L[e.target.id])L[e.target.id].classList.add('on')}})},{rootMargin:'-20% 0px -70% 0px'});
document.querySelectorAll('main section[id]').forEach(function(x){io.observe(x)})})();
</script>
</body>''')
P.write_text(s)
print(len(s), n)
