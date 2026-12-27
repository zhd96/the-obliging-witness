/* Clicks, keys, touch controls and start-up. Loaded last. */
/* ---------- actions ---------- */
$('#dlg').addEventListener('close',()=>{striking=0;talkRun++;$('#db').classList.remove('talking');hush();hol.act=null;hol.reach=0;for(const k in NPC)NPC[k].hold=false;S.who=null;const f=after;after=null;if(f)return f();if(S.scr!=='cover'){const id=$('#dlg').dataset.id;render();$(`[data-hs="${id}"]`)?.focus({preventScroll:true})}});
$('#dlg').addEventListener('input',e=>{if(e.target.id==='mh'){cm=+e.target.value;drawClock();if(cm===60)strike()}});
$('#dlg').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
 if(b.id==='dx')return $('#dlg').close();
 if(b.id==='tobook'){$('#dlg').close();return go('notes')}
 if(b.dataset.re)return play(b.dataset.re);
 if(b.classList.contains('nx')||b.classList.contains('sk'))return;
 if(b.dataset.st){const i=+b.dataset.st;open=open===i?null:i;$('#db').innerHTML=talkUI(S.who);$(`[data-st="${i}"]`)?.focus({preventScroll:true});mark(i);utter([[S.who,W[S.who].s[i]]]).then(()=>mark(-1));return}
 if(b.dataset.ev){const id=S.who+open,L=LIE[id],v=b.dataset.ev,draw=(m,x)=>$('#db').innerHTML=talkUI(S.who,m,x);
  if(L?.e.includes(v)&&S.act>=(L.act||1)){S.broken[id]=1;const n=open;open=null;if(L.gives){add(L.gives)}draw(L.key?'That is worth writing down.':'That line will not stand up now.',L.key?'':'hit');if(!L.key)$('.talk svg').classList.add('jolt');save();return play(id,()=>$(`[data-l="${n}"]`)?.scrollIntoView({block:'nearest'}))}
  else if(L?.e.includes(v)){draw('Watson: '+L.early);utter([['wat',L.early]])}
  else{S.miss++;draw(`That does not touch what was said. (You showed: ${EV[v][0]}.)`,'firm');hush()}return save()}
 if(b.id==='cgo'){if(+$('#ch').value===10&&+$('#cmn').value===30){S.solved.candle=1;add('candle');re()}else msg('That does not add up. Find out when it was lit and how fast it burns, then work out how many inches are gone.')}
 if(b.id==='cre')strike();
 if(b.id==='cng'){if(+$('#cn').value===11){S.solved.clock=1;add('clock');step=4;drawClock();clockStep();utter([['wat','Eleven! But the hands say ten.']])}else msg('Not quite. Hear it again?')}
 if(b.id==='cup'){step=1;S.solved.up=1;drawClock();clockStep()}
 if(b.id==='cbk'){step=2;drawClock();clockStep()}
 if(b.dataset.wax){if(b.dataset.wax==='1'){S.solved.wax=1;add('wax');re();utter([['wat','The wax is on top. So the glass was broken before the candle went out.']])}else{S.miss++;msg('Look again. Follow one of the cracks until it meets a drop of wax.')}}
 if(b.dataset.sv){const i=b.dataset.sv;S.frag['s'+i]=!S.frag['s'+i];b.setAttribute('aria-pressed',!!S.frag['s'+i])}
 if(b.id==='svg'){const n=SEV.filter((s,i)=>!!S.frag['s'+i]!==s[2]).length;if(n){S.miss++;msg('Not all of these were cut by one hand with one tool. Look at the short bar across each seven.')}else{S.solved.graver=1;add('graver');re();utter([['wat','The same nick, four times over. And one of them is signed.']])}}
 if(b.id==='under'){S.seen.under=1;add('notes');re()}
 if(b.id==='rd')readLetter();
 if(b.dataset.d){const i=+b.dataset.d,n=b.dataset.n;S.dial[i]=(S.dial[i]+ +n)%10;b.parentNode.querySelector('output').textContent=S.dial[i]}
 if(b.id==='turn'){if(S.dial.join('')==='7412'){S.solved.safe=1;add('ledger');re();readOut('safe')}else msg('The handle does not move.')}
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
 if(b.id!=='give'&&giving){giving=0;const g=$('#give');if(g)g.textContent='Show me the ending'}
 if(b.id==='again')return showReel('replay',replay);if(b.id==='againL')return showReel('interlude',()=>interlude(false));if(b.id==='pass')return actThree();if(b.id==='use')return use();if(b.dataset.k)return;if(b.dataset.go)return go(b.dataset.go);
 if(b.id==='hint'){S.hints++;say=hint();$('#wt').textContent=say;save();utter([['wat',say]]);return}
 if(b.id==='give'){if(!giving){giving=1;b.textContent='Press again: this tells you everything';return}giving=0;S.gave=true;S.end=true;S.scr='claim';say='';hush();render();return scrollTo(0,0)}
 if(b.id==='back'){cutOff();hush();music(0);rainSound(0);S.end=S.gave=false;return go(S.act===1?'study':'notes')}
 if(b.id==='reset'){if(!S.end&&!arm){arm=1;b.textContent='Press again to erase all progress';return}arm=0;cutOff();hush();music(0);rainSound(0);S=fresh();save();render();return scrollTo(0,0)}
 if(b.dataset.th){if(S.th.k!==b.dataset.th)S.th={k:b.dataset.th,x:{}};return reboard()}
 if(b.dataset.stk){const i=b.dataset.stk;S.th.x[i]=!S.th.x[i];return reboard()}
 if(b.id==='weigh'){const [ok,m]=tryTheory();if(!ok){S.miss++;reboard(m);utter([['wat',m]]);return}S.th={k:'',x:{}};
  if(S.act===1){S.act=2;return scene2('Ten had already struck','s6',()=>go('ask'))}S.solved.count=1;return scene2('The voice was forged','s9',()=>{render();scrollTo(0,0)})}
 if(b.id==='judge'){const c=S.claim,T=S.act===2?{t:['c'],e:['candle'],k:['lei'],m:['ledger'],l:['book','pc','hob','mud']}:{t3:['b'],e3:['silence'],k3:['qui'],n3:['notes'],h3:['slip'],m3:['graver']},ids=Object.keys(T);if(ids.some(i=>!c[i]))return $('#cm').textContent='Some gaps are still empty. If you lack evidence, keep searching.';
  const bad=ids.filter(i=>!T[i].includes(c[i])).length;
  if(bad){S.miss++;save();$('#cm').textContent=`Lestrade frowns. ${bad} of your ${S.act===2?'five':'six'} answers ${bad===1?'does':'do'} not hold.`}else{S[S.act===2?'mid':'end']=true;say='';hush();render();scrollTo(0,0)}}});
