/* ---------- tuner: listens with the microphone only while it is open; nothing is recorded or sent ---------- */
const TSTR=[{s:6,n:'E',f:82.41,h:'thickest'},{s:5,n:'A',f:110},{s:4,n:'D',f:146.83},{s:3,n:'G',f:196},{s:2,n:'B',f:246.94},{s:1,n:'E',f:329.63,h:'thinnest'}];
const TN={ctx:null,stream:null,an:null,buf:null,raf:0,lock:-1,done:new Set(),hold:0,last:[],t:0,on:false};
/* YIN pitch detection (de Cheveigné & Kawahara), 60-1000 Hz, with parabolic interpolation */
function tnPitch(b,sr){const W=b.length>>1,lo=Math.floor(sr/1000),hi=Math.min(W-2,Math.ceil(sr/60)),d=new Float32Array(hi+2);
 let rms=0;for(let i=0;i<b.length;i++)rms+=b[i]*b[i];rms=Math.sqrt(rms/b.length);if(rms<0.01)return null;
 for(let t=1;t<=hi+1;t++){let s=0;for(let i=0;i<W;i++){const x=b[i]-b[i+t];s+=x*x}d[t]=s}
 d[0]=1;let run=0;for(let t=1;t<=hi+1;t++){run+=d[t];d[t]=run?d[t]*t/run:1}
 let tau=-1;for(let t=lo;t<=hi;t++){if(d[t]<0.12){while(t+1<=hi&&d[t+1]<d[t])t++;tau=t;break}}
 if(tau<2)return null;const a=d[tau-1],c=d[tau+1],m=d[tau],den=a-2*m+c,sh=den?(a-c)/(2*den):0;
 return sr/(tau+sh)}
function tnNearest(f){let k=0,best=1e9;TSTR.forEach((x,i)=>{const c=Math.abs(1200*Math.log2(f/x.f));if(c<best){best=c;k=i}});return k}
function tnRender(f){const el=$('#tnBody');if(!el)return;
 $$('#tnStr button').forEach((b,i)=>{b.classList.toggle('ok',TN.done.has(i));b.classList.toggle('sel',i===TN.lock);b.setAttribute('aria-pressed',String(i===TN.lock))});
 if(!TN.on){return}
 if(f==null){$('#tnNote').textContent='…';$('#tnSay').textContent=TN.lock>=0?'Pluck string '+TSTR[TN.lock].s+' and let it ring.':'Pluck one string and let it ring.';$('#tnNeedle').style.transform='translateX(-50%) rotate(0deg)';$('#tnMeter').className='tnm';return}
 const k=TN.lock>=0?TN.lock:tnNearest(f),x=TSTR[k];let cents=1200*Math.log2(f/x.f);
 $('#tnNote').textContent='String '+x.s+' · '+x.n;
 /* a chosen string: an octave up or down is the same note; anything else is another string, so never say "tighten a lot" for it */
 if(TN.lock>=0){cents-=1200*Math.round(cents/1200);if(Math.abs(cents)>300){TN.hold=0;$('#tnMeter').className='tnm';$('#tnNeedle').style.transform='translateX(-50%) rotate(0deg)';$('#tnSay').textContent='That sounds like a different string. Pluck string '+x.s+'.';return}}
 const cc=Math.max(-50,Math.min(50,cents));
 $('#tnNeedle').style.transform='translateX(-50%) rotate('+(cc*1.2)+'deg)';
 const ok=Math.abs(cents)<=7,far=Math.abs(cents)>60;
 $('#tnMeter').className='tnm'+(ok?' ok':'');
 $('#tnSay').textContent=far?(cents<0?'Way too low. Tighten slowly, a tiny bit at a time.':'Way too high. Loosen slowly, a tiny bit at a time.'):ok?'Just right!':cents<0?'A little low: tighten a tiny bit.':'A little high: loosen a tiny bit.';
 const now=performance.now();if(ok){if(!TN.hold)TN.hold=now;if(now-TN.hold>800&&!TN.done.has(k)){TN.done.add(k);SND.coin&&SND.coin();tnRender(f);tnDone()}}else TN.hold=0}
