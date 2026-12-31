<?php
// SPDX-License-Identifier: MIT
/* updates.php: build updates.xml (Atom) and watch.opml from the public feeds named in feeds.json.
 *
 * The pages of cypherpunk.pythai.net load nothing from another host. So the feeds are read here, on the
 * site's own machine, once a day, and written into one same-origin file that the pages read.
 * This is the twin of tools/updates.py, with the same settings and the same output.
 *
 *   php tools/updates.php                         read the feeds, write updates.xml and watch.opml
 *   php tools/updates.php --check                 read and report, write nothing
 *   php tools/updates.php --show                  print the settings in force and stop
 *   php tools/updates.php --profile=sane --jitter=0     any setting can be given this way
 *
 * A quiet neighbour and a polite visitor: one source at a time, lowest scheduling priority, a pause
 * between sources, a ceiling on download speed, compressed transfers, and "has it changed?" requests
 * (ETag / Last-Modified). A source that fails is left alone for a day, then two, then four, up to
 * eight, and Retry-After is obeyed. A redirect to another site is refused. updates.xml is rewritten
 * only when an entry changed. The last run is described in tools/updates.log.
 *
 * SETTINGS. Precedence: --name=value on the command line, then the environment (UPDATES_NAME), then
 * tools/updates.conf (lines of NAME=value, # for comments), then the profile.
 *
 *   PROFILE      throttled | careful | sane         default: throttled
 *                  throttled   32 kB/s, 6 s between sources, start delayed up to 300 s at random
 *                  careful    128 kB/s, 2 s between sources, start delayed up to 60 s
 *                  sane       no speed ceiling, 0.3 s between sources, no start delay
 *   RATE_KBPS    download ceiling in kB/s, 0 for none
 *   DELAY        seconds to rest between sources
 *   JITTER       the start is delayed by a random time up to this many seconds
 *   TIMEOUT      seconds a source may stall before it is given up     default: 25
 *   MAX_BYTES    largest feed accepted, after decompression           default: 4000000
 *   PER          entries kept from each source                        default: 4
 *   TOTAL        entries kept in all                                  default: 128
 *   NICE         scheduling priority added, 0 to 19                   default: 19
 *   CONDITIONAL  1 to ask "changed?" first, 0 to always download      default: 1
 *   BACKOFF      1 to rest a failing source, 0 to try it every run    default: 1
 *   ONLY, SKIP   comma-separated words matched against source names
 *   BUDGET       stop reading new sources after this many seconds     default: 900
 *   STATE        folder for the small memory of ETags                 default: ~/.cache/cypherpunk-updates
 *   OUT          folder to write updates.xml and watch.opml           default: the folder above tools/
 *
 * Nothing from a feed is ever written as markup; titles are plain text and only https links are kept.
 */
if (PHP_SAPI !== 'cli') { http_response_code(404); exit; }          // never from the web
const SITE = 'https://cypherpunk.pythai.net/';
const PROFILES = ['throttled' => ['RATE_KBPS' => 32, 'DELAY' => 6, 'JITTER' => 300], 'careful' => ['RATE_KBPS' => 128, 'DELAY' => 2, 'JITTER' => 60], 'sane' => ['RATE_KBPS' => 0, 'DELAY' => 0.3, 'JITTER' => 0]];
const TEXT = ['PROFILE', 'ONLY', 'SKIP', 'STATE', 'OUT'];

