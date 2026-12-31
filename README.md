# quantum-report

The source of <https://cypherpunk.pythai.net>: the public quantum compliance report of cypherpunk2048 and cypherpunk4096.

| Part | File |
|---|---|
| The report, as text | `REPORT.md` |
| The pages as served | `index.html`, `answers.html`, `waas.html`, `watch.html`, `references.html`, `site.css`, `site.js` |
| What builds the pages | `tools/site/build.py` (run `python3 -I tools/site/build.py`), from the files beside it |
| The daily feed | `updates.xml` and `watch.opml`, built by `tools/updates.php` on the host (twin: `tools/updates.py`) from `tools/feeds.json`, at the pace in `tools/updates.conf` |
| For machines | `llms.txt`, `sitemap.xml`, `robots.txt` |

The hands-on page at `/icebreaker/` is its own repository: <https://github.com/cypherpunk4096/icebreaker>. Here it is the ignored folder `break/`.

Every status in the report is the tier a repository declares for itself. Nothing here loads from another site at run time.
