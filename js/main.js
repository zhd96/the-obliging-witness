/* Clicks, keys, touch controls and start-up. Loaded last. */
/* ---------- actions ---------- */
$('#dlg').addEventListener('close',()=>{striking=0;hush();hol.act=null;hol.reach=0;for(const k in NPC)NPC[k].hold=false;S.who=null;if(S.scr!=='cover'){const id=$('#dlg').dataset.id;render();$(`[data-hs="${id}"]`)?.focus({preventScroll:true})}});
$('#dlg').addEventListener('input',e=>{if(e.target.id==='mh'){cm=+e.target.value;drawClock();if(cm===60)strike()}});
$('#dlg').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
 if(b.id==='dx')return $('#dlg').close();
 if(b.dataset.st){const i=+b.dataset.st;open=open===i?null:i;$('#db').innerHTML=talkUI(S.who);$(`[data-st="${i}"]`)?.focus({preventScroll:true});mark(i);utter([[S.who,W[S.who].s[i]]]).then(()=>mark(-1));return}
 if(b.dataset.ev){const id=S.who+open;if(LIE[id]?.[0].includes(b.dataset.ev)){S.broken[id]=1;open=null;$('#db').innerHTML=talkUI(S.who,'Lie exposed. That line will not stand up now.','hit');$('.talk svg').classList.add('jolt');utter(SAID[id]||[[S.who,LIE[id][1]]])}else{S.miss++;$('#db').innerHTML=talkUI(S.who,`That does not contradict what was said. (You showed: ${EV[b.dataset.ev][0]}.)`,'firm');hush()}return save()}
 if(b.id==='cgo'){if(+$('#ch').value===10&&+$('#cmn').value===30){S.solved.candle=1;add('candle');re()}else msg('That does not add up. Find out when it was lit and how fast it burns, then work out how many inches are gone.')}
 if(b.id==='cre')strike();
 if(b.id==='cng'){if(+$('#cn').value===11){step=2;clockStep()}else msg('Not quite. Hear it again?')}
 if(b.dataset.q){if(b.dataset.q==='1'){S.solved.clock=1;add('clock');step=3;clockStep()}else msg('That does not hold. Ask Quill how an old clock like this keeps count.')}
 if(b.id==='rd')readLetter();
 if(b.dataset.d){const i=+b.dataset.d,n=b.dataset.n;S.dial[i]=(S.dial[i]+ +n)%10;b.parentNode.querySelector('output').textContent=S.dial[i]}
 if(b.id==='turn'){if(S.dial.join('')==='7412'){S.solved.safe=1;add('ledger');re()}else msg('The handle does not move.')}
 save()});
let lastHit='';
const hot=(e,key)=>{const g=e.target.closest('[data-hs],[data-exit],[data-who]');if(!g||!isRoom())return false;const id=g.dataset.hs||g.dataset.exit||g.dataset.who;
 if(hol.reach)return true;
 if(lastHit===id&&hol.tx!=null){hol.x=hol.tx;hol.y=hol.ty;return true}lastHit=id;for(const k in NPC)NPC[k].hold=false;
 if(g.dataset.hs)lookAt(id);else if(g.dataset.exit)leave(id);else talkTo(id);return true};
