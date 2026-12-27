/* Movement and acting: walk cycle, gestures, rooms and doors, speech bubbles. Looks are in figures.js. */
const RM=matchMedia('(prefers-reduced-motion:reduce)').matches;
const mk=(k,x,y,o={})=>({k,x,y,dir:1,fl:1,amp:0,ph:0,rc:0,v:300,...o});
const hol=mk('hol',-60,650),wat=mk('wat',-170,664);
const NPC={lei:mk('lei',150,600,{r:[130,300],v:80}),qui:mk('qui',450,596,{r:[440,466],v:50}),hob:mk('hob',600,606,{r:[590,730],v:95}),jul:mk('jul',850,600,{r:[840,930],v:120}),cla:mk('cla',1080,598,{r:[1045,1110],v:55,dir:-1,fl:-1}),les:mk('les',980,604,{r:[940,1030],v:80,dir:-1,fl:-1})};
/* who is in this room now. Lestrade keeps to the hall; Leighton is taken away after the second act */
const here=()=>Object.keys(NPC).filter(k=>S.scr===(k==='les'?'hall':'ask')&&!(k==='lei'&&S.act>2));
const STAND={desk:[480,1],wall:[690,-1],him:[330,-1],her:[205,1],win:[900,1],coat:[275,-1],book:[450,-1],pc:[690,1],candle:[545,-1],clock:[318,-1],fire:[330,-1],safe:[768,1],crates:[585,1]};
const IN={study:['desk','wall','win','candle','clock','fire','safe'],hall:['coat','him','book','pc','crates'],ask:['her']};
const EDGE={study:{l:'hall'},hall:{l:'ask',r:'study'},ask:{r:'hall'}};
const BARK={hob:['More coffee, anyone?','The master never missed his hot milk.'],jul:['How long is this going to take?','I could do with a drink.'],cla:['He was always kind to me.','Please, find out who did this.'],qui:['She is older than any of us, that clock.','He was always good to me, sir.'],les:['I had him by six this morning, Mr Holmes.','Clocks do not lie.'],lei:['A sad business. But a clear one, surely.','I have patients to see in the morning.'],
 study:['Five clocks in here, and not one is ticking.','It is very cold by that window.','I shall take notes, Holmes.'],hall:['Somebody keeps this floor very clean.','That coat has seen a few card tables.']};
let cur=[],near=null,bark={t:3},keys={},lastT=0,cutRun=0;
/* the clock everything moves by: lag is how far it is behind the browser's, held stops it, waits are the timers kept by it */
let lag=0,held=false,waits=[];
const ring=()=>{const due=waits.filter(w=>w.at<=lastT);if(due.length){waits=waits.filter(w=>w.at>lastT);due.sort((a,b)=>a.at-b.at).forEach(w=>w.f())}};
const isRoom=()=>['study','hall','ask'].includes(S.scr);
const mount=()=>{const g=$('#actors');focus=null;if(!g){cur=[];return}
 cur=isRoom()?[...here().map(k=>NPC[k]),wat,hol]:cast;
 g.innerHTML=cur.map(a=>{const n=NPC[a.k]===a;return `<g data-a="${a.k}" class="${n?'npc':'pal'}"${n?` data-who="${a.k}" role="button" tabindex="0" aria-label="Talk to ${W[a.k].n}"`:' aria-hidden="true"'}>${figure(a.k,a.prop)}</g>`}).join('');
 for(const a of cur){a.el=g.querySelector(`[data-a=${a.k}]`);a.j={};a.el.querySelectorAll('[data-j]').forEach(e=>a.j[e.dataset.j]=e)}
 if($('#names')){$('#names').innerHTML=here().map(k=>`<g class="npc" data-who="${k}" data-n="${k}" aria-hidden="true"><g class="lab">${lab(0,0,W[k].f)}</g></g>`).join('');for(const k of here())NPC[k].nm=$(`[data-n=${k}]`)}
 near=null;bark={t:2.5};cur.forEach(pose);sortA()};
