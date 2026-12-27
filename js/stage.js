/* Shared by the opening film and the replay: the hansom cab, and a small director that runs shots. */
/* The cab, drawn in the cover's own units: wheel at 232,614, ground at 664. The passengers sit in .ps-wat and .ps-hol. */
const rider=(k,x,y,z)=>`<g class="ps-${k}"><g transform="translate(${x} ${y}) scale(${z})"><path d="M-34 66q2-34 22-40h20q22 6 26 40z" fill="${LK[k].c}"/><path d="M-34 66q2-34 22-40h20q22 6 26 40z" fill="url(#fsh)"/><path d="M-3 26h14l-4 22-5 5-5-5z" fill="#eef0df"/><path d="M-8 12h17v16q-8 5-17 0z" fill="${LK[k].s}"/>${headArt(k)}</g></g>`;
const hansom=()=>`<path d="M286 566L400 536 486 540 486 547 400 545 290 576z" fill="#2b1813"/>
<g class="lg b"><path d="M452 556q12-4 22 2l-6 40-1 34 4 26h-12l-4-26-1-34z" fill="#0f0b09"/></g><g class="lg"><path d="M402 556q14-4 24 4l-8 36 0 36 4 26h-12l-5-26-3-34z" fill="#0f0b09"/></g>
<path d="M388 530c-18 4-24 30-20 66 10-12 14-32 22-46z" fill="#0b0807"/>
<path d="M384 542c2-24 26-30 50-24 18 4 34 0 46-10 12-12 16-28 26-40l4-14 8 11c10 6 20 20 26 32 1 8-6 11-13 8-8-1-14-4-20-5-2 14-6 28-10 44-2 18-12 30-26 36-22 6-50 6-68 0-14-6-25-18-23-38z" fill="#33211a"/><path d="M384 542c2-24 26-30 50-24 18 4 34 0 46-10-10 26-40 34-60 32-14 0-24 6-36 2z" fill="#fff" opacity=".09"/><path d="M386 556c18 22 70 26 112 6-2 12-10 20-22 26-22 6-50 6-68 0-12-6-20-16-22-32z" fill="#000" opacity=".3"/>
<path d="M508 454l-8 14c-8 14-14 30-26 40 14-2 24-12 30-24 4-10 6-18 12-22z" fill="#0b0807"/><circle cx="522" cy="480" r="2.200" fill="#f2e6c8"/><circle cx="522.500" cy="480" r="1.300" fill="#000"/><circle cx="539" cy="497" r="1.300" fill="#000"/>
<g fill="none" stroke="#6b3a1c" stroke-width="2.600"><path d="M514 466l10 36M526 474l-10 16M536 484l-10 18M484 506q12 20 14 54M430 518q6 36 0 70"/></g><g fill="#d9a94e"><circle cx="526" cy="500" r="2.200"/><circle cx="430" cy="534" r="2.400"/><circle cx="490" cy="528" r="2.400"/></g>
<g class="lg"><path d="M472 552q14-4 22 4l-6 40-2 36 5 26h-12l-5-26-2-34z" fill="#241712"/></g><g class="lg b"><path d="M388 552q18-6 28 4l-8 40 1 36 4 26h-12l-6-26-4-36z" fill="#241712"/></g>
<path d="M166 474h112q12 0 14 10l2 12H164z" fill="#0c1a16"/><path d="M168 494h26v84h-20q-8-30-6-84z" fill="#143a30"/>
<path d="M188 492h100l4 56h-104z" fill="#4a2a1c"/><path d="M188 492h100l4 56h-104z" fill="url(#cabin)"/><path d="M194 498v48M206 498v48M218 498v48" stroke="#2b1510" stroke-width="1.200" opacity=".6"/>
<g class="riders">${rider('wat',216,517,.66)}${rider('hol',252,516,.66)}</g>
<path d="M172 546h122l4 32q-8 8-20 8h-88q-16-2-18-40z" fill="#143a30"/><path d="M172 546h122l1 5H172z" fill="#d9a94e"/><path d="M184 556h54v20h-48zM246 556h44l2 20h-46z" fill="none" stroke="#2f6654" stroke-width="2"/>
<path d="M186 490v58M288 490l5 58" stroke="#0a1512" stroke-width="4.500"/><path d="M162 470h122q14 2 16 14h-138z" fill="#17443a"/><path d="M162 482h138v4H162z" fill="#d9a94e"/>
<path d="M290 584h34l4-8" fill="none" stroke="#0a1512" stroke-width="4"/>
<path d="M170 500l-24-30h-22v-7h30l24 32z" fill="#0a1512"/><path d="M128 464q-4-34 12-40h10q14 8 14 40z" fill="#26323a"/><path d="M132 440q-10 14-6 26l20 0q0-14-2-26z" fill="#17201f"/><path d="M146 438l24 14 4-5-20-20z" fill="#26323a"/><circle cx="172" cy="449" r="3.600" fill="#dcb78f"/><circle cx="146" cy="414" r="9" fill="#dcb78f"/><path d="M137 418q8 10 18 2l0 8h-14z" fill="#6b3a1c"/><circle cx="150" cy="413" r="1" fill="#000"/><path d="M132 406h28v3.500h-28zM136 388h19l1 18h-21z" fill="#0a0f0d"/><path d="M130 466h30l8 34h-9l-8-24h-20z" fill="#17201f"/>
<path d="M174 448q170-14 352 52" fill="none" stroke="#1a100b" stroke-width="1.800"/><path d="M172 447L226 386" stroke="#2b1813" stroke-width="2"/><path d="M226 386q30 6 40 40" fill="none" stroke="#2b1813" stroke-width="1"/>
<g class="whl"><circle cx="232" cy="614" r="47" fill="none" stroke="#7a2b22" stroke-width="5"/><circle cx="232" cy="614" r="50" fill="none" stroke="#0a0f0d" stroke-width="3.500"/><g stroke="#7a2b22" stroke-width="3">${[...Array(6)].map((_,i)=>`<path d="M232 567v94" transform="rotate(${i*30} 232 614)"/>`).join('')}</g><circle cx="232" cy="614" r="8" fill="#d9a94e"/></g>
<circle cx="304" cy="524" r="24" fill="#f4d06f" opacity=".25"/><path d="M298 514h12v18h-12z" fill="#fbe9a6" stroke="#0a1512" stroke-width="2.500"/><path d="M296 514l8-8 8 8z" fill="#0a1512"/>`;
document.body.insertAdjacentHTML('afterbegin','<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><radialGradient id="cabin" cx=".7" cy=".3" r=".9"><stop offset="0" stop-color="#ffdf94" stop-opacity=".8"/><stop offset="1" stop-color="#6a3a16" stop-opacity=".1"/></radialGradient></defs></svg>');
$('#cab').innerHTML=hansom();
const cabArt=(wat=0,hol=0)=>`<g class="cabw${wat?' w1':''}${hol?' h1':''}">${hansom()}</g>`;
const seat=(k,on)=>$('.cabw')?.classList.toggle(k==='hol'?'h1':'w1',on);

