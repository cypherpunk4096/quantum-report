"""build.py: makes index.html, answers.html, waas.html, watch.html, references.html, site.css and site.js.

    python3 -I tools/site/build.py

index.source.html is the report as one long page; edit the report there. answers1.html and answers2.html hold the
answers, watch_data.py the watch links, refs_data.py the references. The feed is built apart, by tools/updates.py.
"""
import re, sys, html, hashlib, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from watch_data import WATCH
from refs_data import REFS
B = pathlib.Path(__file__).parent
ROOT = B.parent.parent
src = (B / 'index.source.html').read_text(encoding='utf-8')
E = html.escape
SITE = 'https://cypherpunk.pythai.net/'

def cut(s, a, b, start=0):
    i = s.index(a, start); j = s.index(b, i + len(a)); return i, j

# ---------- site.css ----------
i, j = cut(src, '<style>', '</style>')
css = src[i + 7:j].strip('\n')
css += r'''

/* ── v6: one stylesheet for every page; sections fold, more pages, the feed ── */
details.more,details.deep{margin:0 0 6px}
details.more>summary,details.deep>summary{cursor:pointer;list-style:none;display:flex;gap:6px 14px;align-items:baseline;flex-wrap:wrap;padding:11px 14px;max-width:46rem;
  border:var(--bw) var(--bs) var(--frame);border-radius:var(--radius);background:var(--sheet);box-shadow:var(--lift);font-family:var(--display);font-size:.84rem;color:var(--ink)}
details.more>summary::-webkit-details-marker,details.deep>summary::-webkit-details-marker{display:none}
details.more>summary::before,details.deep>summary::before{content:"+";font-weight:700;color:var(--accent);width:.9em;flex:none}
details.more[open]>summary::before,details.deep[open]>summary::before{content:"−"}
details.more>summary b,details.deep>summary b{font-weight:700;color:var(--accent)}
details.more>summary .inside{color:var(--muted);font-size:.78rem;flex:1 1 14rem;min-width:0}
details.more>summary .len{color:var(--muted);font-size:.74rem;white-space:nowrap}
details.more>summary:hover,details.deep>summary:hover{border-color:var(--accent)}
details.more>summary:focus-visible,details.deep>summary:focus-visible{outline:2px solid var(--hi);outline-offset:3px}
details.more[open]>summary,details.deep[open]>summary{margin-bottom:26px}
details.more[open]>summary .w-open,details.more:not([open])>summary .w-close{display:none}
.deep-body{border-left:3px solid var(--accent);padding:0 0 4px 18px;max-width:44rem}
.deep-body p{max-width:41rem}
.acctools{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:26px 0 0;font-family:var(--display);font-size:.8rem;color:var(--muted)}
.acctools button{font:inherit;padding:5px 12px;border:1px solid var(--rule);border-radius:var(--radius);background:var(--sheet);color:var(--ink);cursor:pointer}
.acctools button:hover{border-color:var(--accent);color:var(--accent)}
.qa-ref{font-size:.72rem;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);margin-top:21px}
.qa-links{margin:6px 0 0;padding-left:1.1em}.qa-links li{margin:3px 0}
.faq .qa-more{margin-top:18px;font-family:var(--display);font-size:.86rem}
.go{display:inline-block;margin:6px 10px 0 0;padding:9px 16px;border:2px solid var(--accent);border-radius:var(--radius);font-family:var(--display);font-size:.86rem;font-weight:700;text-decoration:none;color:var(--accent);background:var(--sheet)}
.go.fill{background:var(--accent);color:var(--paper)}
.go:hover{filter:brightness(1.12)}
.back{font-family:var(--display);font-size:.82rem;margin-top:22px}
/* the feed */
.feed{list-style:none;margin:0;padding:0;border:var(--bw) var(--bs) var(--frame);border-radius:var(--radius);background:var(--sheet);box-shadow:var(--lift);outline:1px solid var(--halo);outline-offset:4px;max-width:52rem}
.feed li{display:grid;grid-template-columns:6.2rem minmax(0,1fr);gap:2px 14px;padding:9px 14px;border-top:1px solid var(--rule);font-size:.93rem;line-height:1.4}
.feed li:first-child{border-top:0}
.feed time{font-family:var(--display);font-size:.74rem;color:var(--muted);padding-top:3px;white-space:nowrap}
.feed a{overflow-wrap:anywhere}
.feed .from{display:block;font-family:var(--display);font-size:.72rem;color:var(--muted);letter-spacing:.02em}
.feed.tall{max-height:34rem;overflow-y:auto}
.feednote{font-family:var(--display);font-size:.78rem;color:var(--muted);margin:12px 0 0;max-width:52rem}
.feedpick{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 12px;font-family:var(--display);font-size:.78rem}
.feedpick button{font:inherit;padding:4px 10px;border:1px solid var(--rule);border-radius:var(--radius);background:var(--sheet);color:var(--muted);cursor:pointer}
.feedpick button[aria-pressed="true"]{border-color:var(--accent);color:var(--accent);font-weight:700}
@media (max-width:560px){.feed li{grid-template-columns:1fr}}
/* long lists of links */
.linklist{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(17.5rem,1fr));gap:10px;max-width:none}
.linklist li{margin:0;padding:10px 13px;border:1px solid var(--rule);border-left:3px solid var(--accent);border-radius:var(--radius);background:var(--sheet);font-size:.9rem;line-height:1.4}
.linklist a{font-family:var(--display);font-size:.88rem;font-weight:700;overflow-wrap:anywhere}
.linklist span{display:block;color:var(--muted);margin-top:2px}
.reflist{margin:0;padding-left:1.3em;max-width:46rem;font-size:.95rem}
.reflist li{margin:0 0 7px;overflow-wrap:anywhere}
nav.toc .tocp{display:block;font-family:var(--display);font-size:.7rem;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);margin:22px 0 10px}
nav.toc ul{list-style:none;margin:0;padding:0 0 14px;display:flex;flex-wrap:wrap;gap:6px 20px;font-family:var(--display);font-size:.8rem}
nav.toc ul a[aria-current]{color:var(--accent);font-weight:700}
nav.toc ul li{counter-increment:none}nav.toc ul li::before{content:none}
@media (min-width:1000px){nav.toc ul{flex-direction:column;gap:9px}}
@media (max-width:999px){nav.toc .tocp{margin:0;padding:10px 0 6px}}
header.top.sub h1{font-size:clamp(1.7rem,4.4vw,2.6rem)}
.bar .links a[aria-current]{color:var(--accent)}
/* the style choice, folded: the bar shows the style in use, and a press opens the list */
.stylepick{position:relative;margin-left:auto;display:block;width:auto}
.stylepick>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:8px;padding:5px 11px;border:2px solid var(--frame);border-radius:var(--radius);background:var(--paper);font-family:var(--display);font-size:.8rem;min-height:32px}
.stylepick>summary::-webkit-details-marker{display:none}
.stylepick>summary b{color:var(--accent);font-weight:700}
.stylepick>summary::after{content:"▾";color:var(--muted);font-size:.8em}
.stylepick[open]>summary::after{content:"▴"}
.stylepick>summary:hover{border-color:var(--accent)}
.stylepick>summary:focus-visible{outline:2px solid var(--hi);outline-offset:2px}
.stylepick .tabs{position:absolute;right:0;top:calc(100% + 8px);z-index:40;display:flex;flex-direction:column;min-width:12rem;background:var(--sheet);border:var(--bw) var(--bs) var(--frame);border-radius:var(--radius);box-shadow:0 21px 34px -13px rgba(0,0,0,.6);overflow:hidden}
.stylepick .tabs button{flex:none;width:100%;text-align:left;padding:10px 14px;min-height:40px;border:0;border-top:1px solid var(--rule);border-radius:0}
.stylepick .tabs button:first-child{border-top:0}
.stylepick .tabs button[aria-checked="true"]::after{content:"  ✓"}
@media (max-width:640px){.stylepick{width:auto;margin-left:auto}.stylepick .tabs{flex:none}.stylepick .tabs button{flex:none;padding:10px 14px}.bar .wrap{flex-wrap:nowrap}}
/* tones: a word and a colour, as on watcher.pythai.net: a loss or event red, a warning orange, a release green */
.tone{display:inline-block;font:700 .62rem/1.5 var(--display);font-style:normal;letter-spacing:.08em;text-transform:uppercase;padding:0 6px;margin-right:7px;border-radius:2px;color:#0b0b0f;background:var(--rule);vertical-align:1px}
.tone.t-event{background:#ff5a52}.tone.t-warning{background:#f7931a}.tone.t-release{background:#0ecb81}.tone.t-note{background:transparent;color:var(--muted);border:1px solid var(--rule)}
/* the ticker */
.ticker{display:flex;align-items:stretch;border-bottom:1px solid var(--rule);background:var(--paper);font-family:var(--display);font-size:.78rem;overflow:hidden}
.ticker[hidden]{display:none}
.tk-lab{flex:none;display:flex;align-items:center;padding:0 14px;background:var(--accent);color:var(--paper);font-weight:700;letter-spacing:.1em;text-transform:uppercase;text-decoration:none;font-size:.7rem}
.tk-view{flex:1;min-width:0;overflow:hidden;-webkit-mask-image:linear-gradient(90deg,transparent,#000 24px,#000 calc(100% - 24px),transparent);mask-image:linear-gradient(90deg,transparent,#000 24px,#000 calc(100% - 24px),transparent)}
.tk-run{list-style:none;margin:0;padding:0;display:flex;width:max-content;white-space:nowrap}
.tk-run li{margin:0;padding:0}
.tk-run a{display:block;padding:8px 22px 8px 0;color:var(--ink);text-decoration:none}
.tk-run a:hover,.tk-run a:focus-visible{color:var(--accent);text-decoration:underline}
.tk-run a span{color:var(--muted);margin-left:9px;font-size:.92em}
.tk-run.go{animation:tk linear infinite}
.ticker:hover .tk-run.go,.ticker:focus-within .tk-run.go,.ticker.held .tk-run.go{animation-play-state:paused}
@keyframes tk{to{transform:translateX(-50%)}}
.ticker.still .tk-view{overflow-x:auto;-webkit-mask-image:none;mask-image:none}
.tk-pause{flex:none;font:inherit;font-size:.7rem;padding:0 12px;border:0;border-left:1px solid var(--rule);background:var(--sheet);color:var(--muted);cursor:pointer}
.tk-pause:hover{color:var(--accent)}
@media print{details.more>summary,details.deep>summary,.acctools,.feedpick,.ticker{display:none}}
'''
# ---------- site.js ----------
js = r'''// cypherpunk.pythai.net: one script for every page. Nothing is loaded from another host.
(function(){
  var root=document.documentElement,b=document.querySelectorAll('.styles button');
  function set(t,save){root.setAttribute('data-theme',t);
    for(var i=0;i<b.length;i++){var on=b[i].getAttribute('data-style')===t;b[i].setAttribute('aria-checked',String(on));b[i].tabIndex=on?0:-1}
    var m=document.querySelector('meta[name="theme-color"]');if(m)m.setAttribute('content',getComputedStyle(root).getPropertyValue('--paper').trim());
    var nm=document.querySelectorAll('[data-style-name]');for(var j=0;j<nm.length;j++)nm[j].textContent=t;
    if(save){try{localStorage.setItem('cypherpunk.style',t)}catch(e){}shut()}}
  var pick=document.querySelector('.stylepick');
  function shut(){if(pick&&pick.open){pick.open=false}}
  document.addEventListener('click',function(e){if(pick&&pick.open&&!pick.contains(e.target))pick.open=false});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&pick&&pick.open){pick.open=false;pick.querySelector('summary').focus()}});
  for(var i=0;i<b.length;i++)(function(x,i){x.addEventListener('click',function(){set(x.getAttribute('data-style'),true)});
    x.addEventListener('keydown',function(e){var d=e.key==='ArrowRight'?1:e.key==='ArrowLeft'?-1:0;if(!d)return;e.preventDefault();var n=b[(i+d+b.length)%b.length];set(n.getAttribute('data-style'),true);n.focus()})})(b[i],i);
  set(root.getAttribute('data-theme')||'cypherpunk',false);
})();

// folding sections: a link to anything inside a closed part opens it first
(function(){
  var all=document.querySelectorAll('main details');
  function reveal(el){
    for(var p=el;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true;
    if(el.tagName==='SECTION'){var d=el.querySelector('details.more');if(d&&d.parentElement===el)d.open=true}
  }
  function target(hash){if(!hash||hash.length<2)return null;try{return document.getElementById(decodeURIComponent(hash.slice(1)))}catch(e){return null}}
  function fromHash(){var t=target(location.hash);if(t){reveal(t);t.scrollIntoView()}}
  addEventListener('hashchange',fromHash);fromHash();
  document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="#"]');if(!a)return;var t=target(a.getAttribute('href'));if(t)reveal(t)});
  function each(open){for(var i=0;i<all.length;i++)all[i].open=open}
  var o=document.querySelectorAll('[data-acc]');
  for(var i=0;i<o.length;i++)o[i].addEventListener('click',function(){each(this.getAttribute('data-acc')==='open')});
  addEventListener('beforeprint',function(){each(true)});                  // paper shows everything
})();

// the contents list marks the section being read
(function(){var L={};document.querySelectorAll('nav.toc ol a').forEach(function(a){var h=a.getAttribute('href');if(h.charAt(0)==='#')L[h.slice(1)]=a});
  if(!('IntersectionObserver' in window))return;
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){for(var k in L)L[k].classList.remove('on');if(L[e.target.id])L[e.target.id].classList.add('on')}})},{rootMargin:'-20% 0px -70% 0px'});
  document.querySelectorAll('main section[id]').forEach(function(x){io.observe(x)})})();

// updates: read from updates.xml on this site (an Atom file built by tools/updates.py from each source's own feed).
// Every title is written as text, never as markup, and only https links are kept.
(function(){
  var lists=document.querySelectorAll('[data-feed]');if(!lists.length||!window.fetch||!window.DOMParser)return;
  var NS='http://www.w3.org/2005/Atom',MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  function txt(n,name){var c=n.getElementsByTagNameNS(NS,name)[0];return c?c.textContent.trim():''}
  fetch('updates.xml',{cache:'no-cache'}).then(function(r){if(!r.ok)throw 0;return r.text()}).then(function(t){
    var doc=new DOMParser().parseFromString(t,'application/xml');if(doc.getElementsByTagName('parsererror').length)throw 0;
    var es=[].slice.call(doc.getElementsByTagNameNS(NS,'entry')),built=txt(doc.documentElement,'updated');
    var items=es.map(function(e){var l=e.getElementsByTagNameNS(NS,'link')[0],s=e.getElementsByTagNameNS(NS,'source')[0],c=e.getElementsByTagNameNS(NS,'category')[0];
      var cs=e.getElementsByTagNameNS(NS,'category'),tone='';for(var q=0;q<cs.length;q++)if(cs[q].getAttribute('scheme')==='tone')tone=cs[q].getAttribute('term');
      return {title:txt(e,'title'),href:l?l.getAttribute('href'):'',when:txt(e,'updated'),from:s?txt(s,'title'):'',group:c?c.getAttribute('term'):'',tone:/^(event|warning|release|note)$/.test(tone)?tone:'note'}})
      .filter(function(x){return x.title&&/^https:\/\/[^\s"<>]+$/.test(x.href)});
    function draw(ul,group){var n=parseInt(ul.getAttribute('data-feed'),10)||items.length,shown=0,one=ul.hasAttribute('data-feed-mix'),seen={};ul.textContent='';
      items.forEach(function(x){if(shown>=n||(group&&x.group!==group))return;if(one){if(seen[x.from])return;seen[x.from]=1}shown++;
        var li=document.createElement('li'),tm=document.createElement('time'),d=new Date(x.when),a=document.createElement('a'),f=document.createElement('span'),w=document.createElement('div');
        tm.dateTime=x.when;tm.textContent=isNaN(d)?'':d.getUTCDate()+' '+MON[d.getUTCMonth()]+' '+d.getUTCFullYear();
        a.href=x.href;a.rel='noopener noreferrer';a.textContent=x.title;f.className='from';var ch=document.createElement('i');ch.className='tone t-'+x.tone;ch.textContent=x.tone;f.appendChild(ch);f.appendChild(document.createTextNode(x.from+(x.group?' · '+x.group:'')));
        w.appendChild(a);w.appendChild(f);li.appendChild(tm);li.appendChild(w);ul.appendChild(li)});
      if(!shown){var li=document.createElement('li');li.textContent='Nothing in this group.';ul.appendChild(li)}}
    for(var i=0;i<lists.length;i++)draw(lists[i],'');
    var st=document.querySelectorAll('[data-feed-built]'),bd=new Date(built);
    for(var k=0;k<st.length;k++)st[k].textContent=isNaN(bd)?'':'Read from the sources on '+bd.getUTCDate()+' '+MON[bd.getUTCMonth()]+' '+bd.getUTCFullYear()+' at '+('0'+bd.getUTCHours()).slice(-2)+':'+('0'+bd.getUTCMinutes()).slice(-2)+' UTC. ';
    // the ticker: what happened and what to watch for, newest first; it stops on hover, on focus, on the button, and for anyone who asks for less motion
    var run=document.querySelector('[data-ticker]'),tk=run&&run.closest('.ticker');
    if(tk){var hot=items.filter(function(x){return x.tone==='event'||x.tone==='warning'}).slice(0,26);
      if(hot.length){
        var fill=function(hidden){hot.forEach(function(x){var li=document.createElement('li'),a=document.createElement('a'),ch=document.createElement('i'),sp=document.createElement('span'),d=new Date(x.when);
          a.href=x.href;a.rel='noopener noreferrer';ch.className='tone t-'+x.tone;ch.textContent=x.tone;a.appendChild(ch);a.appendChild(document.createTextNode(x.title));
          sp.textContent=x.from+(isNaN(d)?'':' · '+d.getUTCDate()+' '+MON[d.getUTCMonth()]);a.appendChild(sp);if(hidden){li.setAttribute('aria-hidden','true');a.tabIndex=-1}li.appendChild(a);run.appendChild(li)})};
        fill(false);tk.hidden=false;
        var still=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches,btn=tk.querySelector('.tk-pause');
        if(still){tk.classList.add('still');btn.hidden=true}
        else{var w=run.scrollWidth;fill(true);run.style.animationDuration=Math.max(40,Math.round(w/55))+'s';run.classList.add('go');
          btn.addEventListener('click',function(){var on=tk.classList.toggle('held');btn.setAttribute('aria-pressed',String(on));btn.textContent=on?'play':'pause'})}
      }}
    var pick=document.querySelector('.feedpick');
    if(pick){var groups=[''];items.forEach(function(x){if(x.group&&groups.indexOf(x.group)<0)groups.push(x.group)});
      groups.forEach(function(g){var bt=document.createElement('button');bt.type='button';bt.textContent=g||'all';bt.setAttribute('aria-pressed',String(g===''));
        bt.addEventListener('click',function(){[].forEach.call(pick.children,function(c){c.setAttribute('aria-pressed',String(c===bt))});for(var i=0;i<lists.length;i++)draw(lists[i],g)});pick.appendChild(bt)})}
  }).catch(function(){for(var i=0;i<lists.length;i++){lists[i].textContent='';var li=document.createElement('li');li.textContent='The update file could not be read just now. The sources are listed on the watch page.';lists[i].appendChild(li)}});
})();
'''
(ROOT / 'site.css').write_text(css + '\n', encoding='utf-8')
js += '''
// the timestamp in the footer: read from qsig.json on this site and shown as text. The page shows what the file says; checking the signature is tools/stamp.mjs --check.
(function(){var el=document.querySelector('[data-stamp]');if(!el||!window.fetch)return;
  fetch('qsig.json',{credentials:'omit'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){var st=JSON.parse(j.statement),d=new Date(st.at);
    if(isNaN(d)||!/^[0-9a-f]{32}$/.test(j.fingerprint))return;var a=document.createElement('a');a.href='qsig.json';a.textContent='qsig.json';
    el.textContent=d.toISOString().slice(0,16).replace('T',' ')+' UTC, '+st.files.length+' files, key '+j.fingerprint.slice(0,16)+', in ';el.appendChild(a)}).catch(function(){});
})();
'''
(ROOT / 'site.js').write_text(js, encoding='utf-8')
v = lambda f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest()[:8]
CSSV, JSV = v('site.css'), v('site.js')