function settings(array $argv): array {
    $d = ['PROFILE' => 'throttled', 'TIMEOUT' => 25, 'MAX_BYTES' => 4000000, 'PER' => 4, 'TOTAL' => 128, 'NICE' => 19, 'CONDITIONAL' => 1, 'BACKOFF' => 1,
          'ONLY' => '', 'SKIP' => '', 'BUDGET' => 900, 'STATE' => '~/.cache/cypherpunk-updates', 'OUT' => dirname(__DIR__)];
    $conf = [];
    if (is_file(__DIR__ . '/updates.conf')) foreach (file(__DIR__ . '/updates.conf', FILE_IGNORE_NEW_LINES) as $line) {
        $line = trim(explode('#', $line, 2)[0]);
        if (strpos($line, '=') !== false) { [$k, $v] = explode('=', $line, 2); $conf[str_replace('UPDATES_', '', strtoupper(trim($k)))] = trim($v); }
    }
    $arg = [];
    foreach ($argv as $a) if (preg_match('/^--([a-z_]+)=(.*)$/i', $a, $m)) $arg[strtoupper($m[1])] = $m[2];
    $raw = function (string $k) use ($arg, $conf) { $e = getenv('UPDATES_' . $k); return $arg[$k] ?? ($e !== false ? $e : ($conf[$k] ?? null)); };
    $p = strtolower($raw('PROFILE') ?? $d['PROFILE']);
    if (!isset(PROFILES[$p])) { fwrite(STDERR, "unknown profile $p\n"); exit(2); }
    $s = array_merge($d, PROFILES[$p]); $s['PROFILE'] = $p;
    foreach ($s as $k => $_) {
        $v = $raw($k); if ($v === null || $v === '') continue;
        if (in_array($k, TEXT, true)) $s[$k] = $v;
        elseif (!is_numeric($v)) { fwrite(STDERR, "UPDATES_$k must be a number\n"); exit(2); }
        else $s[$k] = in_array($k, ['DELAY', 'RATE_KBPS'], true) ? (float) $v : (int) $v;
    }
    $s['NICE'] = max(0, min(19, $s['NICE'])); $s['PER'] = max(1, $s['PER']); $s['TOTAL'] = max(1, $s['TOTAL']);
    return $s;
}
function home(string $p): string { return $p !== '' && $p[0] === '~' ? (getenv('HOME') ?: '/tmp') . substr($p, 1) : $p; }
function plain(string $s): string {
    $s = html_entity_decode(preg_replace('/<[^>]*>/', ' ', $s), ENT_QUOTES | ENT_HTML5, 'UTF-8');
    $s = trim(preg_replace('/\s+/u', ' ', preg_replace('/[\x00-\x09\x0B-\x1F\x7F]/', '', $s)) ?? '');
    return function_exists('mb_substr') ? mb_substr($s, 0, 220, 'UTF-8') : substr($s, 0, 220);
}
function iso(int $t): string { return gmdate('Y-m-d\TH:i:s\Z', $t); }
function site(string $host): string { $p = explode('.', strtolower($host)); return implode('.', array_slice($p, -2)); }   // github.com, kernel.org