let cast=[],focus=null;
const rot=(e,a)=>e&&e.setAttribute('transform',`rotate(${a.toFixed(1)})`);
const sc=y=>.8+(y-560)*.0023;
/* how far back the floor goes at each x: the desk and the sofa stand in the way */
const back=x=>S.scr==='study'&&x>360&&x<840?608:S.scr==='ask'&&x>390&&x<810?586:562;
const ik=(x,y,sx)=>{const dx=x-sx,dy=y+210,s=Math.acos(Math.min(94,Math.hypot(dx,dy))/96);return[-(Math.atan2(dx,dy)-s)*DEG,-2*s*DEG]};
/* act: a name from ACT, for ms milliseconds (or until the next one) */
const act=(a,n,ms=0)=>{a.act=n;a.at=lastT;a.until=ms?lastT+ms:0};
const prop=(a,p)=>{if(a.pp===p)return;a.pp=p;a.el.querySelectorAll('[data-p]').forEach(e=>e.setAttribute('display',e.dataset.p===p?'inline':'none'))};
const talking=a=>speaking===a.k||a.say>lastT;
let DT=0;
const pose=a=>{const s=sc(a.y),q=Math.sin(a.ph),m=a.amp,c=Math.cos(a.ph),b=RM?0:Math.sin(lastT/700+a.x*.01),th=24*m*q,tk=talking(a);
 if(a.until&&lastT>a.until){a.act=null;a.until=0}
 const n=m>.25&&!a.carry?null:a.act||(tk&&!LK[a.k].cuff&&!a.prop?'talk':null),A=n?ACT[n](RM?1:(lastT-(a.at||0))/1000,a):{},cf=LK[a.k].cuff||a.prop,e=RM?1:Math.min(1,DT*9),g=a.g??={f:[-20,-20],b:[-20,-20],wf:0,wb:0,hd:0,ln:0,cr:0,bw:0};
 const to=(k,v)=>g[k]+=(v-g[k])*e,F=A.f||(cf&&!a.prop?[28,-164]:null),B=A.b||(cf&&!a.prop?[24,-162]:null);
 for(const [k,t,w,x] of [['f',F,'wf',a.k==='hol'?4:0],['b',B,'wb',-4]]){if(t){const v=ik(t[0],t[1],x);if(g[w]<.05)g[k]=v;else g[k]=g[k].map((o,i)=>o+(v[i]-o)*e)}to(w,t?1:0)}
 to('hd',A.hd||0);to('ln',A.ln||0);to('cr',A.cr||0);to('bw',A.bw||0);if(!(A.p&&g.wf<.5))prop(a,A.p||(g.wf>.5&&a.act?A.p:null)||null);
 const kn=Math.acos(1-g.cr/130)*DEG;
 a.el.setAttribute('transform',`translate(${a.x.toFixed(1)} ${a.y.toFixed(1)}) scale(${(s*(Math.abs(a.fl)<.08?.08:a.fl)).toFixed(3)} ${s.toFixed(3)})`);
 a.j.bd.setAttribute('transform',`translate(0 ${(130*(1-Math.cos(th*Math.PI/180))+g.cr*.76-b*.8*(1-m)).toFixed(2)}) rotate(${(m*2.5).toFixed(1)})`);
 const ln=`rotate(${(g.ln+b*.4).toFixed(2)} 0 -132)`;a.j.t1.setAttribute('transform',ln);a.j.t2.setAttribute('transform',ln);
 rot(a.j.lf,-th-kn);rot(a.j.lfk,m*Math.max(0,c)*42+2*kn);rot(a.j.lb,th-kn*.8);rot(a.j.lbk,m*Math.max(0,-c)*42+2*kn);
 const sw=20*m*q,mix=(x,y,w)=>x*(1-w)+y*w,pf=a.prop?[-24,-42]:[sw+2+b,-14*m-6];
 rot(a.j.af,mix(pf[0],g.f[0],g.wf));rot(a.j.afk,mix(pf[1],g.f[1],g.wf));rot(a.j.ab,mix(-sw-2,g.b[0],g.wb));rot(a.j.abk,mix(-14*m-6,g.b[1],g.wb));
 rot(a.j.hd,b*1.2+g.hd);
 a.j.bw?.setAttribute('transform',`translate(0 ${(g.bw*.7).toFixed(2)})`);
 a.j.mo?.setAttribute('transform',`scale(1 ${tk&&!RM?(.25+.75*Math.abs(Math.sin(lastT/83+Math.sin(lastT/210)*2))).toFixed(2):0})`);
 const L=a.look;a.j.ir?.setAttribute('transform',`translate(${((L!=null?Math.max(-1.6,Math.min(1.4,(L-a.x)*a.dir/90)):Math.sin(lastT/1900+a.y)>.6?-1.2:.3)).toFixed(2)} ${(g.hd>7?.7:0)})`);
 if(a.j.sk)a.j.sk.setAttribute('transform',`skewX(${(-3.5*m*q).toFixed(2)})`);
 if(a.nm)a.nm.setAttribute('transform',`translate(${a.x.toFixed(1)} ${(a.y-s*285-44).toFixed(1)})`)};