# ---------- shared parts ----------
PAGES = [('index.html', 'the report'), ('answers.html', 'answers in depth'), ('waas.html', 'BANKON BTC WaaS'), ('watch.html', 'watch'), ('references.html', 'references'), ('icebreaker/index.html', 'icebreaker')]
def bar(cur):
    links = ''.join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if h == cur else '', t) for h, t in PAGES) + '<a href="llms.txt">llms.txt</a>'
    return '''<div class="bar">
  <div class="wrap">
    <a class="home" href="index.html">cypherpunk<b>.</b>pythai<b>.</b>net</a>
    <span class="links">%s</span>
    <details class="styles stylepick">
      <summary><span class="lab" id="styles-lab">Style</span><b data-style-name>cypherpunk</b></summary>
      <div class="tabs" role="radiogroup" aria-labelledby="styles-lab">
        <button type="button" role="radio" aria-checked="true" data-style="cypherpunk">cypherpunk</button><button type="button" role="radio" aria-checked="false" data-style="algofi">algofi</button><button type="button" role="radio" aria-checked="false" data-style="terminal">terminal</button><button type="button" role="radio" aria-checked="false" data-style="paper">paper</button>
      </div>
    </details>
  </div>
</div>
<div class="ticker" role="region" aria-label="Warnings and events from the sources we watch" hidden>
  <a class="tk-lab" href="watch.html#latest">Watch</a>
  <div class="tk-view"><ul class="tk-run" data-ticker></ul></div>
  <button type="button" class="tk-pause" aria-pressed="false">pause</button>
</div>''' % links
def pagelist(cur):
    return '<p class="tocp">Pages</p>\n  <ul>\n' + ''.join('    <li><a href="%s"%s>%s</a></li>\n' % (h, ' aria-current="page"' if h == cur else '', t[0].upper() + t[1:]) for h, t in PAGES) + '  </ul>'