$('#view').addEventListener('keydown',e=>{if((e.key==='Enter'||e.key===' ')&&hot(e))e.preventDefault()});
const use=()=>{if(!near||hol.reach||$('#dlg').open)return;const g=$(near);if(g.dataset.hs)lookAt(g.dataset.hs);else if(g.dataset.who)talkTo(g.dataset.who)};
const KM={ArrowLeft:'l',a:'l',ArrowRight:'r',d:'r',ArrowUp:'u',w:'u',ArrowDown:'d',s:'d'};
addEventListener('keydown',e=>{if(!isRoom()||$('#dlg').open||e.ctrlKey||e.metaKey||e.altKey)return;const k=KM[e.key]||KM[e.key.toLowerCase()];if(k){keys[k]=1;e.preventDefault()}else if((e.key.toLowerCase()==='e'||((e.key===' '||e.key==='Enter')&&(e.target===document.body)))&&near){use();e.preventDefault()}});
addEventListener('keyup',e=>{const k=KM[e.key]||KM[e.key.toLowerCase()];if(k)keys[k]=0});addEventListener('blur',()=>keys={});
const hold=e=>{const b=e.target.closest('[data-k]');if(!b)return;e.preventDefault();keys={};keys[b.dataset.k]=1;b.setPointerCapture?.(e.pointerId)};
$('#view').addEventListener('pointerdown',hold);for(const t of ['pointerup','pointercancel'])addEventListener(t,e=>{if(e.target.closest?.('[data-k]'))keys={}});$('#view').addEventListener('contextmenu',e=>{if(e.target.closest('[data-k]'))e.preventDefault()});
$('#view').addEventListener('change',e=>{const c=e.target.dataset.c;if(c){S.claim[c]=e.target.value;save()}});
let arm=0;
$('#view').addEventListener('click',e=>{if(hot(e))return;const b=e.target.closest('button');if(!b){const r=e.target.closest('.room');if(r&&isRoom()&&!hol.reach){const q=r.getBoundingClientRect();for(const k in NPC)NPC[k].hold=false;walk(hol,Math.max(24,Math.min(1176,(e.clientX-q.left)/q.width*1200)),Math.max(608,Math.min(690,(e.clientY-q.top)/q.height*700)))}return}
 if(b.id==='again')return replay();if(b.id==='use')return use();if(b.dataset.k)return;
 if(b.id==='hint'){S.hints++;say=hint();$('#wt').textContent=say;save();utter([['wat',say]]);return}
 if(b.id==='reset'){if(!S.end&&!arm){arm=1;b.textContent='Press again to erase all progress';return}arm=0;S=fresh();save();render();return scrollTo(0,0)}
 if(b.id==='judge'){const c=S.claim,T=['clock','candle','mud'],ids=['t','e1','e2','w','k','m','l'];if(ids.some(i=>!c[i]))return $('#cm').textContent='Some gaps are still empty. If you lack evidence, keep searching.';
  let bad=0;if(c.t!=='c')bad++;if(!T.includes(c.e1))bad++;if(!T.includes(c.e2)||c.e2===c.e1)bad++;if(c.w!=='y')bad++;if(c.k!=='lei')bad++;if(c.m!=='ledger')bad++;if(!['book','pc','hob'].includes(c.l))bad++;
  if(bad){S.miss++;save();$('#cm').textContent=`Lestrade frowns. ${bad} of your seven answers ${bad===1?'does':'do'} not hold.`}else{S.end=true;say='';hush();render();scrollTo(0,0)}}});
$('#nav').addEventListener('click',e=>{const b=e.target.closest('[data-tab]');if(b){arm=0;go(b.dataset.tab)}});
$('#snd').addEventListener('click',e=>{sound=!sound;e.target.textContent='Sound: '+(sound?'on':'off');e.target.setAttribute('aria-pressed',sound);if(!sound){hush();music(0);rainSound(0)}});
$('#vox').addEventListener('click',e=>{voices=!voices;e.target.textContent='Voices: '+(voices?'on':'off');e.target.setAttribute('aria-pressed',voices);if(!voices)hush()});
let old=null;
$('#start').addEventListener('click',()=>{if(S.scr==='intro')return;ac??=window.AudioContext?new AudioContext():null;S=fresh();film()})
$('#skip').addEventListener('click',endFilm);
addEventListener('keydown',e=>{if(e.key==='Escape'&&S.scr==='intro')endFilm()});
$('#resume').addEventListener('click',()=>{ac??=window.AudioContext?new AudioContext():null;S=old;S.who=null;if(S.scr==='cover')S.scr='study';if(isRoom())enter(S.scr);render();tell()});

/* ---------- start ---------- */
const boot=d=>{const ok=x=>x&&x.v===1&&Array.isArray(x.ev);if(ok(d)&&d.scr!=='cover'){S={...fresh(),...d,who:null};if(S.scr==='intro')S.scr='study';if(isRoom())enter(S.scr);return render()}
 try{const o=JSON.parse(localStorage.getItem(KEY));if(ok(o)&&(o.ev.length||Object.keys(o.seen).length)){old={...fresh(),...o};$('#resume').hidden=false;$('#start').textContent='Start again';$('#start').classList.remove('go');$('#resume').classList.add('go');$('#start').before($('#resume'))}}catch{}render()};
const H=window.claude?.hot;H?.snapshot?.(()=>S);H?.ready?H.ready(boot):boot(H?.data??{});requestAnimationFrame(tick);