/* people left standing find something to do with their hands */
const fidget=(a,dt)=>{if(RM||a.act||a.tx!=null||a.amp>.1||talking(a)||a.still)return;a.fw=(a.fw??1+Math.random()*3)-dt;if(a.fw<0){a.fw=2+Math.random()*4;const I=LK[a.k].idle;act(a,I[Math.random()*I.length|0],3400+Math.random()*2400)}};
const walk=(a,x,y,cb)=>{a.tx=x;a.ty=y;a.cb=cb;a.reach=0;if(!a.carry)a.act=null};
const move=(a,dt)=>{let go=false;
 if(a.tx!=null){const dx=a.tx-a.x,dy=a.ty-a.y,d=Math.hypot(dx,dy),st=a.v*dt;if(Math.abs(dx)>3)a.dir=Math.sign(dx);
  if(d<=st||RM){a.x=a.tx;a.y=a.ty;a.tx=null;const f=a.cb;a.cb=null;if(f)f()}else{a.x+=dx/d*st;a.y+=dy/d*st;go=true}}
 if(a.key){go=true;a.key=false}
 a.amp+=((go?1:0)-a.amp)*Math.min(1,dt*11);if(go){const o=Math.floor(a.ph/Math.PI);a.ph+=a.v*dt*.031;if((a===hol||a.st)&&Math.floor(a.ph/Math.PI)!==o)tap()}
 a.fl+=(a.dir-a.fl)*Math.min(1,dt*13);return go};