FOOT_PAGES = '<p>Pages: ' + ' · '.join('<a href="%s">%s</a>' % (h, t) for h, t in PAGES) + ' · <a href="updates.xml">updates (Atom)</a> · <a href="watch.opml">feed list (OPML)</a></p>'
STAMP = '<p class="tstamp">Timestamp: <span data-stamp>in <a href="qsig.json">qsig.json</a></span>. A signed list of every file of this site by SHA-256, with the date and time. The signature is a qsig: Ed25519 and a hash-based signature together, both required. The hash-based part is our own encoding, not FIPS 205, and has not been audited. The date is the signer\'s own word. To check it yourself: clone <a href="https://github.com/cypherpunk4096/quantum-report">quantum-report</a> and <a href="https://github.com/cypherpunk4096/quantumsig">quantumsig</a> side by side and run <code>node tools/stamp.mjs --check</code>.</p>'
i, j = cut(src, '<footer>', '</footer>')
foot_src = src[i:j + 9]
def footer(top):
    f = foot_src.replace('<a href="#summary">Back to top</a>', '<a href="%s">Back to top</a>' % top)
    k = f.index('<p>CC0.'); return f[:k] + FOOT_PAGES + '\n    ' + STAMP + '\n    ' + f[k:]
HEADSCRIPT = src[src.index('<script>\n// the chosen style is set before the page paints'):src.index('</head>')]
SCRIPT = '<script src="site.js?v=%s"></script>' % JSV