let giving=0;
const reboard=(m='')=>{const e=document.activeElement?.dataset||{},s=e.th?`[data-th="${e.th}"]`:e.stk?`[data-stk="${e.stk}"]`:'#weigh';$('#board').outerHTML=board(m);$(s)?.focus({preventScroll:true});save()};
/* the false ending is over: the third act begins */
const actThree=()=>{S.act=3;S.mid=false;S.claim={};S.th={k:'',x:{}};S.scr='notes';hol.tx=null;go('ask')};
$('#nav').addEventListener('click',e=>{const b=e.target.closest('[data-tab]');if(b){arm=0;giving=0;if(S.mid&&b.dataset.tab!=='claim')return actThree();go(b.dataset.tab)}});
$('#snd').addEventListener('click',e=>{sound=!sound;e.target.textContent='Sound: '+(sound?'on':'off');e.target.setAttribute('aria-pressed',sound);if(!sound){hush();music(0);rainSound(0)}});
$('#vox').addEventListener('click',e=>{voices=!voices;e.target.textContent='Voices: '+(voices?'on':'off');e.target.setAttribute('aria-pressed',voices);if(!voices)hush()});
let old=null;
$('#start').addEventListener('click',()=>{if(S.scr==='intro')return;ac??=window.AudioContext?new AudioContext():null;S=fresh();openFilm()})
$('#skip').addEventListener('click',endFilm);$('#fbar').innerHTML=reelBar();
addEventListener('keydown',e=>{if(e.key==='Escape'&&S.scr==='intro')endFilm()});
$('#resume').addEventListener('click',()=>{ac??=window.AudioContext?new AudioContext():null;S=old;S.who=null;if(S.scr==='cover')S.scr='hall';if(isRoom())enter(S.scr);render();tell()});

/* ---------- start ---------- */
const boot=d=>{const ok=x=>x&&x.v===1&&Array.isArray(x.ev);if(ok(d)&&d.scr!=='cover'){S={...revive(d),who:null};if(S.scr==='intro')S.scr='hall';if(isRoom())enter(S.scr);return render()}
 try{const o=JSON.parse(localStorage.getItem(KEY));if(ok(o)&&(o.ev.length||Object.keys(o.seen).length)){old=revive(o);$('#resume').hidden=false;$('#start').textContent='Start again';$('#start').classList.remove('go');$('#resume').classList.add('go');$('#start').before($('#resume'))}}catch{}render()};
const H=window.claude?.hot;H?.snapshot?.(()=>S);H?.ready?H.ready(boot):boot(H?.data??{});requestAnimationFrame(tick);