/** Returns [body or null when unchanged, etag, last-modified, bytes on the wire, retry-after seconds]. Throws on failure. */
function fetch(string $url, array $S, array $memo): array {
    $h = ['Accept: application/atom+xml, application/rss+xml, application/xml, text/xml, application/json'];
    if ($S['CONDITIONAL'] && $memo) { if (!empty($memo['etag'])) $h[] = 'If-None-Match: ' . $memo['etag']; if (!empty($memo['modified'])) $h[] = 'If-Modified-Since: ' . $memo['modified']; }
    $body = ''; $head = []; $big = false;
    $c = curl_init($url);
    curl_setopt_array($c, [
        CURLOPT_USERAGENT => 'feedreader/1.0', CURLOPT_HTTPHEADER => $h, CURLOPT_ENCODING => '',
        CURLOPT_PROTOCOLS => CURLPROTO_HTTPS, CURLOPT_REDIR_PROTOCOLS => CURLPROTO_HTTPS, CURLOPT_FOLLOWLOCATION => true, CURLOPT_MAXREDIRS => 3,
        CURLOPT_CONNECTTIMEOUT => 10, CURLOPT_LOW_SPEED_LIMIT => 200, CURLOPT_LOW_SPEED_TIME => $S['TIMEOUT'], CURLOPT_TIMEOUT => $S['RATE_KBPS'] > 0 ? max($S['TIMEOUT'] * 4, 240) : max($S['TIMEOUT'] * 2, 60),
        CURLOPT_MAX_RECV_SPEED_LARGE => (int) ($S['RATE_KBPS'] * 1000), CURLOPT_BUFFERSIZE => 4096,
        CURLOPT_HEADERFUNCTION => function ($c, $line) use (&$head) { if (strpos($line, ':') !== false) { [$k, $v] = explode(':', $line, 2); $head[strtolower(trim($k))] = trim($v); } return strlen($line); },
        CURLOPT_WRITEFUNCTION => function ($c, $data) use (&$body, &$big, $S) { $body .= $data; if (strlen($body) > $S['MAX_BYTES']) { $big = true; return 0; } return strlen($data); },
    ]);
    $ok = curl_exec($c); $code = curl_getinfo($c, CURLINFO_RESPONSE_CODE); $wire = (int) curl_getinfo($c, CURLINFO_SIZE_DOWNLOAD); $end = (string) curl_getinfo($c, CURLINFO_EFFECTIVE_URL); $err = curl_error($c); curl_close($c);
    $retry = isset($head['retry-after']) ? (is_numeric($head['retry-after']) ? (int) $head['retry-after'] : max(0, (int) strtotime($head['retry-after']) - time())) : 0;
    if ($big) throw new RuntimeException('feed larger than the limit');
    if ($code === 304) return [null, $memo['etag'] ?? null, $memo['modified'] ?? null, $wire, 0];
    if (!$ok) throw new RuntimeException($err ?: 'no answer');
    if (site((string) parse_url($end, PHP_URL_HOST)) !== site((string) parse_url($url, PHP_URL_HOST))) throw new RuntimeException('redirected to another site; refused');
    if ($code !== 200) { $e = new RuntimeException("answered $code"); $e->retry = $retry; throw $e; }
    return [$body, $head['etag'] ?? null, $head['last-modified'] ?? null, $wire, 0];
}
function parse_xml(string $body, int $per): array {
    if (stripos($body, '<!ENTITY') !== false) throw new RuntimeException('feed declares entities; refused');
    $doc = new DOMDocument(); libxml_use_internal_errors(true);
    if (!$doc->loadXML($body, LIBXML_NONET | LIBXML_NOCDATA | LIBXML_COMPACT)) { libxml_clear_errors(); throw new RuntimeException('not well-formed XML'); }
    libxml_clear_errors(); $out = [];
    foreach (['item', 'entry'] as $tag) foreach ($doc->getElementsByTagNameNS('*', $tag) as $node) {
        $title = $link = $date = null;
        foreach ($node->childNodes as $c) {
            if ($c->nodeType !== XML_ELEMENT_NODE) continue; $n = strtolower($c->localName);
            if ($n === 'title' && $title === null) $title = plain($c->textContent);
            elseif ($n === 'link' && $link === null) { $href = $c->getAttribute('href') ?: trim($c->textContent); $rel = $c->getAttribute('rel') ?: 'alternate'; if ($href && $rel === 'alternate') $link = $href; }
            elseif (in_array($n, ['pubdate', 'updated', 'published', 'date'], true) && $date === null) { $t = strtotime(trim($c->textContent)); if ($t !== false && $t > 0) $date = $t; }
        }
        if ($title && $link && strpos($link, 'https://') === 0 && !preg_match('/[\s"<>]/', $link) && $date) $out[] = [iso($date), $title, $link];
    }
    rsort($out); return array_slice($out, 0, $per);
}
function money(float $a): string { foreach ([[1e9, 'billion'], [1e6, 'million'], [1e3, 'thousand']] as [$n, $w]) if ($a >= $n) return 'about $' . rtrim(rtrim(number_format($a / $n, 1, '.', ''), '0'), '.') . ' ' . $w; return 'about $' . number_format($a, 0, '.', ','); }
/** The public news file of watcher.pythai.net: exploits, with the loss where one has been stated. */
function parse_watcher(string $body, int $per, string $home): array {
    $d = json_decode($body, true); if (!is_array($d) || !isset($d['items']) || !is_array($d['items'])) throw new RuntimeException('not the expected JSON');
    $out = [];
    foreach ($d['items'] as $x) {
        if (!is_array($x) || ($x['kind'] ?? '') !== 'exploit' || empty($x['title']) || empty($x['at'])) continue;
        $amount = isset($x['amount']) && is_numeric($x['amount']) ? (float) $x['amount'] : 0; $how = plain((string) ($x['how'] ?? ''));
        $t = plain((string) $x['title']) . ': ' . ($amount > 0 ? money($amount) . ' lost' : 'exploited, loss not stated') . ($how !== '' ? ' (' . $how . ')' : '');
        $u = (string) ($x['url'] ?? ''); if (strpos($u, 'https://') !== 0 || preg_match('/[\s"<>]/', $u)) $u = $home . '#' . rawurlencode(preg_match('/^[a-z0-9-]{1,120}$/D', (string) ($x['id'] ?? '')) ? (string) $x['id'] : substr((string) $x['title'], 0, 60) . '-' . (int) ($x['at'] / 1000)); // the watcher's own name for the entry opens its page there
        $out[] = [iso((int) ($x['at'] / 1000)), plain($t), $u, $amount > 0 ? 'event' : 'warning'];
    }
    rsort($out); return array_slice($out, 0, $per);
}
function put_if_changed(string $path, string $text, callable $same): bool {
    $old = is_file($path) ? file_get_contents($path) : null;
    if ($old !== null && $old !== false && $same($old, $text)) return false;
    file_put_contents($path . '.tmp', $text); rename($path . '.tmp', $path); return true;
}
function x(string $s): string { return htmlspecialchars($s, ENT_XML1 | ENT_QUOTES, 'UTF-8'); }