def page(fn, title, desc, h1, lede, toc, body, kicker):
    url = SITE + fn
    ld = '{"@context":"https://schema.org","@type":"WebPage","name":%s,"description":%s,"url":"%s","isPartOf":{"@type":"WebSite","name":"cypherpunk.pythai.net","url":"%s"},"dateModified":"2026-12-31","inLanguage":"en","license":"https://creativecommons.org/publicdomain/zero/1.0/","author":{"@type":"Person","name":"Professor Codephreak","url":"https://github.com/Professor-Codephreak"}}' % (
        __import__('json').dumps(title), __import__('json').dumps(desc), url, SITE)
    tocl = ''.join('    <li><a href="#%s">%s</a></li>\n' % (a, E(t)) for a, t in toc)
    return f'''<!doctype html>
<html lang="en" data-theme="cypherpunk">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)} | cypherpunk4096</title>
<meta name="description" content="{E(desc)}">
<meta name="author" content="Professor Codephreak">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{url}">
<link rel="license" href="https://creativecommons.org/publicdomain/zero/1.0/">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="alternate" type="application/atom+xml" title="Security updates from major open sources" href="updates.xml">
<meta name="theme-color" content="#08070d">
<meta property="og:type" content="article">
<meta property="og:site_name" content="cypherpunk.pythai.net">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}og.png">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Quantum compliance architecture: label it by what it runs. cypherpunk2048 and cypherpunk4096.">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(title)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{SITE}og.png">
<script type="application/ld+json">{ld}</script>
<link rel="stylesheet" href="site.css?v={CSSV}">
{HEADSCRIPT}</head>
<body>
<a class="skip" href="#{toc[0][0]}">Skip to the page</a>

{bar(fn)}

<header class="top sub">
  <div class="wrap">
    <p class="docline"><span>{kicker}</span><span>31 December 2026</span><span>cypherpunk2048 · cypherpunk4096</span></p>
    <h1>{h1}</h1>
    <p class="lede">{lede}</p>
    <p class="by"><a href="index.html">Back to the report</a> · By Professor Codephreak</p>
  </div>
</header>

<div class="wrap shell">
<nav class="toc" aria-label="Contents">
  <p class="toch">On this page</p>
  <ol>
{tocl}  </ol>
  {pagelist(fn)}
</nav>

<main>
{body}
</main>
</div>

{footer('#' + toc[0][0])}

{SCRIPT}
</body>
</html>
'''

