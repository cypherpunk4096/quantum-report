// Shor's algorithm at toy size. A port of break_demo.py: the quantum step is simulated, the rest is the real arithmetic.
(function(){
  var out=document.getElementById('demo-out'); if(!out) return;
  function gcd(a,b){while(b){var t=a%b;a=b;b=t}return a}
  function mul(a,b,m){return (a*b)%m}                       // operands stay below 2^12, products below 2^53
  function pow(b,e,m){var r=1;b%=m;while(e>0){if(e&1)r=mul(r,b,m);b=mul(b,b,m);e=Math.floor(e/2)}return r}
  function inv(a,m){a=((a%m)+m)%m;var r0=m,r1=a,t0=0,t1=1;while(r1){var q=Math.floor(r0/r1),x=r0-q*r1;r0=r1;r1=x;x=t0-q*t1;t0=t1;t1=x}return ((t0%m)+m)%m}
  function rnd(n){return Math.floor(Math.random()*n)}
  function pick(items,weights){var sum=0,i;for(i=0;i<weights.length;i++)sum+=weights[i];var u=Math.random()*sum;for(i=0;i<weights.length;i++){u-=weights[i];if(u<=0)return items[i]}return items[items.length-1]}
  function digest(text,m){                                 // SHA-256 of the message, reduced mod m
    var bytes=new TextEncoder().encode(text);
    if(!(window.crypto&&crypto.subtle))return Promise.resolve(bytes.reduce(function(h,b){return (h*31+b)%m},7));
    return crypto.subtle.digest('SHA-256',bytes).then(function(buf){var h=0;new Uint8Array(buf).forEach(function(b){h=(h*256+b)%m});return h});
  }

  // ---- RSA ----
  function measurePeriod(a,N,Q){                           // simulate one run of the circuit; returns the measured y
    var r=1,v=a%N;while(v!==1){v=mul(v,a,N);r++}           // brute force: the step a quantum computer skips
    var x0=rnd(r),M=Math.floor((Q-1-x0)/r)+1,ys=[],ps=[];
    for(var j=0;j<r;j++){var c=Math.round(j*Q/r);
      for(var y=c-64;y<=c+64;y++){var yy=((y%Q)+Q)%Q,s=Math.sin(Math.PI*r*yy/Q);
        ys.push(yy);ps.push(Math.abs(s)<1e-12?M/Q:Math.pow(Math.sin(Math.PI*M*r*yy/Q),2)/(Q*M*s*s))}}
    return pick(ys,ps);
  }
  function periodFrom(y,Q,a,N){                            // continued fraction of y/Q: try each convergent's denominator
    var n=y,d=Q,k0=1,k1=0;
    while(d){var q=Math.floor(n/d),t=n-q*d;n=d;d=t;t=q*k1+k0;k0=k1;k1=t;if(k1>=N)break;
      for(var m=1;m<9;m++)if(k1*m>1&&pow(a,k1*m,N)===1)return k1*m}
    return 0;
  }
  function runRSA(){
    var N=3233,e=17,Q=Math.pow(2,24),runs=0,a,y,r,p;
    for(;;){a=2+rnd(N-3);if(gcd(a,N)!==1)continue;runs++;y=measurePeriod(a,N,Q);r=periodFrom(y,Q,a,N);
      if(!r||r%2||pow(a,r/2,N)===N-1)continue;p=gcd(pow(a,r/2,N)-1,N);if(p>1&&p<N)break}
    var q=N/p,d=inv(e,(p-1)*(q-1)),msg='pay the attacker';
    digest(msg,N).then(function(h){var sig=pow(h,d,N);
      out.textContent='RSA public key: N = '+N+', e = '+e+'\n'
        +'  quantum runs needed     '+runs+'\n  base a                  '+a+'\n'
        +'  measured y              '+y+'   (register size Q = '+Q+')\n'
        +'  y/Q = '+(y/Q).toFixed(6)+' ≈ j/r  →  period r = '+r+'\n'
        +'  gcd(a^(r/2) ± 1, N)     N = '+p+' × '+q+'\n  private exponent d      '+d+'\n'
        +'  forged signature on "'+msg+'": '+sig+'\n  verifies with the public key: '+(pow(sig,e,N)===h)});
  }

  // ---- elliptic curve y² = x³ + 7 over F_163, prime group order 139 ----
  var F=163,n=139,G=[2,34];
  function add(A,B){if(!A)return B;if(!B)return A;if(A[0]===B[0]&&(A[1]+B[1])%F===0)return null;
    var same=A[0]===B[0]&&A[1]===B[1],m=same?mul(mul(3,mul(A[0],A[0],F),F),inv(2*A[1],F),F):mul(((B[1]-A[1])%F+F)%F,inv(B[0]-A[0],F),F);
    var x=((m*m-A[0]-B[0])%F+F)%F;return [x,((m*(A[0]-x)-A[1])%F+F)%F]}
  function smul(k,A){var R=null;while(k>0){if(k&1)R=add(R,A);A=add(A,A);k>>=1}return R}
  function eq(A,B){return (!A&&!B)||(A&&B&&A[0]===B[0]&&A[1]===B[1])}
  function measureDlog(Qp){                                // builds the table from PUBLIC points only; never reads k
    var aG=[null],bQ=[null],i,a,b,c,d;for(i=1;i<n;i++){aG.push(add(aG[i-1],G));bQ.push(add(bQ[i-1],Qp))}
    var seen=add(aG[rnd(n)],bQ[rnd(n)]),pairs=[];
    for(a=0;a<n;a++)for(b=0;b<n;b++)if(eq(add(aG[a],bQ[b]),seen))pairs.push([a,b]);
    var co=[],si=[];for(i=0;i<n;i++){co.push(Math.cos(2*Math.PI*i/n));si.push(Math.sin(2*Math.PI*i/n))}
    var cds=[],ps=[];for(c=0;c<n;c++)for(d=0;d<n;d++){var re=0,im=0;
      for(i=0;i<pairs.length;i++){var t=(pairs[i][0]*c+pairs[i][1]*d)%n;re+=co[t];im+=si[t]}
      cds.push([c,d]);ps.push(re*re+im*im)}
    return pick(cds,ps);
  }
  function runEC(){
    var secret=2+rnd(n-2),Qp=smul(secret,G),cd;do{cd=measureDlog(Qp)}while(!cd[0]);
    var k=mul(cd[1],inv(cd[0],n),n),msg='send all coins to the attacker';
    digest(msg,n).then(function(h){var j,r,s2;do{j=1+rnd(n-1);r=smul(j,G)[0]%n;s2=mul(inv(j,n),(h+r*k)%n,n)}while(!r||!s2);
      var u=inv(s2,n),Rv=add(smul(mul(h,u,n),G),smul(mul(r,u,n),Qp)),ok=!!Rv&&Rv[0]%n===r;
      out.textContent='Curve y² = x³ + 7 over F_'+F+', group order '+n+', G = ('+G+')\n'
        +'  public key Q            ('+Qp+')\n  measured (c, d)         ('+cd+')\n'
        +'  k = d · c⁻¹ mod '+n+'     '+k+'\n  check k·G = Q           '+eq(smul(k,G),Qp)+'\n'
        +'  forged ECDSA signature on "'+msg+'": ('+r+', '+s2+')\n  verifies with the public key: '+ok});
  }
  function go(f){return function(){out.textContent='Running…';setTimeout(f,30)}}
  document.getElementById('run-rsa').addEventListener('click',go(runRSA));
  document.getElementById('run-ec').addEventListener('click',go(runEC));
})();