function tnDone(){const all=TN.done.size===6;$('#tnAll').hidden=!all;$('#tnCount').textContent=TN.done.size+' of 6 strings in tune'}
function tnLoop(){TN.raf=requestAnimationFrame(tnLoop);const now=performance.now();if(now-TN.t<70)return;TN.t=now;
 TN.an.getFloatTimeDomainData(TN.buf);
 /* nothing at all coming in after a few seconds: say so, instead of looking like it's listening */
 if(!TN.heard){for(let i=0;i<TN.buf.length;i+=8)if(Math.abs(TN.buf[i])>1e-6){TN.heard=true;break}
  if(!TN.heard&&now-TN.t0>3000){TN.warned=true;$('#tnSay').textContent=TN.ctx.state!=='running'?'The sound is paused. Close the tuner and open it again.':"I can't hear the microphone. Close the tuner and open it again. Still nothing? A grown-up can check Settings › Apps › Safari › Microphone.";return}}
 const f=tnPitch(TN.buf,TN.ctx.sampleRate);
 if(f==null||f<60||f>1000){TN.last=[];tnRender(null);return}
 TN.last.push(f);if(TN.last.length>5)TN.last.shift();const m=[...TN.last].sort((a,b)=>a-b)[TN.last.length>>1];tnRender(m)}
async function tnStart(){if(TN.on||TN.starting)return;const say=$('#tnSay');
 if(!navigator.mediaDevices||!navigator.mediaDevices.getUserMedia){say.textContent='This browser can\'t use the microphone. Use a clip-on tuner, or ask a grown-up.';return}
 /* iPad and iPhone only let sound start right inside the tap, so start it before asking for the microphone */
 const AC=window.AudioContext||window.webkitAudioContext;let ctx=null;try{ctx=new AC();ctx.resume().catch(()=>{})}catch(e){}
 TN.starting=true;say.textContent='Asking to use the microphone…';
 try{TN.stream=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:false,noiseSuppression:false,autoGainControl:false}})}
 catch(e){TN.starting=false;if(ctx)ctx.close().catch(()=>{});say.textContent='The tuner needs the microphone. Close the tuner, open it again and tap Allow. If it never asks, a grown-up can check Settings › Apps › Safari › Microphone.';return}
 TN.starting=false;if($('#tunerOv').hidden){if(ctx)ctx.close().catch(()=>{});TN.stream.getTracks().forEach(t=>t.stop());TN.stream=null;return}
 TN.ctx=ctx||new AC();if(TN.ctx.state!=='running'){try{await Promise.race([TN.ctx.resume(),new Promise(r=>setTimeout(r,800))])}catch(e){}}
 const src=TN.ctx.createMediaStreamSource(TN.stream);TN.an=TN.ctx.createAnalyser();TN.an.fftSize=4096;src.connect(TN.an);TN.buf=new Float32Array(TN.an.fftSize);
 /* Safari only runs sound parts that lead to the speaker: send it there through a volume of zero */
 const mute=TN.ctx.createGain();mute.gain.value=0;TN.an.connect(mute);mute.connect(TN.ctx.destination);
 TN.heard=false;TN.warned=false;TN.t0=performance.now();say.textContent='Pluck one string at a time.';
 TN.on=true;$('#tnGo').hidden=true;$('#tnLive').hidden=false;tnRender(null);tnLoop()}
function tnStop(){cancelAnimationFrame(TN.raf);TN.on=false;if(TN.stream)TN.stream.getTracks().forEach(t=>t.stop());TN.stream=null;if(TN.ctx){TN.ctx.close().catch(()=>{});TN.ctx=null}
 const g=$('#tnGo'),l=$('#tnLive');if(g)g.hidden=false;if(l)l.hidden=true}
function openTuner(){tnWatch();TN.lock=-1;TN.done=new Set();TN.hold=0;TN.last=[];$('#tnAll').hidden=true;$('#tnCount').textContent='0 of 6 strings in tune';
 $('#tnSay').textContent='Tap Start, then pluck one string at a time.';$('#tunerOv').hidden=false;tnRender(null);setTimeout(()=>$('#tnGo').focus(),40)}
/* stop listening whenever the tuner closes (× button, Escape, anything) or the app goes to the background */
function tnWatch(){if(TN.obs)return;const o=$('#tunerOv');TN.obs=new MutationObserver(()=>{if(o.hidden)tnStop()});TN.obs.observe(o,{attributes:true,attributeFilter:['hidden']})}
document.addEventListener('visibilitychange',()=>{if(document.hidden&&TN.on){tnStop();const s=$('#tnSay');if(s)s.textContent='Paused. Tap Start to listen again.'}});