# ---------- index.html ----------
s = src
i, j = cut(s, '<style>', '</style>'); s = s[:i] + '<link rel="stylesheet" href="site.css?v=%s">' % CSSV + s[j + 8:]
s = s.replace('<link rel="license"', '<link rel="alternate" type="application/atom+xml" title="Security updates from major open sources" href="updates.xml">\n<link rel="license"', 1)
i = s.index('<div class="bar">'); j = s.index('</script>', i) + 9; s = s[:i] + bar('index.html') + s[j:]
# the last inline script (contents highlight) now lives in site.js
i = s.rindex('<script>\n// highlight the section being read'); j = s.index('</script>', i) + 9; s = s[:i] + SCRIPT + s[j:]
i, j = cut(s, '<footer>', '</footer>'); s = s[:i] + footer('#summary') + s[j + 9:]

sec_re = re.compile(r'<section id="([\w-]+)"( class="[^"]*")?>\n(  <p class="sec">.*?</p>\n  <h2>.*?</h2>\n  <p class="key">.*?</p>\n)(.*?)</section>', re.S)
moved = {}
def words(h): return len(re.sub(r'<[^>]+>', ' ', h).split())
def fold(m):
    sid, cls, head, rest = m.group(1), m.group(2) or '', m.group(3), m.group(4)
    if sid == 'faq': return m.group(0)
    if sid in ('btc-waas', 'sources'):
        moved[sid] = (head, rest)
        if sid == 'btc-waas':
            a = rest.index('<h3>')
            stub = rest[:a].rstrip() + '\n    <p>The diagnostic surfaces, the vault\'s declared quantum posture and the work on public branches now have their own page.</p>\n    <p><a class="go fill" href="waas.html">Read the BANKON BTC WaaS page</a><a class="go" href="https://github.com/cypherpunk4096/BANKONBTCWaaS">The repository</a></p>\n  </div>\n'
        else:
            stub = '  <div class="col">\n    <p>The source list moved to its own page and grew: the repositories reviewed, where each part of the report was read from, and a longer reading list of standards, papers and primary chain pages. The two statements that were not settled from a primary page are named there.</p>\n    <p><a class="go fill" href="references.html">Open the references</a><a class="go" href="answers.html">Answers in depth</a><a class="go" href="watch.html">Who watches</a></p>\n  </div>\n'
        return '<section id="%s"%s>\n%s%s</section>' % (sid, cls, head, stub)
    h3 = [re.sub(r'<[^>]+>', '', x).strip() for x in re.findall(r'<h3[^>]*>(.*?)</h3>', rest, re.S)]
    inside = ' · '.join(h3[:5]) + (' · and more' if len(h3) > 5 else '')
    if not inside:
        inside = 'the table' if '<table' in rest else 'the full text'
    mins = max(1, round(words(rest) / 220))
    op = ' open' if sid == 'summary' else ''
    return ('<section id="%s"%s>\n%s  <details class="more"%s>\n    <summary><b><span class="w-open">Open this section</span><span class="w-close">Close this section</span></b><span class="inside">%s</span><span class="len">about %d min</span></summary>\n%s  </details>\n</section>'
            % (sid, cls, head, op, E(inside), mins, rest))
