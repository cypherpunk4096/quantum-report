#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""updates.py: build updates.xml (Atom) and watch.opml from the public feeds named in feeds.json.

The twin of tools/updates.php, which is what runs on the site once a day. Same settings, same output.

The pages of cypherpunk.pythai.net load nothing from another host. So the feeds are read here, once a
day, and written into one same-origin file that the front page reads.

    python3 -I tools/updates.py              # read the feeds, write updates.xml and watch.opml
    python3 -I tools/updates.py --check      # read the feeds and print the count for each, write nothing
    python3 -I tools/updates.py --show       # print the settings in force and stop

It is written to be a quiet neighbour on a shared machine and a polite visitor to each source:
one feed at a time, at the lowest scheduling priority, with a pause between sources, a ceiling on
download speed, compressed transfers, and "has it changed?" requests (ETag / Last-Modified), so a feed
that has not changed costs a few hundred bytes. updates.xml is rewritten only when an entry changed.

SETTINGS. A profile sets the pace; any single value can be set over it. Order of precedence:
environment variable, then tools/updates.conf (lines of NAME=value, # for comments), then the profile.

    UPDATES_PROFILE   throttled | careful | sane          default: throttled
                        throttled   32 kB/s, 6 s between sources, start delayed up to 300 s at random
                        careful    128 kB/s, 2 s between sources, start delayed up to 60 s
                        sane       no speed ceiling, 0.3 s between sources, no start delay
    UPDATES_RATE_KBPS  download ceiling in kB/s, 0 for none
    UPDATES_DELAY      seconds to rest between sources
    UPDATES_JITTER     the start is delayed by a random time up to this many seconds
    UPDATES_TIMEOUT    seconds to wait for one source                    default: 25
    UPDATES_MAX_BYTES  largest feed accepted, after decompression        default: 4000000
    UPDATES_PER        entries kept from each source                     default: 4
    UPDATES_TOTAL      entries kept in all                               default: 128
    UPDATES_NICE       scheduling priority added, 0 to 19                default: 19
    UPDATES_CONDITIONAL  1 to ask "changed?" first, 0 to always download default: 1
    UPDATES_BACKOFF    1 to rest a failing source (a day, two, four, up to eight), 0 to try every run
    UPDATES_ONLY       comma-separated words; only sources whose name contains one are read
    UPDATES_SKIP       comma-separated words; sources whose name contains one are left out
    UPDATES_BUDGET     stop reading new sources after this many seconds  default: 900
    UPDATES_STATE      folder for the small memory of ETags              default: ~/.cache/cypherpunk-updates
    UPDATES_OUT        folder to write updates.xml and watch.opml        default: the folder above tools/

Standard library only; runs on Python 3.6 and later. Titles are taken as plain text; nothing from a
feed is ever written as markup. Only https links are kept.
"""
import sys, os, re, html, json, time, zlib, random, datetime, urllib.request, urllib.error, urllib.parse, email.utils, pathlib
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape, quoteattr

SITE = 'https://cypherpunk.pythai.net/'
HERE = pathlib.Path(__file__).resolve().parent
PROFILES = {
    'throttled': {'RATE_KBPS': 32, 'DELAY': 6, 'JITTER': 300},
    'careful': {'RATE_KBPS': 128, 'DELAY': 2, 'JITTER': 60},
    'sane': {'RATE_KBPS': 0, 'DELAY': 0.3, 'JITTER': 0},
}
DEFAULTS = {'PROFILE': 'throttled', 'TIMEOUT': 25, 'MAX_BYTES': 4000000, 'PER': 4, 'TOTAL': 128, 'NICE': 19, 'CONDITIONAL': 1, 'BACKOFF': 1,
            'ONLY': '', 'SKIP': '', 'BUDGET': 900, 'STATE': '~/.cache/cypherpunk-updates', 'OUT': str(HERE.parent)}
TEXT = ('PROFILE', 'ONLY', 'SKIP', 'STATE', 'OUT')

def settings():
    conf = {}
    f = HERE / 'updates.conf'
    if f.is_file():
        for line in f.read_text(encoding='utf-8').splitlines():
            line = line.split('#', 1)[0].strip()
            if '=' in line:
                k, v = line.split('=', 1); conf[k.strip().upper().replace('UPDATES_', '')] = v.strip()
    def raw(k): return os.environ.get('UPDATES_' + k, conf.get(k))
    prof = (raw('PROFILE') or DEFAULTS['PROFILE']).lower()
    if prof not in PROFILES: sys.exit('unknown profile %r: use one of %s' % (prof, ', '.join(PROFILES)))
    out = dict(DEFAULTS); out.update(PROFILES[prof]); out['PROFILE'] = prof
    for k in list(out):
        v = raw(k)
        if v is None or v == '': continue
        if k in TEXT: out[k] = v
        else:
            try: out[k] = float(v) if k in ('DELAY', 'RATE_KBPS') else int(float(v))
            except ValueError: sys.exit('UPDATES_%s must be a number, got %r' % (k, v))
    out['NICE'] = max(0, min(19, out['NICE'])); out['PER'] = max(1, out['PER']); out['TOTAL'] = max(1, out['TOTAL'])
    return out

FEEDS = json.loads((HERE / 'feeds.json').read_text(encoding='utf-8'))['feeds']     # shared with tools/updates.php

def local(tag): return tag.rsplit('}', 1)[-1].lower()
def text(s):
    s = html.unescape(re.sub(r'<[^>]*>', ' ', s or ''))
    return re.sub(r'\s+', ' ', ''.join(c for c in s if c >= ' ' or c == '\n')).strip()[:220]
def when(s):
    s = (s or '').strip()
    if not s: return None
    try: d = email.utils.parsedate_to_datetime(s)
    except Exception:
        m = re.match(r'(\d{4})-(\d\d)-(\d\d)(?:[T ](\d\d):(\d\d)(?::(\d\d))?(?:\.\d+)?\s*(Z|[+-]\d\d:?\d\d)?)?$', s)
        if not m: return None
        y, mo, da, h, mi, se, tz = m.groups()
        off = datetime.timedelta(0)
        if tz and tz != 'Z':
            t = tz.replace(':', ''); off = datetime.timedelta(hours=int(t[1:3]), minutes=int(t[3:5])) * (1 if t[0] == '+' else -1)
        try: d = datetime.datetime(int(y), int(mo), int(da), int(h or 0), int(mi or 0), int(se or 0), tzinfo=datetime.timezone.utc) - off
        except ValueError: return None
    if d is None: return None
    if d.tzinfo is None: d = d.replace(tzinfo=datetime.timezone.utc)
    return d.astimezone(datetime.timezone.utc)
ISO = lambda d: d.strftime('%Y-%m-%dT%H:%M:%SZ')

def fetch(url, S, memo):
    """Returns (body or None when unchanged, etag, last-modified, bytes on the wire)."""
    h = {'User-Agent': 'feedreader/1.0', 'Accept': 'application/atom+xml, application/rss+xml, application/xml, text/xml, application/json', 'Accept-Encoding': 'gzip'}
    if S['CONDITIONAL'] and memo:
        if memo.get('etag'): h['If-None-Match'] = memo['etag']
        if memo.get('modified'): h['If-Modified-Since'] = memo['modified']
    try: r = urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=S['TIMEOUT'])
    except urllib.error.HTTPError as e:
        if e.code == 304: return None, memo.get('etag'), memo.get('modified'), 0
        raise
    with r:
        site = lambda u: '.'.join((urllib.parse.urlsplit(u).hostname or '').lower().split('.')[-2:])
        if not r.geturl().startswith('https://') or site(r.geturl()) != site(url): raise ValueError('redirected to another site; refused')
        gz = 'gzip' in (r.headers.get('Content-Encoding') or '').lower()
        unz = zlib.decompressobj(16 + zlib.MAX_WBITS) if gz else None
        rate = S['RATE_KBPS'] * 1000.0
        chunk = 4096 if rate and rate < 64000 else 16384
        out, wire, size, t0 = [], 0, 0, time.monotonic()
        while True:
            b = r.read(chunk)
            if not b: break
            wire += len(b)
            if unz:
                b = unz.decompress(b, S['MAX_BYTES'] + 1 - size)
                if unz.unconsumed_tail: raise ValueError('feed larger than the limit')
            size += len(b); out.append(b)
            if size > S['MAX_BYTES']: raise ValueError('feed larger than the limit')
            if rate:                                             # hold the average speed under the ceiling
                ahead = wire / rate - (time.monotonic() - t0)
                if ahead > 0: time.sleep(min(ahead, 5))
        return b''.join(out), r.headers.get('ETag'), r.headers.get('Last-Modified'), wire

def parse(body, per):
    if b'<!ENTITY' in body: raise ValueError('feed declares entities; refused')
    out = []
    for node in ET.fromstring(body).iter():
        if local(node.tag) not in ('item', 'entry'): continue
        title = link = date = None
        for c in node:
            n = local(c.tag)
            if n == 'title' and title is None: title = text(''.join(c.itertext()))
            elif n == 'link':
                href = c.get('href') or (c.text or '').strip()
                if href and c.get('rel', 'alternate') == 'alternate' and link is None: link = href
            elif n in ('pubdate', 'updated', 'published', 'date') and date is None: date = when(c.text)
        if title and link and link.startswith('https://') and not re.search(r'[\s"<>]', link) and date: out.append((date, title, link))
    out.sort(reverse=True)
    return [[ISO(d), t, l] for d, t, l in out[:per]]

def money(a):
    for n, w in ((1e9, 'billion'), (1e6, 'million'), (1e3, 'thousand')):
        if a >= n: return 'about $' + ('%.1f' % (a / n)).rstrip('0').rstrip('.') + ' ' + w
    return 'about $' + format(int(a), ',')
def parse_watcher(body, per, home):
    """The public news file of watcher.pythai.net: exploits, with the loss where one has been stated."""
    d = json.loads(body.decode('utf-8')); out = []
    for x in d['items']:
        if not isinstance(x, dict) or x.get('kind') != 'exploit' or not x.get('title') or not x.get('at'): continue
        a = x.get('amount'); a = float(a) if isinstance(a, (int, float)) else 0.0; how = text(str(x.get('how') or ''))
        t = text(str(x['title'])) + ': ' + (money(a) + ' lost' if a > 0 else 'exploited, loss not stated') + (' (' + how + ')' if how else '')
        u = str(x.get('url') or '')
        if not u.startswith('https://') or re.search(r'[\s"<>]', u): u = home + '#' + urllib.parse.quote(str(x['id']) if re.fullmatch(r'[a-z0-9-]{1,120}', str(x.get('id') or '')) else str(x['title'])[:60] + '-' + str(int(x['at'] / 1000)), safe='')  # the watcher's own name for the entry opens its page there
        out.append([ISO(datetime.datetime.fromtimestamp(int(x['at'] / 1000), datetime.timezone.utc)), text(t), u, 'event' if a > 0 else 'warning'])
    out.sort(reverse=True)
    return out[:per]

def write_if_changed(path, textv, same):
    """same(old, new) decides whether the file needs rewriting; the write is atomic."""
    try: old = path.read_text(encoding='utf-8')
    except OSError: old = None
    if old is not None and same(old, textv): return False
    tmp = path.with_name(path.name + '.tmp'); tmp.write_text(textv, encoding='utf-8'); os.replace(str(tmp), str(path)); return True

def main():
    S = settings()
    if '--show' in sys.argv:
        for k in sorted(S): print('UPDATES_%-12s %s' % (k, S[k]))
        return 0
    check = '--check' in sys.argv
    try: os.nice(S['NICE'])
    except (OSError, AttributeError): pass
    state_dir = pathlib.Path(os.path.expanduser(S['STATE']))
    try: state_dir.mkdir(parents=True, exist_ok=True)
    except OSError: state_dir = HERE
    lock = None
    try:
        import fcntl
        lock = open(str(state_dir / 'lock'), 'w'); fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except ImportError: pass
    except OSError:
        print('another run is in progress; leaving it to finish'); return 0
    sf = state_dir / 'state.json'
    try: state = json.loads(sf.read_text(encoding='utf-8'))
    except (OSError, ValueError): state = {}
    if S['JITTER'] > 0 and not check: time.sleep(random.uniform(0, S['JITTER']))
    only = [w.strip().lower() for w in S['ONLY'].split(',') if w.strip()]
    skip = [w.strip().lower() for w in S['SKIP'].split(',') if w.strip()]
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    horizon = ISO(now + datetime.timedelta(days=1))
    entries, live, wire_total, started, first = [], 0, 0, time.monotonic(), True
    for F in FEEDS:
        group, name, home, feed = F['group'], F['name'], F['home'], F['feed']
        per = max(S['PER'], int(F.get('per', 0))); low = name.lower()
        if (only and not any(w in low for w in only)) or any(w in low for w in skip): continue
        memo = state.get(feed, {})
        if time.monotonic() - started > S['BUDGET']:
            got, note = memo.get('entries', []), 'kept (time budget reached)'
        elif S['BACKOFF'] and memo.get('next', 0) > now.timestamp():
            got, note = memo.get('entries', []), 'resting after %d failure(s)' % memo.get('fails', 1)
        else:
            if not first and S['DELAY'] > 0: time.sleep(S['DELAY'])
            first = False
            try:
                body, etag, mod, wire = fetch(feed, S, memo)
                wire_total += wire
                if body is None:
                    got, note = memo.get('entries', []), 'unchanged'; memo['fails'] = 0; memo['next'] = 0; state[feed] = memo
                else:
                    got = parse_watcher(body, max(per, 8), home) if F.get('kind') == 'watcher' else parse(body, max(per, 8))
                    note = '%d bytes' % wire
                    state[feed] = {'etag': etag, 'modified': mod, 'entries': got, 'fails': 0, 'next': 0}
            except Exception as e:
                fails = memo.get('fails', 0) + 1
                memo = dict(memo, fails=fails, next=now.timestamp() + min(2 ** (fails - 1), 8) * 86400 - 3600); state[feed] = memo
                got, note = memo.get('entries', []), 'kept (%s: %s)' % (type(e).__name__, str(e)[:60])
        got = [g for g in got if g[0] <= horizon][:per]
        print('  %2d  %-38s %s' % (len(got), name, note))
        if got: live += 1
        entries += [(g[0], g[1], g[2], group, name, home, g[3] if len(g) > 3 else F.get('tone', 'note')) for g in got]
    entries.sort(key=lambda e: e[0], reverse=True)
    entries = entries[:S['TOTAL']]
    print('%d entries from %d sources; %d bytes on the wire in %d s; profile %s' % (len(entries), live, wire_total, time.monotonic() - started, S['PROFILE']))
    if check: return 0 if entries else 1
    try: sf.write_text(json.dumps(state), encoding='utf-8')
    except OSError: pass
    if not entries: return 1
    root = pathlib.Path(os.path.expanduser(S['OUT']))
    a = ['<?xml version="1.0" encoding="utf-8"?>', '<feed xmlns="http://www.w3.org/2005/Atom">',
         '  <title>cypherpunk.pythai.net: security updates from major open sources</title>',
         '  <subtitle>Headlines and links only, read from each source\'s own public feed. Each entry belongs to its source.</subtitle>',
         '  <id>%supdates.xml</id>' % SITE, '  <link rel="self" type="application/atom+xml" href="%supdates.xml"/>' % SITE,
         '  <link rel="alternate" type="text/html" href="%swatch.html"/>' % SITE, '  <updated>%s</updated>' % ISO(now),
         '  <author><name>cypherpunk.pythai.net</name></author>', '  <generator>tools/updates</generator>']
    for d, t, l, group, name, home, tone in entries:
        a += ['  <entry>', '    <title>%s</title>' % escape(t), '    <link rel="alternate" href=%s/>' % quoteattr(l), '    <id>%s</id>' % escape(l),
              '    <updated>%s</updated>' % d, '    <category term=%s/>' % quoteattr(group), '    <category scheme="tone" term=%s/>' % quoteattr(tone),
              '    <source><title>%s</title><link rel="alternate" href=%s/></source>' % (escape(name), quoteattr(home)), '  </entry>']
    a.append('</feed>')
    strip = lambda x: re.sub(r'  <updated>[^<]*</updated>\n(?=  <author>)', '', x)         # the build time alone is no change
    wrote = write_if_changed(root / 'updates.xml', '\n'.join(a) + '\n', lambda o, n: strip(o) == strip(n))
    o = ['<?xml version="1.0" encoding="utf-8"?>', '<opml version="2.0">', '  <head>', '    <title>cypherpunk.pythai.net: the feeds this site watches</title>', '  </head>', '  <body>']
    seen = []
    for f in FEEDS:
        if f['group'] not in seen: seen.append(f['group'])
    for g in seen:
        rows = ['      <outline type="rss" text=%s xmlUrl=%s htmlUrl=%s/>' % (quoteattr(f['name']), quoteattr(f['feed']), quoteattr(f['home'])) for f in FEEDS if f['group'] == g and f.get('kind', 'xml') == 'xml']
        if rows: o += ['    <outline text=%s>' % quoteattr(g)] + rows + ['    </outline>']
    o += ['  </body>', '</opml>']
    write_if_changed(root / 'watch.opml', '\n'.join(o) + '\n', lambda x, y: x == y)
    print('updates.xml %s' % ('written' if wrote else 'unchanged, left as it was'))
    return 0

if __name__ == '__main__': sys.exit(main())