$S = settings($argv);
if (in_array('--show', $argv, true)) { ksort($S); foreach ($S as $k => $v) printf("UPDATES_%-12s %s\n", $k, $v); exit(0); }
$check = in_array('--check', $argv, true);
if (function_exists('proc_nice')) @proc_nice($S['NICE']);
@set_time_limit(0);
$dir = home($S['STATE']); if (!is_dir($dir) && !@mkdir($dir, 0700, true)) $dir = sys_get_temp_dir();
$lock = fopen($dir . '/lock', 'c'); if (!$lock || !flock($lock, LOCK_EX | LOCK_NB)) { echo "another run is in progress; leaving it to finish\n"; exit(0); }
$sf = $dir . '/state.json'; $state = is_file($sf) ? (json_decode((string) file_get_contents($sf), true) ?: []) : [];
$list = json_decode((string) file_get_contents(__DIR__ . '/feeds.json'), true)['feeds'] ?? [];
if (!$list) { fwrite(STDERR, "feeds.json could not be read\n"); exit(1); }
$log = []; $say = function (string $m) use (&$log) { $log[] = $m; echo $m, "\n"; };
if ($S['JITTER'] > 0 && !$check) sleep(random_int(0, (int) $S['JITTER']));
$words = fn(string $v) => array_values(array_filter(array_map('trim', explode(',', strtolower($v)))));
$only = $words($S['ONLY']); $skip = $words($S['SKIP']); $has = fn(string $n, array $w) => (bool) array_filter($w, fn($q) => strpos($n, $q) !== false);
$now = time(); $horizon = iso($now + 86400); $entries = []; $live = 0; $wireAll = 0; $t0 = microtime(true); $first = true;
foreach ($list as $f) {
    $name = $f['name']; $low = strtolower($name); $url = $f['feed']; $per = max($S['PER'], (int) ($f['per'] ?? 0));
    if (($only && !$has($low, $only)) || $has($low, $skip)) continue;
    $memo = $state[$url] ?? []; $kept = $memo['entries'] ?? [];
    if (microtime(true) - $t0 > $S['BUDGET']) { $got = $kept; $note = 'kept (time budget reached)'; }
    elseif ($S['BACKOFF'] && ($memo['next'] ?? 0) > $now) { $got = $kept; $note = 'resting until ' . gmdate('j M H:i', $memo['next']) . ' UTC after ' . ($memo['fails'] ?? 1) . ' failure(s)'; }
    else {
        if (!$first && $S['DELAY'] > 0) usleep((int) ($S['DELAY'] * 1e6)); $first = false;
        try {
            [$body, $etag, $mod, $wire] = fetch($url, $S, $memo); $wireAll += $wire;
            if ($body === null) { $got = $kept; $note = 'unchanged'; $state[$url]['fails'] = 0; $state[$url]['next'] = 0; }
            else { $got = ($f['kind'] ?? 'xml') === 'watcher' ? parse_watcher($body, max($per, 8), $f['home']) : parse_xml($body, max($per, 8)); $note = $wire . ' bytes'; $state[$url] = ['etag' => $etag, 'modified' => $mod, 'entries' => $got, 'fails' => 0, 'next' => 0]; }
        } catch (Throwable $e) {
            $fails = ($memo['fails'] ?? 0) + 1; $rest = max(min(2 ** ($fails - 1), 8) * 86400 - 3600, (int) ($e->retry ?? 0));
            $state[$url] = array_merge($memo, ['fails' => $fails, 'next' => $now + $rest]); $got = $kept; $note = 'kept (' . substr($e->getMessage(), 0, 70) . ')';
        }
    }
    $got = array_slice(array_values(array_filter($got, fn($g) => $g[0] <= $horizon)), 0, $per);
    $say(sprintf('  %2d  %-38s %s', count($got), $name, $note));
    if ($got) $live++;
    foreach ($got as $g) $entries[] = [$g[0], $g[1], $g[2], $f['group'], $name, $f['home'], $g[3] ?? ($f['tone'] ?? 'note')];
}
usort($entries, fn($a, $b) => strcmp($b[0], $a[0])); $entries = array_slice($entries, 0, $S['TOTAL']);
$say(sprintf('%d entries from %d sources; %d bytes on the wire in %d s; profile %s; %s', count($entries), $live, $wireAll, microtime(true) - $t0, $S['PROFILE'], iso($now)));
if (!$check) @file_put_contents($sf, json_encode($state));
if ($check || !$entries) exit($entries ? 0 : 1);
$out = rtrim(home($S['OUT']), '/');
$a = ['<?xml version="1.0" encoding="utf-8"?>', '<feed xmlns="http://www.w3.org/2005/Atom">', '  <title>cypherpunk.pythai.net: security updates from major open sources</title>',
      "  <subtitle>Headlines and links only, read from each source's own public feed. Each entry belongs to its source.</subtitle>",
      '  <id>' . SITE . 'updates.xml</id>', '  <link rel="self" type="application/atom+xml" href="' . SITE . 'updates.xml"/>', '  <link rel="alternate" type="text/html" href="' . SITE . 'watch.html"/>',
      '  <updated>' . iso($now) . '</updated>', '  <author><name>cypherpunk.pythai.net</name></author>', '  <generator>tools/updates</generator>'];
