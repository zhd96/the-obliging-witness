/* An original score for the film and the replay, played live with Web Audio: plucked strings, low strings and a clock's tick. No files. */
let score=null;
const NOTE=n=>440*2**((n-69)/12);
/* eight bars of 6/8 in D minor. bass: one low note a bar; run: six plucked notes a bar; tune: [bar, beat, note, length in beats] */
const SCORE={bass:[38,38,34,33,38,43,34,33],
 run:[[62,69,65,74,69,65],[62,69,65,73,69,65],[58,65,62,70,65,62],[57,64,61,69,64,61],[62,69,65,77,74,69],[55,62,58,70,67,62],[58,65,62,74,70,65],[57,64,61,67,64,57]],
 tune:[[2,0,77,2],[2,2,76,1],[2,3,74,3],[3,0,73,4],[3,4,76,2],[4,0,81,3],[4,3,77,2],[4,5,76,1],[5,0,74,3],[5,3,79,3],[6,0,77,2],[6,2,74,2],[6,4,70,2],[7,0,73,5]]};
/* what was last asked for, to take it up again after a jump */
let tune=[0],wetness=0;
const music=(on,lvl=.5,mood='chase')=>{tune=[on,lvl,mood];if(score){const s=score;score=null;clearInterval(s.t);try{s.g.gain.cancelScheduledValues(ac.currentTime);s.g.gain.setTargetAtTime(0,ac.currentTime,.5);setTimeout(()=>s.g.disconnect(),3000)}catch{}}
 if(!on||!sound||!ac)return;
 try{ac.resume();const g=ac.createGain(),lp=ac.createBiquadFilter(),wet=ac.createDelay(1),fb=ac.createGain(),beat=mood==='dark'?.42:.235;g.gain.setValueAtTime(0,ac.currentTime);g.gain.linearRampToValueAtTime(lvl,ac.currentTime+2);
  lp.type='lowpass';lp.frequency.value=5200;wet.delayTime.value=.19;fb.gain.value=.3;lp.connect(g).connect(ac.destination);lp.connect(wet);wet.connect(fb).connect(wet);fb.connect(g);
  const env=(t,a,p,l,to=lp)=>{const v=ac.createGain();v.gain.setValueAtTime(.0001,t);v.gain.linearRampToValueAtTime(p,t+a);v.gain.exponentialRampToValueAtTime(.0004,t+l);v.connect(to);return v},
   osc=(ty,f,t,l,v,det=0)=>{const o=ac.createOscillator();o.type=ty;o.frequency.value=f;o.detune.value=det;o.connect(v);o.start(t);o.stop(t+l+.05);return o},
   pluck=(n,t,p)=>{const v=env(t,.004,p,.5);osc('triangle',NOTE(n),t,.5,v);osc('square',NOTE(n)*2,t,.12,env(t,.002,p*.16,.12))},
   bow=(n,t,l,p)=>{const f=ac.createBiquadFilter();f.type='lowpass';f.frequency.value=NOTE(n)*4.5;f.connect(lp);const v=ac.createGain();v.gain.setValueAtTime(0,t);v.gain.linearRampToValueAtTime(p,t+Math.min(.16,l*.3));v.gain.setValueAtTime(p,t+l*.75);v.gain.linearRampToValueAtTime(0,t+l+.12);v.connect(f);for(const d of [-6,5]){const o=osc('sawtooth',NOTE(n),t,l+.15,v,d),w=ac.createOscillator(),wg=ac.createGain();w.frequency.value=5.4;wg.gain.value=n>60?7:2;w.connect(wg).connect(o.detune);w.start(t);w.stop(t+l+.2)}},
   tock=(t,hi)=>osc('square',hi?1900:1350,t,.03,env(t,.001,.035,.03));
  let bar=0,at=ac.currentTime+.15;const fill=()=>{while(at<ac.currentTime+2.5){const b=bar%8,T=i=>at+i*beat;
    bow(SCORE.bass[b],T(0),beat*5.8,mood==='dark'?.13:.085);if(mood==='dark')bow(SCORE.bass[b]+12,T(0),beat*5.8,.035);
    for(let i=0;i<6;i++){if(mood!=='dark'||i%2===0)pluck(SCORE.run[b][i]-(mood==='dark'?12:0),T(i),(i%3===0?.16:.1)*(bar<2?.6:1))}
    tock(T(0),1);tock(T(3),0);
    if(bar>=2)for(const [B,q,n,l] of SCORE.tune)if(B===b)bow(n-(mood==='dark'?12:0),T(q),l*beat*.96,.05);
    at+=6*beat;bar++}};
  fill();score={g,t:setInterval(fill,600)}}catch{}};
const duck=v=>{tune[1]=v;if(score)try{score.g.gain.setTargetAtTime(v,ac.currentTime,.4)}catch{}};
const thud=()=>{if(!sound||!ac)return;try{const t=ac.currentTime,o=ac.createOscillator(),v=ac.createGain();o.frequency.setValueAtTime(95,t);o.frequency.exponentialRampToValueAtTime(34,t+.25);v.gain.setValueAtTime(.5,t);v.gain.exponentialRampToValueAtTime(.001,t+.5);o.connect(v).connect(ac.destination);o.start();o.stop(t+.55)}catch{}};