i = s.index('<main>'); j = s.index('</main>')
mainh, n = sec_re.subn(fold, s[i:j])
assert n == 15, n
assert set(moved) == {'btc-waas', 'sources'}
# the feed, first on the front page
UPD = '''
<section id="updates">
  <p class="sec">Watch · updates</p>
  <h2>New from the sources we watch</h2>
  <p class="key">Headlines from the Linux kernel, the distributions, the open-source security projects, the cryptography archive and the chains this report labels.</p>
  <ul class="feed" data-feed="8" data-feed-mix aria-live="polite"><li>Loading the update file…</li></ul>
  <p class="feednote"><span data-feed-built></span>The newest line from each of eight sources. Each belongs to its source and opens there. <a href="watch.html#latest">All updates</a> · <a href="watch.html">who watches, with links</a> · <a href="updates.xml">the same list as an Atom file</a></p>
  <noscript><p class="feednote">Without scripts the list is at <a href="updates.xml">updates.xml</a>, and the sources are on the <a href="watch.html">watch page</a>.</p></noscript>
  <p class="acctools"><span>Sections below are folded.</span><button type="button" data-acc="open">Open all</button><button type="button" data-acc="close">Close all</button></p>
</section>
'''
mainh = mainh.replace('<main>\n', '<main>\n' + UPD, 1)
# each answer ends with the way to the longer account
def more(m): return m.group(1) + '        <p class="qa-more"><a href="answers.html#%s">Explained in more detail, and then in full &rarr;</a></p>\n' % m.group(2) + m.group(3)
qa_re = re.compile(r'(<details class="qa" id="([\w-]+)">.*?</ul>\n)(      </div>\n    </details>)', re.S)
mainh, n = qa_re.subn(lambda m: m.group(1) + '        <p class="qa-more"><a href="answers.html#%s">Explained in more detail, and then in full &rarr;</a></p>\n' % m.group(2) + m.group(3), mainh)
assert n == 10, n
o = 'Press a question to open it. Each answer starts short, then goes deeper, and ends with where to read it in our work.'
assert o in mainh; mainh = mainh.replace(o, 'Press a question to open it. Each answer starts short, then goes deeper, and ends with a link to a longer account that finishes at research level.')
# the old FAQ script: the shared script now opens from a link and for print
i2 = mainh.index("    function fromHash() { var t = location.hash"); j2 = mainh.index('\n', mainh.index("window.addEventListener('beforeprint'", i2)) + 1
mainh = mainh[:i2] + mainh[j2:]
s = s[:i] + mainh + s[j:]
# contents
i, j = cut(s, '<nav class="toc"', '</nav>')
toc = s[i:j]
toc = toc.replace('    <li><a href="#summary">Summary</a></li>', '    <li><a href="#updates">Updates</a></li>\n    <li><a href="#summary">Summary</a></li>')
toc = toc.replace('  </ol>\n', '  </ol>\n  ' + pagelist('index.html') + '\n')
s = s[:i] + toc + s[j:]
s = s.replace('<a class="cta" href="#guide">Guide to the codebases</a>', '<a class="cta" href="#guide">Guide to the codebases</a><a class="cta" href="answers.html">Answers in depth</a>')
s = s.replace('about 12 minutes to read', 'folded: open what you need')
(ROOT / 'index.html').write_text(s, encoding='utf-8')