foreach ($entries as [$d, $t, $l, $group, $name, $homeUrl, $tone]) array_push($a, '  <entry>', '    <title>' . x($t) . '</title>', '    <link rel="alternate" href="' . x($l) . '"/>', '    <id>' . x($l) . '</id>',
      '    <updated>' . $d . '</updated>', '    <category term="' . x($group) . '"/>', '    <category scheme="tone" term="' . x($tone) . '"/>',
      '    <source><title>' . x($name) . '</title><link rel="alternate" href="' . x($homeUrl) . '"/></source>', '  </entry>');
$a[] = '</feed>';
$strip = fn(string $s) => preg_replace('/  <updated>[^<]*<\/updated>\n(?=  <author>)/', '', $s);
$wrote = put_if_changed($out . '/updates.xml', implode("\n", $a) . "\n", fn($o, $n) => $strip($o) === $strip($n));
$o = ['<?xml version="1.0" encoding="utf-8"?>', '<opml version="2.0">', '  <head>', '    <title>cypherpunk.pythai.net: the feeds this site watches</title>', '  </head>', '  <body>'];
foreach (array_values(array_unique(array_column($list, 'group'))) as $g) {
    $rows = [];
    foreach ($list as $f) if ($f['group'] === $g && ($f['kind'] ?? 'xml') === 'xml') $rows[] = '      <outline type="rss" text="' . x($f['name']) . '" xmlUrl="' . x($f['feed']) . '" htmlUrl="' . x($f['home']) . '"/>';
    if ($rows) array_push($o, '    <outline text="' . x($g) . '">', ...$rows, ...['    </outline>']);
}
array_push($o, '  </body>', '</opml>');
put_if_changed($out . '/watch.opml', implode("\n", $o) . "\n", fn($p, $q) => $p === $q);
$say('updates.xml ' . ($wrote ? 'written' : 'unchanged, left as it was'));
@file_put_contents(__DIR__ . '/updates.log', implode("\n", $log) . "\n");
