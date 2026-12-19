/* ---------- chord listening in monster battles: microphone on only while she taps Listen; nothing is recorded or sent ----------
   Strums: onsets from spectral flux. Chord per strum: spectral peaks (fine resolution) -> pitch classes, with her guitar's tuning
   offset allowed for -> compared ONLY against the chords in her list (Parent corner), with overtones counted. Forgiving by default. */
const LS={on:false,ctx:null,stream:null,small:null,big:null,fd:null,td:null,prev:null,flux:[],fm:0,fn:0,lastOn:-9,pend:null,timer:0,
 off:[],hist:[],key:'',msg:''};
const NOTE_IX={C:0,D:2,E:4,F:5,G:7,A:9,B:11};
function chordParse(name){const m=/^\s*([A-Ga-g])([#♯b♭]?)\s*(.*)$/.exec(name||'');if(!m)return null;
 let r=NOTE_IX[m[1].toUpperCase()];if(m[2]==='#'||m[2]==='♯')r++;if(m[2]==='b'||m[2]==='♭')r--;r=(r+12)%12;
 const q=m[3].toLowerCase().replace(/\s+/g,'');let iv=[0,4,7];
 if(/^(m|min|minor)(?!aj)/.test(q))iv=[0,3,7];if(/sus2/.test(q))iv=[0,2,7];if(/sus4|^sus/.test(q))iv=[0,5,7];
 if(/maj7/.test(q))iv=iv.concat(11);else if(/7/.test(q))iv=iv.concat(10);return {r,iv}}
function chordTpl(p){const v=new Float64Array(12);for(const i of p.iv)[[1,1],[2,.6],[3,.45],[4,.3],[5,.2]].forEach(([h,w])=>{v[(p.r+i+Math.round(12*Math.log2(h)))%12]+=w});v[p.r]+=.4;
 const n=Math.hypot(...v);return v.map(x=>x/n)}
function fftMag(x,n){const re=new Float64Array(n),im=new Float64Array(n),L=x.length;for(let i=0;i<L;i++)re[i]=x[i]*(0.5-0.5*Math.cos(2*Math.PI*i/(L-1)));
 for(let i=1,j=0;i<n;i++){let b=n>>1;for(;j&b;b>>=1)j^=b;j^=b;if(i<j){let t=re[i];re[i]=re[j];re[j]=t}}
 for(let len=2;len<=n;len<<=1){const a=-2*Math.PI/len,wr=Math.cos(a),wi=Math.sin(a);for(let i=0;i<n;i+=len){let cr=1,ci=0;for(let k=0;k<len/2;k++){const u=i+k,v=u+len/2,tr=re[v]*cr-im[v]*ci,ti=re[v]*ci+im[v]*cr;re[v]=re[u]-tr;im[v]=im[u]-ti;re[u]+=tr;im[u]+=ti;const t=cr*wr-ci*wi;ci=cr*wi+ci*wr;cr=t}}}
 const m=new Float64Array(n/2);for(let i=0;i<n/2;i++)m[i]=Math.hypot(re[i],im[i]);return m}
function strumPeaks(x,sr){const n=65536,X=fftMag(x,n),lo=Math.floor(70*n/sr),hi=Math.ceil(1400*n/sr),sl=Array.from(X.slice(lo,hi)).sort((a,b)=>a-b),floor=sl[sl.length>>1]*4,out=[];
 for(let k=lo+1;k<hi-1;k++)if(X[k]>X[k-1]&&X[k]>=X[k+1]&&X[k]>floor){const a=Math.log(X[k-1]),b=Math.log(X[k]),c=Math.log(X[k+1]),p=.5*(a-c)/(a-2*b+c);out.push([(k+p)*sr/n,X[k]])}
 return out}
function strumOffset(pk){let s=0,w=0;for(const[f,m]of pk){const c=1200*Math.log2(f/440),d=c-100*Math.round(c/100);s+=d*m;w+=m}return w?s/w:0}
function strumChroma(pk,off){const c=new Float64Array(12);for(const[f,m]of pk){const semi=12*Math.log2(f/261.6256)-off/100,r=Math.round(semi);if(Math.abs(semi-r)>.35)continue;c[((r%12)+12)%12]+=Math.sqrt(m)/Math.sqrt(f/100)}
 const n=Math.hypot(...c)||1;return c.map(x=>x/n)}
/* what one strum sounds like, among her chords: [best name, best score, score of each of her chords] */
function judgeStrum(x,sr){const pk=strumPeaks(x,sr);if(pk.length<2)return null;
 LS.off.push(strumOffset(pk));if(LS.off.length>15)LS.off.shift();const off=[...LS.off].sort((a,b)=>a-b)[LS.off.length>>1];
 const ch=strumChroma(pk,off),sc={};let best=null,bs=-1;
 for(const nm of herChords()){const p=chordParse(nm);if(!p)continue;const t=chordTpl(p);let s=0;for(let i=0;i<12;i++)s+=ch[i]*t[i];sc[nm]=s;if(s>bs){bs=s;best=nm}}
 return best?{best,bs,sc}:null}
function lsMatch(j,target){if(!j||!(target in j.sc))return false;const easy=(S.listen||'easy')!=='medium',t=j.sc[target];
 return easy?(t>=.6&&t>=j.bs-.03):(t>=.7&&j.best===target)}
function lsRule(c){const r=WILD[c.m-1].ch[c.c][2];return r||''}
function lsChords(c){const L=herChords(),n=L.length,i=hash('c'+c.t0)%n,j=n>1?(i+1+hash('d'+c.t0)%(n-1))%n:i;return [L[i],L[j]]}
function lsSay(t){LS.msg=t;const e=$('#wLsTxt');if(e)e.textContent=t}
function lsHit(){const c=S.wild.cur;if(!c||c.won||!c.fight)return;if(Date.now()-c.last<WGAP)return false;const b=document.querySelector('#wAct [data-act=w-hit]');if(b){b.click();LS.hist=[];return true}return false}
function lsUpdate(j){const c=S.wild.cur;if(!c)return;const [C,D]=lsChords(c),rule=lsRule(c),need=(S.listen||'easy')==='medium'?8:6;
 const name=x=>x&&x.best?x.best:'?';LS.hist.push(j);
 const mC=LS.hist.filter(x=>lsMatch(x,C)).length;
 if(rule==='c10'){const n=LS.hist.length;
  if(n>=10){if(mC>=need){lsSay('That\'s 10 strums of '+C+'!');if(lsHit()===false){lsSay('That\'s 10! Tap Hit for this one.')}}
   else{lsSay('I heard 10 strums, but not much '+C+'. Check your fingers and go again, or tap Hit if you played it.');LS.hist=[]}return}
  lsSay('Strums: '+n+' of 10 · '+mC+' sounded like '+C+(j&&!lsMatch(j,C)?' (that one sounded like '+name(j)+')':''));return}
 if(rule==='c1'){if(lsMatch(j,C)){if(lsHit()!==false)lsSay('I heard '+C+'! Hit!');else lsSay('I heard '+C+'! Do it again in a moment.')}else{lsSay(j?'That sounded like '+name(j)+'. Try '+C+'!':'I couldn\'t hear a chord. Strum a bit louder.')}LS.hist=[];return}
 const seq=LS.hist.map(x=>lsMatch(x,C)?'c':lsMatch(x,D)?'d':'');
 if(rule==='sw5'){let sw=0,prev='';for(const s of seq){if(!s)continue;if(prev&&s!==prev)sw++;prev=s}
  if(sw>=5){if(lsHit()!==false){lsSay('5 switches between '+C+' and '+D+'!');}}else lsSay('Switches: '+sw+' of 5 ('+C+' ↔ '+D+')');return}
 if(rule==='cd'){const l=seq.filter(Boolean);if(l.length>=2&&l[l.length-2]==='c'&&l[l.length-1]==='d'){if(lsHit()!==false)lsSay('Nice change from '+C+' to '+D+'!');else lsSay('Nice change! Do it again in a moment.')}
  else lsSay(seq[seq.length-1]==='c'?'Now change to '+D+'!':'Play '+C+', then change to '+D+'.');return}
 if(rule==='c10d10'){let a=0,b=0,phase=0;for(const s of seq){if(phase===0){if(s==='c')a++;if(a>=need&&s==='d'){phase=1;b++}}else if(s==='d')b++}
  if(b>=need){if(lsHit()!==false)lsSay(C+' and '+D+', done!')}else lsSay(C+': '+Math.min(a,10)+' · then '+D+': '+b);return}}
function lsTick(){if(!LS.on)return;const c=S.wild.cur,o=$('#wild');
 if(!c||c.won||!c.fight||o.hidden||wildExpired(c)||(c.t0+'')!==LS.key){lsStop();return}
 const now=LS.ctx.currentTime,sr=LS.ctx.sampleRate;
 LS.small.getFloatFrequencyData(LS.fd);const bin=sr/LS.small.fftSize,lo=Math.ceil(60/bin),hi=Math.floor(6000/bin);
 if(!LS.prev)LS.prev=new Float32Array(LS.fd.length);let fx=0;
 for(let k=lo;k<hi;k++){const L=Math.log1p(30*Math.pow(10,LS.fd[k]/20));const d=L-LS.prev[k];if(d>0)fx+=d;LS.prev[k]=L}
 LS.small.getFloatTimeDomainData(LS.td);let rms=0;for(let i=0;i<LS.td.length;i++)rms+=LS.td[i]*LS.td[i];rms=Math.sqrt(rms/LS.td.length);
 if(!LS.heard){if(rms>1e-6)LS.heard=true;else if(performance.now()-LS.t0>3000&&!LS.warned){LS.warned=true;lsSay("I can't hear the microphone. Tap Stop listening, then Listen again, or just tap Hit when you play it.")}}
 LS.fm+=(fx-LS.fm)*0.01;LS.flux.push([fx,now,rms]);if(LS.flux.length>40)LS.flux.shift();
 const F=LS.flux,n=F.length;
 if(LS.pend&&(now-LS.pend>=.45))lsJudge(LS.pend,LS.pend+.45);
 if(n>=3){const [f1,t1,r1]=F[n-2],avg=F.reduce((s,x)=>s+x[0],0)/n,thr=avg*1.6+LS.fm*.4;
  if(f1>thr&&f1>=F[n-3][0]&&f1>=F[n-1][0]&&r1>0.008&&t1-LS.lastOn>.12){if(LS.pend!=null)lsJudge(LS.pend,t1-.02);LS.lastOn=t1;LS.pend=t1}}}
function lsJudge(t,end){LS.pend=null;const now=LS.ctx.currentTime,sr=LS.ctx.sampleRate;LS.big.getFloatTimeDomainData(LS.bd);
 const len=LS.bd.length,i0=Math.max(0,len-Math.round((now-(t+.05))*sr)),i1=Math.min(len,len-Math.round((now-Math.min(end,t+.45))*sr));
 const seg=i1-i0>=4096?LS.bd.subarray(i0,i1):LS.bd.subarray(Math.max(0,len-4096));
 lsUpdate(judgeStrum(seg,sr))}
async function lsStart(){if(LS.on||LS.starting)return;const c=S.wild.cur;if(!c||!c.fight)return;
 if(!navigator.mediaDevices||!navigator.mediaDevices.getUserMedia){lsSay('This browser can\'t use the microphone. Tap Hit when you play it.');return}
 /* iPad and iPhone only let sound start right inside the tap, so start it before asking for the microphone */
 const AC=window.AudioContext||window.webkitAudioContext;let ctx=null;try{ctx=new AC();ctx.resume().catch(()=>{})}catch(e){}
 LS.starting=true;lsSay('Asking to use the microphone…');
 try{LS.stream=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:false,noiseSuppression:false,autoGainControl:false}})}
 catch(e){LS.starting=false;if(ctx)ctx.close().catch(()=>{});lsSay('Listening needs the microphone. Tap Listen again and choose Allow, or just tap Hit when you play it.');return}
 LS.starting=false;
 LS.ctx=ctx||new AC();if(LS.ctx.state!=='running'){try{await Promise.race([LS.ctx.resume(),new Promise(r=>setTimeout(r,800))])}catch(e){}}const src=LS.ctx.createMediaStreamSource(LS.stream);
 LS.small=LS.ctx.createAnalyser();LS.small.fftSize=2048;LS.small.smoothingTimeConstant=0;LS.big=LS.ctx.createAnalyser();LS.big.fftSize=32768;src.connect(LS.small);src.connect(LS.big);
 /* Safari only runs sound parts that lead to the speaker: send it there through a volume of zero */
 const mute=LS.ctx.createGain();mute.gain.value=0;LS.small.connect(mute);LS.big.connect(mute);mute.connect(LS.ctx.destination);LS.heard=false;LS.warned=false;LS.t0=performance.now();
 LS.fd=new Float32Array(LS.small.frequencyBinCount);LS.td=new Float32Array(LS.small.fftSize);LS.bd=new Float32Array(LS.big.fftSize);
 Object.assign(LS,{on:true,prev:null,flux:[],fm:0,lastOn:-9,pend:null,hist:[],key:c.t0+''});
 const [C,D]=lsChords(c),r=lsRule(c);lsSay(r==='sw5'||r==='cd'?'Listening… play '+C+', then '+D+'!':r==='c10d10'?'Listening… strum '+C+' 10 times, then '+D+'!':'Listening… strum '+C+'!');
 const b=$('#wLsBtn');if(b){b.textContent='Stop listening';b.classList.add('on')}LS.timer=setInterval(lsTick,12)}
function lsStop(){clearInterval(LS.timer);LS.on=false;if(LS.stream)LS.stream.getTracks().forEach(t=>t.stop());LS.stream=null;if(LS.ctx){LS.ctx.close().catch(()=>{});LS.ctx=null}
 const b=$('#wLsBtn');if(b){b.textContent='Listen with the mic';b.classList.remove('on')}}
document.addEventListener('visibilitychange',()=>{if(document.hidden&&LS.on){lsStop();lsSay('Paused. Tap Listen to start again.')}});
