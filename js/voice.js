/* Spoken lines. Uses the British voices already on the player's device, so there are no sound files.
   n: voices to try in order (Mac and iPhone names first, then Windows and Edge), p pitch, r speed. Watson tells the story. */
let speaking=null,voices=true,vrun=0,pend=null,keep=null;
const synth=window.speechSynthesis;
const VO={
wat:{n:['Jamie','Daniel','Ryan','Google UK English Male','George'],p:1,r:.98},
hol:{n:['Oliver','Arthur','Reed','Thomas','Google UK English Male','George','Daniel'],p:1.06,r:1.06},
hob:{n:['Grandpa','Alfie','George','Daniel'],p:.82,r:.86},
jul:{n:['Eddy','Elliot','Ryan','Google UK English Male','Daniel'],p:1.28,r:1.12},
cla:{n:['Serena','Kate','Martha','Shelley','Sonia','Google UK English Female','Hazel','Flo'],p:1.12,r:.98},
qui:{n:['Grandpa','Noah','Thomas','Google UK English Male','Daniel'],p:1.4,r:1.02},
lei:{n:['Rocko','Ethan','Oliver','George','Google UK English Male','Daniel'],p:.72,r:.9},
les:{n:['Rocko','Ryan','Google UK English Male','Daniel'],p:1.15,r:1.12},
har:{n:['Daniel','Arthur','George','Google UK English Male'],p:.7,r:.88}};
const LADY=/serena|kate|martha|shelley|sonia|female|hazel|flo|sandy|grandma|stephanie|libby|susan|maisie|fiona|moira|karen|tessa/i;
const voiceOf=k=>{const all=synth?.getVoices()||[],gb=all.filter(v=>/^en[-_]GB/i.test(v.lang)),fine=v=>/premium|enhanced|natural|siri/i.test(v.name)?1:0;
 for(const n of VO[k].n){const m=gb.filter(v=>v.name.replace(/^Microsoft /,'').startsWith(n)).sort((a,b)=>fine(b)-fine(a))[0];if(m)return m}
 return gb.find(v=>LADY.test(v.name)===(k==='cla'))||gb[0]||null};
const spoken=t=>t.replace(/[“”]/g,'').replace(/£([\d,]+)/g,'$1 pounds').replace(/\b(\d{1,2}):00\b/g,'$1 o’clock').replace(/\bMr\b/g,'Mister').replace(/\bDr\b/g,'Doctor').replace(/\bSt\b/g,'Saint').replace(/\b([A-Z])\.([A-Z])\./g,'$1 $2.').replace(/½/g,' and a half');
const setSp=k=>{speaking=k;document.documentElement.dataset.sp=k||''};
const hush=()=>{vrun++;setSp(null);const p=pend;pend=null;try{synth?.cancel()}catch{}p?.()};
const one=(k,t)=>new Promise(done=>{const v=voices&&sound?voiceOf(k):null;if(!v)return done(false);
 let t1,t2;const end=ok=>{clearTimeout(t1);clearTimeout(t2);if(pend!==stop)return;pend=null;setSp(null);done(ok)},stop=()=>{clearTimeout(t1);clearTimeout(t2);done(false)};pend=stop;
 const u=keep=new SpeechSynthesisUtterance(spoken(t));u.voice=v;u.lang='en-GB';u.pitch=VO[k].p;u.rate=VO[k].r;
 u.onstart=()=>{clearTimeout(t1);if(pend===stop)setSp(k)};u.onend=()=>end(true);u.onerror=()=>end(false);
 t1=setTimeout(()=>end(false),2500);t2=setTimeout(()=>{synth.cancel();end(false)},3500+t.length*105/VO[k].r);
 try{synth.resume();synth.speak(u)}catch{end(false)}});
/* say a list of [who, words, what to do as it starts]. Long lines go sentence by sentence. Stops when anything else is said */
const utter=async parts=>{hush();const run=vrun;for(const [k,t,cb] of parts){if(run!==vrun)return;cb?.();for(const s of t.match(/[^.?!]+(?:[.?!]+[”’]?|$)(?:\s|$)|.+$/g)||[t]){if(run!==vrun)return;if(s.trim())await one(k,s.trim())}}};
const bubSay=(a,t)=>{if(isRoom()&&!speaking&&!pend&&!said.has(t)){said.add(t);utter([[a.k,t]])}};
const said=new Set;
synth?.getVoices();addEventListener('pagehide',()=>synth?.cancel());document.addEventListener('visibilitychange',()=>{if(document.hidden)hush()});
/* who says what when a lie is broken, where the text mixes speakers */
const SAID={
lei1:[['hol','The boy left at eleven forty. You were here at eleven fifty, on foot. Your house is forty minutes away.'],['wat','Leighton turns white.'],['lei','I met him on the road.']],
lei2:[['lei','These estimates are never exact! An hour either way means nothing.'],['wat','A moment ago it was exactly as the clock says.']],
lei3:[['lei','Carbolic? Every house has disinfectant!'],['wat','Not this one. They use soap. Only one man here has that smell on his hands.']]};