# ---------- waas.html ----------
head, rest = moved['btc-waas']
key = re.search(r'<p class="key">(.*?)</p>', head, re.S).group(1)
parts = re.split(r'\s*<h3>(.*?)</h3>\n', rest)
assert len(parts) == 7, len(parts)
A, t1, Bp, t2, C, t3, D = parts
def sec(sid, label, h2, inner): return '\n<section id="%s">\n  <p class="sec">%s</p>\n  <h2>%s</h2>\n%s\n</section>\n' % (sid, label, h2, inner)
wbody = sec('what', '01 · What it is', 'An extension for your own node', A.rstrip() + '\n  </div>')
wbody += sec('diagnostics', '02 · The diagnostic tool', t1, '  <div class="col">\n' + Bp.rstrip() + '\n  </div>')
wbody += sec('posture', '03 · Quantum posture', t2, '  <div class="col">\n' + C.rstrip() + '\n  </div>')
wbody += sec('branches', '04 · In progress', t3, '  <div class="col">\n' + D.rstrip())
wbody += sec('next', '05 · From here', 'Where this sits in the report', '''  <div class="col">
    <p>The report gives this work one row in its status table, under the label the repository gives itself. The questions people ask about Bitcoin and quantum computers are answered in the report and at length on the answers page.</p>
    <p><a class="go fill" href="index.html#status">The status table</a><a class="go" href="index.html#guide">Guide to the codebases</a><a class="go" href="answers.html#q-is-bitcoin-quantum-resistant">Is Bitcoin quantum-resistant?</a><a class="go" href="references.html">References</a></p>
    <p class="back"><a href="index.html#btc-waas">Back to this section in the report</a></p>
  </div>''')
(ROOT / 'waas.html').write_text(page('waas.html', 'BANKON BTC WaaS: a diagnostic extension and interface for Bitcoin Core',
    'BANKON BTC WaaS by cypherpunk4096: a web console, a Qt desktop interface and I.C.E. for your own Bitcoin Core node. A diagnostics build, pending audit, with its quantum posture declared layer by layer.',
    'BANKON BTC WaaS: <span>see what your own Bitcoin Core node is doing.</span>', key,
    [('what', 'What it is'), ('diagnostics', 'The diagnostic tool'), ('posture', 'Quantum posture'), ('branches', 'In progress'), ('next', 'From here')], wbody, 'Ongoing work'), encoding='utf-8')

# ---------- references.html ----------
head, rest = moved['sources']
rbody = sec('sources', '01 · Sources of the report', 'What the report was read from', '  <p class="key">Everything in the report traces to a public repository or a primary source.</p>\n' + rest.rstrip())
n0 = 2
toc = [('sources', 'Sources of the report')]
for gid, title, line, items in REFS:
    lis = ''.join('      <li><a href="%s">%s</a></li>\n' % (E(u), E(c)) for c, u in items)
    rbody += sec('ref-' + gid, '%02d · %d references' % (n0, len(items)), title, '  <p class="key">%s</p>\n  <details class="more" open>\n    <summary><b><span class="w-open">Open the list</span><span class="w-close">Close the list</span></b><span class="inside">%d entries, each a link to the primary page</span></summary>\n    <ol class="reflist">\n%s    </ol>\n  </details>' % (E(line), len(items), lis))
    toc.append(('ref-' + gid, title)); n0 += 1
rbody += sec('more', '%02d · Further' % n0, 'Who keeps watch, and the standard\'s own list', '''  <div class="col">
    <p>The standard keeps its own list of outside references in <a href="https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/REFERENCES.md">quantum-standard/REFERENCES.md</a>. The sites that track flaws, releases and exploits day by day are on the watch page, with their feeds.</p>
    <p>How these were checked: every link on this page answered on 31 December 2026, and the title of each paper was read from its own page. The OpenSSH release notes are cited from knowledge of their text and were not read again on that day.</p>
    <p><a class="go fill" href="watch.html">Who watches</a><a class="go" href="answers.html">Answers in depth</a><a class="go" href="index.html">The report</a></p>
  </div>''')
toc.append(('more', 'Further'))
nref = sum(len(g[3]) for g in REFS)
(ROOT / 'references.html').write_text(page('references.html', 'References: standards, papers and primary sources for the quantum transition',
    'The reading list behind the quantum compliance report: %d references to NIST standards, IETF documents, the quantum algorithms, resource estimates, post-quantum schemes and the primary pages of Bitcoin, Ethereum and Algorand.' % nref,
    'References: <span>where every statement can be read.</span>',
    'The repositories the report reviewed, where each part was read from, and %d further references grouped by subject. Each entry links to the primary page.' % nref,
    toc, rbody, 'Reading list'), encoding='utf-8')

