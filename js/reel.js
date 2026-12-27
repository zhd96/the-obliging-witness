/* The bar under the opening film and both endings: pause, ten seconds back or on, and a line to drag.
   The film is a video and keeps its own time. An ending is a script, so it has a reel: the clock that director() waits by.
   To go on, the script is run very fast and unseen (spin); to go back, it is started again and run on to the place.
   MARKS (marks.js) says when each shot begins, so that the bar knows how long the whole is. */
const ICON={play:'M7 4l13 8-13 8z',hold:'M6 4h4v16H6zM14 4h4v16h-4z'};
const reelBar=()=>`<div class="reel" role="group" aria-label="Playback"><button class="rl-p"><svg viewBox="0 0 24 24" aria-hidden="true"><path/></svg></button><button class="rl-b" aria-label="Back ten seconds">−10</button><button class="rl-f" aria-label="Forward ten seconds">+10</button><input type="range" min="0" max="1" step="1" value="0" aria-label="Place in the scene"><span class="rl-t"></span></div>`;
const clockText=s=>`${Math.floor(s/60)}:${String(Math.floor(s%60)).padStart(2,'0')}`;
/* player: at() and len() in seconds, held(), hold(on), seek(seconds) */
let player=null,dragging=false;
const paint=()=>{const b=$('#view .reel')||$('#fbar .reel');if(!b||!player)return;const n=player.len()||0,t=Math.min(player.at(),n),r=b.querySelector('input'),h=player.held(),p=b.querySelector('.rl-p'),d=ICON[h?'play':'hold'];
 if(+r.max!==Math.ceil(n))r.max=Math.ceil(n);if(!dragging)r.value=t;const s=dragging?+r.value:t;r.style.setProperty('--at',(n?s/n*100:0)+'%');r.setAttribute('aria-valuetext',`${clockText(s)} of ${clockText(n)}`);
 const tx=`${clockText(s)} / ${clockText(n)}`;if(b.lastChild.textContent!==tx)b.lastChild.textContent=tx;
 if(p.firstChild.firstChild.getAttribute('d')!==d){p.firstChild.firstChild.setAttribute('d',d);p.setAttribute('aria-label',h?'Play':'Pause')}};
setInterval(paint,200);
const seekTo=s=>{if(player){player.seek(Math.max(0,Math.min(s,player.len()||0)));paint()}};
document.addEventListener('click',e=>{if(!player)return;if(e.target.closest('.rl-p')||(e.target.closest('#cut,#cin.vid')&&!reel?.over))player.hold(!player.held());else if(e.target.closest('.rl-b'))seekTo(player.at()-10);else if(e.target.closest('.rl-f'))seekTo(player.at()+10);else return;paint()});
document.addEventListener('input',e=>{if(e.target.closest('.reel')){dragging=true;paint()}});
document.addEventListener('change',e=>{if(e.target.closest('.reel')){dragging=false;seekTo(+e.target.value)}});
addEventListener('pointercancel',()=>dragging=false);
addEventListener('keydown',e=>{if(!player||reel?.over||$('#dlg').open||e.ctrlKey||e.metaKey||e.altKey||e.target.closest?.('input,select'))return;const k=e.key;
 if(k===' '&&!e.target.closest?.('button'))player.hold(!player.held());else if(k==='ArrowLeft')seekTo(player.at()-10);else if(k==='ArrowRight')seekTo(player.at()+10);else return;e.preventDefault();paint()});

const filmPlayer=v=>({at:()=>v.currentTime,len:()=>v.duration,held:()=>v.paused,hold:on=>on?v.pause():v.play().catch(()=>{}),seek:s=>{v.currentTime=Math.min(s,v.duration-.1)}});

/* ---------- the endings ---------- */
/* k: shot, t0: when it began by lastT, to: where a fast run should stop, in ms */
let reel=null,runs=0;
const reelAt=()=>{if(!reel)return 0;const M=reel.m,k=Math.max(0,reel.k),a=M[Math.min(k,M.length-1)];return reel.k<0?0:Math.min(a+lastT-reel.t0,(M[k+1]??M.at(-1))-1)};
const holdReel=on=>{if(!reel)return;if(reel.over)return on?0:startReel(0);if(!!reel.held===on)return;reel.held=held=on;$('#cut')?.classList.toggle('held',on);try{on?ac?.suspend():ac?.resume()}catch{}holdVoice(on)};
/* leave an ending, or begin it again */
const cutOff=()=>{cutRun++;runs++;if(reel?.sound)sound=true;if(held){held=false;try{ac?.resume()}catch{}}waits=[];reel=null;player=null};
/* name: whose marks; script: the ending; then: what follows when it was seen to the end */
const showReel=(name,script,then)=>{const m=MARKS[name];hush();cutOff();
 player={at:()=>reel?.over?reel.m.at(-1)/1000:reelAt()/1000,len:()=>m.at(-1)/1000,held:()=>!!reel&&(reel.held||!!reel.over),hold:holdReel,seek:s=>{if(!reel)return;const to=s*1000;if(reel.over||to<reelAt())startReel(to);else{if(reel.held)holdReel(false);hush();spin(to)}}};
 const P=player;startReel=to=>{hush();cutOff();player=P;$('#cut').classList.remove('held');const r=reel={name,m,k:-1,t0:lastT,to:0,seen:[]};script().then(done=>{if(!done||reel!==r)return;r.over=true;then?.()},e=>{runs++;throw e});if(to>0)spin(to)};
 startReel(0);paint()};
let startReel=()=>{};
/* run the script on to a place without showing or sounding it; it stops early, at the start of a line, rather than in the middle of one */
const spin=async to=>{const r=reel,run=++runs,real=r.sound||sound,flush=new MessageChannel;let go;flush.port1.onmessage=()=>go();r.to=to;r.fast=true;r.sound=real;sound=false;
 const turn=()=>new Promise(f=>{go=f;flush.port2.postMessage(0)});await turn();
 while(run===runs&&reel===r&&r.fast&&!r.over&&reelAt()<to){const next=Math.min(...waits.map(w=>w.at)),step=cast.some(a=>a.tx!=null)||!isFinite(next)?50:Math.max(1,Math.min(next-lastT,to-reelAt()));lastT+=step;lag-=step;for(const a of [...cast])if(a.j)move(a,step/1000);ring();await turn()}
 if(run===runs&&reel===r)arrive(r)};
const arrive=r=>{r.fast=false;if(r.sound){sound=true;r.sound=false}if(!r.over){const [on,l,mood]=tune;music(on,l,mood);rainSound(wetness)}};
/* say a line; in a fast run, only wait as long as it would take, unless this is the place to stop */
const lineMs=t=>600+t.length*62;
const reelSay=(parts,ms=0)=>{const r=reel;if(r?.fast){const n=Math.max(ms,lineMs(parts[0][1]));if(reelAt()+n<=r.to)return new Promise(f=>waits.push({at:lastT+n,f}));arrive(r)}return utter(parts)};
const reelShot=()=>{if(!reel)return;reel.k++;reel.t0=lastT;reel.seen.push(lastT);if(reel.fast&&reelAt()>=reel.to)arrive(reel)};
