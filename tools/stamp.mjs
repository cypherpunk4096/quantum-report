#!/usr/bin/env node
// SPDX-License-Identifier: GPL-3.0-or-later OR Apache-2.0
// stamp.mjs: a signed statement of what this repository held, and when.
//   node tools/stamp.mjs            sign the files git tracks, write qsig.json
//   node tools/stamp.mjs --check    check qsig.json against the files here
// The signature is a qsig (quantumsig): Ed25519 and QS-HASH-1 together, both required. QS-HASH-1 is a hash-based
// scheme in our own encoding: not FIPS 205, not audited. The date is the signer's own word: nothing outside vouches for it.
// The key lives in one place, outside the repository, and its counter is saved before a signature leaves.
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync, existsSync, mkdirSync, renameSync, chmodSync } from 'node:fs';
import { homedir } from 'node:os'; import { join, dirname } from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..'), OUT = join(ROOT, 'qsig.json'), CONTEXT = 'quantum-report-timestamp';
const LIB = process.env.QSIG_LIB || join(ROOT, '..', 'quantumsig', 'quantumsig.js'), KEY = process.env.QSIG_KEY || join(homedir(), '.config', 'qsig', 'quantum-report.json');
const Q = await import(pathToFileURL(LIB).href), git = (...a) => execFileSync('git', ['-C', ROOT, ...a], { encoding: 'utf8' }).trim();
const b64 = (u) => Buffer.from(u).toString('base64url'), un = (s) => new Uint8Array(Buffer.from(s, 'base64url')), utf8 = (s) => new TextEncoder().encode(s);
const files = () => git('ls-files', '-z').split('\0').filter((p) => p && p !== 'qsig.json').sort().map((path) => ({ path, sha256: createHash('sha256').update(readFileSync(join(ROOT, path))).digest('hex') }));
const lines = (l) => l.map((f) => f.sha256 + '  ' + f.path).join('\n');

if (process.argv.includes('--check')) {
  const j = JSON.parse(readFileSync(OUT, 'utf8')), st = JSON.parse(j.statement), pub = un(j.publicKey);
  const signed = await Q.verify(pub, utf8(j.statement), un(j.signature), j.context, { need: ['QS-HASH-1'] }), same = lines(st.files) === lines(files());
  console.log(`signature ${signed ? 'good' : 'BAD'} · key ${Q.fingerprint(pub)} · said to be signed ${st.at} · ${st.files.length} files ${same ? 'as signed' : 'CHANGED since'}`);
  process.exit(signed && same && j.context === CONTEXT ? 0 : 1);
}
let secret;
if (existsSync(KEY)) secret = await Q.importSecret(readFileSync(KEY, 'utf8'));
else { mkdirSync(dirname(KEY), { recursive: true, mode: 0o700 }); secret = (await Q.keygen(['Ed25519', 'QS-HASH-1'])).secret; console.log('a new key was made:', KEY); }
if (existsSync(OUT)) try { const j = JSON.parse(readFileSync(OUT, 'utf8')); Q.advance(secret, await Q.counters(un(j.publicKey), utf8(j.statement), un(j.signature), j.context)); } catch { /* signed by another key, or not a signature: nothing to move past */ }
if (Q.left(secret) < 1) throw new Error('This key has no signatures left. Make a new one and say so.');
const statement = JSON.stringify({ qsig: 1, app: 'quantum-report', site: 'https://cypherpunk.pythai.net', at: new Date().toISOString(), commit: git('rev-parse', 'HEAD'), files: files() });
const signature = await Q.sign(secret, utf8(statement), CONTEXT);
writeFileSync(KEY + '.tmp', await Q.exportSecret(secret), { mode: 0o600 }); renameSync(KEY + '.tmp', KEY); chmodSync(KEY, 0o600); // the moved counter first
if (!(await Q.verify(secret.publicKey, utf8(statement), signature, CONTEXT, { need: ['QS-HASH-1'] }))) throw new Error('The signature just made does not check');
writeFileSync(OUT, JSON.stringify({ qsig: 1, context: CONTEXT, fingerprint: Q.fingerprint(secret.publicKey), schemes: ['Ed25519', 'QS-HASH-1'], statement, publicKey: b64(secret.publicKey), signature: b64(signature) }, null, 1) + '\n');
console.log(`qsig.json: ${JSON.parse(statement).files.length} files, signed ${JSON.parse(statement).at}, key ${Q.fingerprint(secret.publicKey)}, ${Q.left(secret)} signatures left`);