# ---------- watch.html ----------
total = sum(len(g[3]) for g in WATCH)
wb = '''
<section id="latest">
  <p class="sec">01 · Latest</p>
  <h2>New from the sources</h2>
  <p class="key">The newest entries from our own watcher and thirty public feeds, kept as headlines and links only. Each carries one word: event, warning, release or note.</p>
  <p class="feedpick" aria-label="Show one group"></p>
  <ul class="feed tall" data-feed="200" aria-live="polite"><li>Loading the update file…</li></ul>
  <p class="feednote"><span data-feed-built></span>This page loads nothing from another site. The list is one file on this site, <a href="updates.xml">updates.xml</a>, built once a day on this site by tools/updates.php (its twin, <a href="tools/updates.py">tools/updates.py</a>, can be read here) from the sources in <a href="tools/feeds.json">tools/feeds.json</a>, at a pace set in <a href="tools/updates.conf">tools/updates.conf</a>. The feeds are also in <a href="watch.opml">watch.opml</a>, which any feed reader can import. A headline is its source's words and is not a statement of this report.</p>
  <p class="acctools"><span>The groups below are folded.</span><button type="button" data-acc="open">Open all</button><button type="button" data-acc="close">Close all</button></p>
</section>
'''
wtoc = [('latest', 'Latest')]
for k, (gid, title, line, items) in enumerate(WATCH):
    lis = ''.join('      <li><a href="%s"%s>%s</a><span>%s</span></li>\n' % (E(u), ' rel="noopener noreferrer"' if u.startswith('http') else '', E(nm), E(d)) for nm, u, d in items)
    names = ' · '.join(nm for nm, u, d in items[:6]) + (' · and %d more' % (len(items) - 6) if len(items) > 6 else '')
    wb += sec('w-' + gid, '%02d · %d links' % (k + 2, len(items)), title, '  <p class="key">%s</p>\n  <details class="more"%s>\n    <summary><b><span class="w-open">Open the list</span><span class="w-close">Close the list</span></b><span class="inside">%s</span></summary>\n    <ul class="linklist">\n%s    </ul>\n  </details>' % (E(line), ' open' if k == 0 else '', E(names), lis))
    wtoc.append(('w-' + gid, title))
wb += sec('rule', '%02d · The rule' % (len(WATCH) + 2), 'How this list is kept', '''  <div class="col">
    <p>The list favours open-source projects, public bodies and community records, because their evidence can be read again by anyone. A link is a pointer, and it is no endorsement of everything a site says. Every link answered when this page was made on 31 December 2026, except three that refuse automated checks and were left in because they are primary: the CISA catalogue, DefiLlama and OONI Explorer.</p>
    <p>Words matter here. A person who breaks into a system without permission is a cracker or an attacker. A hacker is a builder. Most of the people behind these projects are hackers in that sense.</p>
    <p><a class="go fill" href="index.html">The report</a><a class="go" href="references.html">References</a><a class="go" href="answers.html">Answers in depth</a><a class="go" href="icebreaker/index.html">icebreaker</a></p>
  </div>''')
wtoc.append(('rule', 'How this list is kept'))
(ROOT / 'watch.html').write_text(page('watch.html', 'Watch: Linux and open-source security watchdogs, forensic monitors and feeds',
    'Who keeps watch: %d links to Linux and open-source security trackers, forensic monitors for chains and the internet, vulnerability records and cryptography sources, with the newest headlines from thirty public feeds.' % total,
    'Watch: <span>who keeps the record, and what is new.</span>',
    '%d links to the people and projects that track flaws, releases and exploits in the open: the Linux kernel and the distributions, open-source supply-chain watchdogs, forensic monitors for chains and for the internet, and the cryptography sources this report leans on. It starts with our own, <a href="https://watcher.pythai.net/">watcher.pythai.net</a>.' % total,
    wtoc, wb, 'Watchdogs and feeds'), encoding='utf-8')

# ---------- answers.html ----------
raw = (B / 'answers1.html').read_text(encoding='utf-8') + (B / 'answers2.html').read_text(encoding='utf-8')
chunks = re.split(r'<!--Q ([\w-]+) \| (.*?)-->\n', raw)[1:]
ab = '''
<section id="how">
  <p class="sec">00 · How to read this page</p>
  <h2>Three depths for each question</h2>
  <p class="key">The report gives the short answer. This page gives the longer one, and under it a full account written for a reader who wants the mathematics and the sources.</p>
  <div class="col">
    <p>Every question here is one of the ten in the report. The full accounts are folded. Open one, or all of them.</p>
    <p class="acctools"><button type="button" data-acc="open">Open all</button><button type="button" data-acc="close">Close all</button></p>
  </div>
</section>
'''
atoc = [('how', 'How to read this page')]
for k in range(0, len(chunks), 3):
    qid, q, body = chunks[k], chunks[k + 1], chunks[k + 2].rstrip()
    assert ('id="%s"' % qid) in s, qid
    body = body[:body.rindex('</div>')] + '<p class="back"><a href="index.html#%s">Back to the short answer in the report</a></p>\n</div>' % qid
    ab += sec(qid, '%02d · Question' % (k // 3 + 1), q, body)
    atoc.append((qid, q))
assert len(atoc) == 11
(ROOT / 'answers.html').write_text(page('answers.html', 'Answers in depth: ten questions on quantum computers, Bitcoin, Ethereum and post-quantum signatures',
    'Ten questions about the quantum transition answered at three depths: short, detailed, and a full account at research level with the mathematics, the resource estimates and links to the primary papers and standards.',
    'Answers in depth: <span>short, then detailed, then in full.</span>',
    'The ten questions from the report, each taken further. First the answer in more detail, then a full account at research level: the algorithm, the numbers, what is proved and what is estimated, and where to read on.',
    atoc, ab, 'Questions and answers'), encoding='utf-8')
for f in ['index.html', 'waas.html', 'references.html', 'watch.html', 'answers.html', 'site.css', 'site.js']:
    print(f, (ROOT / f).stat().st_size)
