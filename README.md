# quantum-report

The source of <https://cypherpunk.pythai.net>: the public quantum compliance report of cypherpunk2048 and cypherpunk4096.

| Part | File |
|---|---|
| The report, as text | `REPORT.md` |
| The pages as served | `index.html`, `answers.html`, `waas.html`, `watch.html`, `references.html`, `site.css`, `site.js` |
| What builds the pages | `tools/site/build.py` (run `python3 -I tools/site/build.py`), from the files beside it |
| The daily feed | `updates.xml` and `watch.opml`, built by `tools/updates.php` on the host (twin: `tools/updates.py`) from `tools/feeds.json`, at the pace in `tools/updates.conf` |
| The timestamp | `qsig.json`: every tracked file by SHA-256 with the date and time, signed with qsig (Ed25519 and QS-HASH-1 together; the hash-based part is our own encoding, not FIPS 205, not audited; the date is the signer's own word). Made by `node tools/stamp.mjs` after a commit, checked by `node tools/stamp.mjs --check`. It needs [quantumsig](https://github.com/cypherpunk4096/quantumsig) cloned beside this folder, or `QSIG_LIB` naming its `quantumsig.js`. To check as a stranger: `git clone https://github.com/cypherpunk4096/quantumsig && git clone https://github.com/cypherpunk4096/quantum-report && cd quantum-report && node tools/stamp.mjs --check`, then compare the key's fingerprint with the one the site's footer shows. The key is kept outside the repository |
| For machines | `llms.txt`, `sitemap.xml`, `robots.txt` |

The hands-on page at `/icebreaker/` is its own repository: <https://github.com/cypherpunk4096/icebreaker>. Here it is the ignored folder `break/`.

## License

The BANKON license, all rights preserved, by component ([LICENSE](LICENSE)): client-facing encryption software is GPL-3.0-or-later and Apache-2.0, the server side is MIT, and the report itself is CC0 as its pages say.

Every status in the report is the tier a repository declares for itself. Nothing here loads from another site at run time.
