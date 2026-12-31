// cypherpunk.pythai.net: one script for every page. Nothing is loaded from another host.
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

// the timestamp in the footer: read from qsig.json on this site and shown as text. The page shows what the file says; checking the signature is tools/stamp.mjs --check.
(function(){var el=document.querySelector('[data-stamp]');if(!el||!window.fetch)return;
  fetch('qsig.json',{credentials:'omit'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){var st=JSON.parse(j.statement),d=new Date(st.at);
    if(isNaN(d)||!/^[0-9a-f]{32}$/.test(j.fingerprint))return;var a=document.createElement('a');a.href='qsig.json';a.textContent='qsig.json';
    el.textContent=d.toISOString().slice(0,16).replace('T',' ')+' UTC, '+st.files.length+' files, key '+j.fingerprint.slice(0,16)+', in ';el.appendChild(a)}).catch(function(){});
})();