/* host: where the picture goes; cap: caption element; ok: false once the viewer has left; veil: the element that goes dark */
const director=({host,cap:C,ok,veil})=>{let told=Promise.resolve();
 const T=t=>new Promise((r,x)=>waits.push({at:lastT+t,f:()=>ok()?r():x('stop')})),cap=t=>{if(ok())C.textContent=t},
 /* caption, read by the narrator */
 nar=(t,k='wat')=>{cap(k==='wat'?t:`“${t}”`);told=reelSay([[k,t]])},hear=async(ms=0)=>{await Promise.all([told,T(ms)]);if(!ok())throw'stop'},
 dark=async(cut)=>{const v=$(veil);v.classList.toggle('cut',!!cut);v.classList.add('on');await T(cut?60:750)},light=()=>{const v=$(veil);v.classList.remove('cut','on')},
 go2=(a,x,y)=>new Promise((r,q)=>walk(a,x,y,()=>ok()?r():q('stop'))),
 speak=async(a,t,ms,who)=>{await hear();cap('');const b=$('#bub');b.textContent=t;b.hidden=false;a.say=lastT+ms;bark={a,t:99};placeBub(a);await Promise.all([T(ms),reelSay([[who||a.k,t]],ms)]);if(!ok())throw'stop';b.hidden=true;a.say=0},
 scene=(svg,c=[],o={})=>{if(host==='#cut')reelShot();$(host).innerHTML=`<div class="${host==='#cin'?'room':''}">${svg}<div id="bub" hidden></div></div>${host==='#cin'?'':'<div class="veil on"></div>'}`;cast=c;mount();for(const a of c)a.still=o.still};
 return{T,cap,nar,hear,dark,light,go2,speak,scene}};