const sortA=()=>{const g=$('#actors');for(const a of [wat,hol]){if(!cur.includes(a))continue;const o=cur.filter(b=>b!==a&&b.y>a.y).sort((p,q)=>p.y-q.y)[0],ref=o?o.el:null;if(a.el.nextSibling!==ref)g.insertBefore(a.el,ref)}};
const talkTo=k=>{const n=NPC[k],sd=(n.x>1000||(hol.x<n.x&&n.x>180))?-1:1;n.hold=true;n.tx=null;walk(hol,n.x+sd*92,n.y+14,()=>{hol.dir=-sd;n.dir=sd;n.act=null;setTimeout(()=>talk(k),RM?0:260)})};
const lookAt=id=>{const [x,d]=STAND[id];walk(hol,x,618,()=>{hol.dir=d;hol.reach=1;act(hol,LOOKS[id]);setTimeout(()=>{hol.reach=0;show(id)},RM?0:850)})};
const leave=to=>{const r=EDGE[S.scr].r===to;walk(hol,r?1240:-40,Math.max(hol.y,640),()=>go(to))};
const enter=(to,from)=>{const right=to==='ask'||(to==='hall'&&from==='study'),e=right?1:-1,x=right?1250:-50;hol.x=x;hol.y=650;wat.x=x+e*110;wat.y=664;hol.dir=hol.fl=wat.dir=wat.fl=-e;hol.tx=wat.tx=null;hol.reach=0;for(const k in NPC)NPC[k].hold=false;walk(hol,right?1010:200,650)};
const bubble=(a,t)=>{const b=$('#bub');if(!b)return;b.textContent=t;b.hidden=false;a.say=lastT+Math.min(3600,t.length*70);bark={t:4.2,a};bubSay(a,t)};
const placeBub=a=>{const B=$('#bub');if(!B||!a)return;B.style.left=Math.max(14,Math.min(86,a.x/12))+'%';B.style.top=(a.by??(a.y-305*sc(a.y)))/7+'%'};
const tick=raw=>{if(held||reel?.fast){lag=raw-lastT;return requestAnimationFrame(tick)}const now=raw-lag,dt=DT=Math.min(.05,(now-lastT)/1000||0);lastT=now;ring();
 if(cur.length&&$('#actors')){const dl=$('#dlg').open;
  if(isRoom()&&!dl){
   const kx=(keys.r?1:0)-(keys.l?1:0),ky=(keys.d?1:0)-(keys.u?1:0);
   if(kx||ky){hol.act=null;hol.tx=null;hol.cb=null;hol.reach=0;hol.key=true;const n=Math.hypot(kx,ky);hol.x+=kx/n*hol.v*dt;hol.y=Math.min(690,hol.y+ky/n*hol.v*dt*.62);{const m=back(hol.x);if(hol.y<m)hol.y=hol.y<m-30&&kx?(hol.x-=kx/n*hol.v*dt,hol.y):m};if(kx)hol.dir=kx;
    const E=EDGE[S.scr];if(hol.x<16){if(E.l&&kx<0){go(E.l);return requestAnimationFrame(tick)}hol.x=16}if(hol.x>1184){if(E.r&&kx>0){go(E.r);return requestAnimationFrame(tick)}hol.x=1184}}
   const wx=hol.x-hol.dir*118,wy=Math.min(694,hol.y+12);if(Math.abs(hol.x-wat.x)>185||(hol.tx==null&&Math.abs(hol.x-wat.x)<62)){wat.tx=Math.max(50,Math.min(1150,wx));if(Math.abs(wat.tx-hol.x)<60)wat.tx=hol.x+hol.dir*118;wat.ty=wy}
   if(!RM)for(const k of here()){const n=NPC[k];if(n.hold||n.tx!=null||n.act||talking(n))continue;n.w=(n.w??Math.random()*3)-dt;if(n.w<0){n.w=1.5+Math.random()*4;n.tx=n.r[0]+Math.random()*(n.r[1]-n.r[0]);n.ty=n.y}}}
  const hx=hol.x;let rm=S.scr;for(const a of [...cur]){move(a,dt);if(S.scr!==rm)return requestAnimationFrame(tick)}for(const a of cur){if(isRoom()){a.look=a===hol||a===wat?null:hol.x;if(a!==hol||!dl)fidget(a,dt)}pose(a)}
  if(!isRoom()){const c=$('#cin')?.firstChild?$('#cin'):$('.stage'),fx=focus?.x??focus??600;if(c.scrollWidth>c.clientWidth+2){const t=fx/1200*c.scrollWidth-c.clientWidth/2;c.scrollLeft+=(t-c.scrollLeft)*Math.min(1,dt*4)}
   if(cur[0]?.glow){const n=$('#night');n?.setAttribute('cx',cur[0].x+50);n?.setAttribute('cy',430)}
   if(!$('#bub')?.hidden)placeBub(bark.a)}
  if(isRoom()){sortA();
   const st=$('.stage');if(st.scrollWidth>st.clientWidth&&Math.abs(hol.x-hx)>.1){const t=hol.x/1200*st.scrollWidth-st.clientWidth/2;st.scrollLeft+=(t-st.scrollLeft)*Math.min(1,dt*5)}
   let b=null,bd=80;const nr=(sel,d)=>{if(d<bd){bd=d;b=sel}};for(const id of IN[S.scr])if(id!=='crates'||S.act>2)nr(`[data-hs=${id}]`,Math.abs(STAND[id][0]-hol.x)+(hol.y>665?40:0));for(const k of here())nr(`[data-n=${k}]`,Math.abs(NPC[k].x-hol.x)-40);if(b!==near){near=b;$$('.near').forEach(e=>e.classList.remove('near'));if(b)$(b)?.classList.add('near');const u=$('#use');if(u)u.disabled=!b}
   if(!dl){bark.t-=dt;const B=$('#bub');if(bark.t<0){if(!B.hidden){B.hidden=true;bark={t:2+Math.random()*3}}else if(here().length&&(S.scr==='ask'||Math.random()<.5)){const k=here()[Math.random()*here().length|0];bubble(NPC[k],BARK[k][Math.random()*2|0])}else{bubble(wat,BARK[S.scr][Math.random()*BARK[S.scr].length|0]);bark.once=1}}
    if(!B.hidden&&bark.a){B.style.left=Math.max(10,Math.min(90,bark.a.x/12))+'%';B.style.top=(bark.a.y-(bark.a.nm?345:300))/7+'%'}}}
 }
 requestAnimationFrame(tick)};
const room=svg=>`<div class="stage"><div class="room">${svg}<div id="bub" aria-hidden="true" hidden></div></div></div><div class="ctl"><div class="pad" role="group" aria-label="Walk">${[['u','up','M12 5l8 12H4z'],['l','left','M5 12l12-8v16z'],['d','down','M12 19L4 7h16z'],['r','right','M19 12L7 4v16z']].map(([k,n,d])=>`<button data-k="${k}" aria-label="Walk ${n}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg></button>`).join('')}</div><button id="use" class="go" disabled>Examine or talk</button><p class="help">Walk with the arrow keys, WASD or the buttons. Go up to something and press E. You can also click a place, a thing or a person.</p></div>`;
