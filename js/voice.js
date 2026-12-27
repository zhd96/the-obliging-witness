/* Spoken lines. Recorded ones are played from voice/ (REC, in lines.js, lists them). A line without a recording, or one that will not play,
   is read by a British voice on the player's own device.
   n: voices to try in order (Mac and iPhone names first, then Windows and Edge), p pitch, r speed. Watson tells the story. */
let speaking=null,voices=true,vrun=0,pend=null,keep=null;
const synth=window.speechSynthesis;
const VO={
wat:{n:['Jamie','Daniel','Ryan','Google UK English Male','George'],p:1,r:.98},
hol:{n:['Oliver','Arthur','Reed','Thomas','Google UK English Male','George','Daniel'],p:1.06,r:1.06},
hob:{n:['Grandpa','Alfie','George','Daniel'],p:.82,r:.86},
jul:{n:['Eddy','Elliot','Ryan','Google UK English Male','Daniel'],p:1.28,r:1.12},
cla:{n:['Serena','Kate','Martha','Shelley','Sonia','Google UK English Female','Hazel','Flo'],p:1.12,r:.98},
qui:{n:['Rocko','Ethan','Oliver','George','Google UK English Male','Daniel'],p:.76,r:.88},
lei:{n:['Grandpa','Noah','Thomas','Google UK English Male','Daniel'],p:.9,r:1.04},
con:{n:['Ryan','Daniel','Google UK English Male'],p:.95,r:1.04},
les:{n:['Rocko','Ryan','Google UK English Male','Daniel'],p:1.15,r:1.12},
har:{n:['Daniel','Arthur','George','Google UK English Male'],p:.7,r:.88}};
const LADY=/serena|kate|martha|shelley|sonia|female|hazel|flo|sandy|grandma|stephanie|libby|susan|maisie|fiona|moira|karen|tessa/i;
const voiceOf=k=>{const all=synth?.getVoices()||[],gb=all.filter(v=>/^en[-_]GB/i.test(v.lang)),fine=v=>/premium|enhanced|natural|siri/i.test(v.name)?1:0;
 for(const n of VO[k].n){const m=gb.filter(v=>v.name.replace(/^Microsoft /,'').startsWith(n)).sort((a,b)=>fine(b)-fine(a))[0];if(m)return m}
 return gb.find(v=>LADY.test(v.name)===(k==='cla'))||gb[0]||null};
const spoken=t=>t.replace(/[“”]/g,'').replace(/£([\d,]+)/g,'$1 pounds').replace(/\b(\d{1,2}):00\b/g,'$1 o’clock').replace(/\bMr\b/g,'Mister').replace(/\bDr\b/g,'Doctor').replace(/\bSt\b/g,'Saint').replace(/\b([A-Z])\.([A-Z])\./g,'$1 $2.').replace(/½/g,' and a half');
const setSp=k=>{speaking=k;document.documentElement.dataset.sp=k||''};
/* a timer that waits while an ending is paused */
const later=(o,f,ms)=>o.id=setTimeout(()=>held?later(o,f,1000):f(),ms);
const holdVoice=on=>{if(!pend)return;try{if(tape.onended)on?tape.pause():tape.play().catch(()=>{});else on?synth?.pause():synth?.resume()}catch{}};
const hush=()=>{vrun++;setSp(null);const p=pend;pend=null;try{synth?.cancel()}catch{}p?.()};
const one=(k,t)=>new Promise(done=>{const v=voices&&sound?voiceOf(k):null;if(!v)return done(false);
 const t1={},t2={},end=ok=>{clearTimeout(t1.id);clearTimeout(t2.id);if(pend!==stop)return;pend=null;setSp(null);done(ok)},stop=()=>{clearTimeout(t1.id);clearTimeout(t2.id);done(false)};pend=stop;
 const u=keep=new SpeechSynthesisUtterance(spoken(t));u.voice=v;u.lang='en-GB';u.pitch=VO[k].p;u.rate=VO[k].r;
 u.onstart=()=>{clearTimeout(t1.id);if(pend===stop)setSp(k)};u.onend=()=>end(true);u.onerror=()=>end(false);
 later(t1,()=>end(false),2500);later(t2,()=>{synth.cancel();end(false)},3500+t.length*105/VO[k].r);
 try{synth.resume();synth.speak(u)}catch{end(false)}});
/* the name of a line's recording: a hash of who says it and its letters and digits. docs/VOICES.md tells how they were made */
const lineId=(k,t)=>{const s=k+'|'+t.toLowerCase().replace(/[^a-z0-9£]+/g,'');let h=0x811c9dc5;for(let i=0;i<s.length;i++)h=Math.imul(h^s.charCodeAt(i),0x01000193)>>>0;return h.toString(16).padStart(8,'0')};
const recorded=(k,t)=>REC[k]?.includes(lineId(k,t));
/* lines asked for that have no recording; the tests look at it */
const unread=new Set;
/* one audio element for everything: phones let it play once it has been touched */
const tape=new Audio;tape.preload='auto';
addEventListener('pointerdown',()=>{if(!pend){tape.muted=true;tape.src='voice/hush.mp3';tape.play().catch(()=>{})}},{once:true,capture:true});
/* true: heard to the end, false: stopped, null: it would not play */
const clip=(k,t)=>new Promise(done=>{const t1={},end=r=>{clearTimeout(t1.id);tape.onended=tape.onerror=tape.onplaying=null;if(pend!==stop)return;pend=null;setSp(null);done(r)},stop=()=>{clearTimeout(t1.id);tape.onended=tape.onerror=tape.onplaying=null;tape.pause();done(false)};pend=stop;
 tape.muted=false;tape.src=`voice/${k}/${lineId(k,t)}.mp3`;tape.onplaying=()=>{clearTimeout(t1.id);if(pend===stop)setSp(k)};tape.onended=()=>end(true);tape.onerror=()=>end(null);later(t1,()=>{tape.pause();end(null)},6000);
 tape.play().catch(e=>{if(!held&&e.name!=='AbortError')end(null)})});
/* say a list of [who, words, what to do as it starts]. Without a recording, long lines go sentence by sentence. Stops when anything else is said. True if every word was heard */
const utter=async parts=>{hush();const run=vrun;let ok=true;for(const [k,t,cb] of parts){if(run!==vrun)return;cb?.();if(!recorded(k,t))unread.add(k+': '+t);if(voices&&sound&&recorded(k,t)){const r=await clip(k,t);if(run!==vrun)return;if(r!==null){ok=r&&ok;continue}}for(const s of t.match(/[^.?!]+(?:[.?!]+[”’]?|$)(?:\s|$)|.+$/g)||[t]){if(run!==vrun)return;if(s.trim())ok=await one(k,s.trim())&&ok}}return ok&&run===vrun};
const bubSay=(a,t)=>{if(isRoom()&&!speaking&&!pend&&!said.has(t)){said.add(t);utter([[a.k,t]])}};
const said=new Set;
synth?.getVoices();addEventListener('pagehide',()=>synth?.cancel());document.addEventListener('visibilitychange',()=>{if(document.hidden)reel&&!reel.over?holdReel(true):hush()});