const bg=p=>{p.catch(()=>{});return p};

/* inside the cab: two large figures side by side, the street sliding past */
const inside=()=>{const lamp=x=>`<g transform="translate(${x} 0)"><path d="M60 0h90v330H60zM210 70h120v260H210zM400 20h70v310h-70zM520 110h130v220H520z" fill="#1f4a3c"/><g fill="#e8c766"><path d="M80 120h22v40H80zM236 130h26v40h-26zM290 200h24v40h-24zM420 90h22v40h-22zM560 170h26v40h-26z"/></g><circle cx="370" cy="150" r="80" fill="#f4d06f" opacity=".2"/><path d="M366 170h8v170h-8z" fill="#071a15"/><circle cx="370" cy="156" r="14" fill="#fbe9a6"/></g>`,
 seatX=[...Array(13)].map((_,i)=>`<path d="M${i*100} 330q50 26 50 90t-50 90q-50-26-50-90t50-90z" fill="none" stroke="#2a0c12" stroke-width="3"/><circle cx="${i*100}" cy="330" r="5" fill="#d9a94e"/><circle cx="${i*100+50}" cy="420" r="5" fill="#d9a94e"/>`).join('');
 return `<svg viewBox="0 0 1200 700" aria-hidden="true"><defs><linearGradient id="ins" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0c2a23"/><stop offset="1" stop-color="#4c6b4f"/></linearGradient><linearGradient id="sweep"><stop offset="0" stop-color="#fbe9a6" stop-opacity="0"/><stop offset=".5" stop-color="#fbe9a6" stop-opacity=".3"/><stop offset="1" stop-color="#fbe9a6" stop-opacity="0"/></linearGradient><clipPath id="wins"><path d="M50 60h250v210H50zM470 60h260v190H470zM900 60h250v210H900z"/></clipPath></defs>
 <rect width="1200" height="700" fill="#24130f"/><g clip-path="url(#wins)"><rect width="1200" height="330" fill="url(#ins)"/><g class="by2" style="animation-duration:6s">${[0,600,1200,1800].map(lamp).join('')}</g>${rain('ri',.6)}</g>
 <g fill="none" stroke="#6b3a2a" stroke-width="12"><path d="M50 60h250v210H50zM470 60h260v190H470zM900 60h250v210H900z"/></g><g fill="none" stroke="#d9a94e" stroke-width="2"><path d="M40 50h270v230H40zM460 50h280v210H460zM890 50h270v230H890z"/></g>
 <path d="M0 300q600-40 1200 0v400H0z" fill="#5a1722"/>${seatX}<path d="M0 0h1200v30H0z" fill="#120a08"/>
 <g class="bob" style="animation-duration:.42s"><g transform="translate(180 128)"><svg width="440" height="572" viewBox="0 0 200 260" data-face="wat" id="inw">${FACE.wat}</svg></g></g><g class="bob" style="animation-duration:.5s"><g transform="translate(600 112)"><svg width="440" height="588" viewBox="0 0 200 260" data-face="hol" id="inh">${FACE.hol}</svg></g></g>
 <path d="M0 640q600-26 1200 0v60H0z" fill="#143a30"/><path d="M0 640q600-26 1200 0" fill="none" stroke="#d9a94e" stroke-width="6"/>
 <rect class="sweep" x="-500" width="420" height="700" fill="url(#sweep)" transform="skewX(-12)"/><rect width="1200" height="700" fill="url(#roomv)"/></svg>`};
