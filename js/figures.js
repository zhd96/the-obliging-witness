/* The people: looks, drawn figure, hand props and gestures. Feet at 0,0, facing right. */
document.body.insertAdjacentHTML('afterbegin',`<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<linearGradient id="fsh"><stop offset="0" stop-color="#000" stop-opacity=".46"/><stop offset=".42" stop-color="#000" stop-opacity=".12"/><stop offset=".74" stop-color="#fff" stop-opacity=".13"/><stop offset="1" stop-color="#000" stop-opacity=".14"/></linearGradient>
<linearGradient id="fsk"><stop offset="0" stop-color="#5a2410" stop-opacity=".5"/><stop offset=".5" stop-color="#5a2410" stop-opacity=".08"/><stop offset=".8" stop-color="#fff" stop-opacity=".16"/><stop offset="1" stop-color="#5a2410" stop-opacity=".1"/></linearGradient>
<radialGradient id="psk" cx=".38" cy=".34" r=".75"><stop offset="0" stop-color="#fff3df" stop-opacity=".42"/><stop offset=".45" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#53210f" stop-opacity=".55"/></radialGradient>
<linearGradient id="pcl" x1="0" y1="0" x2="1" y2=".3"><stop offset="0" stop-color="#fff" stop-opacity=".16"/><stop offset=".45" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".5"/></linearGradient>
<radialGradient id="blush"><stop offset="0" stop-color="#c2503f" stop-opacity=".4"/><stop offset="1" stop-color="#c2503f" stop-opacity="0"/></radialGradient>
<linearGradient id="gilt" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e9c777"/><stop offset=".35" stop-color="#a57b35"/><stop offset=".6" stop-color="#d9a94e"/><stop offset="1" stop-color="#6e4d1c"/></linearGradient>
<radialGradient id="canvas" cx=".4" cy=".34" r=".8"><stop offset="0" stop-color="#6d5a35"/><stop offset=".55" stop-color="#3b2f1c"/><stop offset="1" stop-color="#120d08"/></radialGradient>
<radialGradient id="varnish" cx=".42" cy=".36" r=".78"><stop offset=".35" stop-color="#d79a3a" stop-opacity=".07"/><stop offset="1" stop-color="#120a04" stop-opacity=".72"/></radialGradient>
<radialGradient id="roomv" cx=".5" cy=".45" r=".75"><stop offset=".5" stop-color="#04120e" stop-opacity="0"/><stop offset="1" stop-color="#04120e" stop-opacity=".4"/></radialGradient>
<pattern id="strokes" width="26" height="22" patternUnits="userSpaceOnUse" patternTransform="rotate(-28)"><path d="M1 4q7-3 13 0M12 10q6 2 13-1M3 16q8 3 12 0M17 19q4-2 8 0" fill="none" stroke="#ffe9bd" stroke-width="1.1" opacity=".16"/><path d="M4 7q6 2 11 0M15 14q5-2 10 1" fill="none" stroke="#1a0f06" stroke-width="1.2" opacity=".2"/></pattern>
<filter id="oil" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency=".09 .05" numOctaves="3" seed="4" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="5"/></filter>
<filter id="shadow" x="-.3" y="-.3" width="1.6" height="1.6" color-interpolation-filters="sRGB"><feColorMatrix values="0 0 0 0 .02 0 0 0 0 .05 0 0 0 0 .04 0 0 0 .86 0"/><feGaussianBlur stdDeviation="2.4"/></filter>
</defs></svg>`);

/* c coat, d back sleeve, l trousers, s skin, len/f coat length and flare, w extra girth, g glove, lp lapel, mo mouth place, idle: what they do when standing still */
const LK={
hol:{c:'#a88f62',d:'#7d6844',l:'#4a4636',s:'#ecc9a8',len:74,f:8,mo:[13,12],eye:'#6f7f86',idle:['think','think','behind'],
 over:'<path d="M-22-224q22-10 44 0 14 30 16 72-38 14-76 0 2-42 16-72z" fill="#bba274"/><path d="M-22-224q22-10 44 0 14 30 16 72-38 14-76 0 2-42 16-72z" fill="url(#fsh)"/><g stroke="#8f7850" stroke-width="1.3" fill="none" opacity=".85"><path d="M-2-228v84M14-226l6 78M-16-224q-6 34-8 74M-34-184q36 12 70 0M-37-164q38 12 74 0M-29-204q28 10 58 0"/></g><path d="M-38-152q38 14 76 0" fill="none" stroke="#6f5b39" stroke-width="2.4"/><path d="M0-226l16 0 1 14-10 9-7-10z" fill="#eef0df"/><path d="M5-222l9 0-1 12-5 5-4-6z" fill="#6c1a28"/>',
 head:'<path d="M-12-10h9v17l-5-2z" fill="#2b1813"/><path d="M-21-8q-3-27 20-27t22 24z" fill="#bba274"/><path d="M-21-8q-3-27 20-27-12 8-10 26z" fill="#8f7850"/><path d="M-20-20q20 6 40-2M-14-30q14 5 28-1M-2-35q-3 14 0 24M9-33q5 9 5 21" fill="none" stroke="#8f7850" stroke-width="1.1" opacity=".8"/><path d="M13-14q18-1 20 8-10 2-21-1zM-19-12q-13 3-15 11 10 0 17-4z" fill="#9b835a"/><path d="M12-8q10 3 21 2" fill="none" stroke="#5f4d2f" stroke-width="1.4"/><path d="M-6-36q5-6 10 0z" fill="#6c1a28"/>',nose:'M16-7q5 6 11 11.500-2 3.500-10 3z',ck:.1},
wat:{c:'#4a6d8c',d:'#33506a',l:'#26323a',s:'#e8bf9c',len:52,f:5,w:4,lp:'#3d5c78',mo:[12,16],eye:'#4c5b36',idle:['note','note','behind'],
 over:'<path d="M2-226l12 0 2 60-8 10-8-12z" fill="#eef0df"/><path d="M6-222h6l3 44-6 8-5-8z" fill="#8a2433"/><path d="M-1-168q10 8 22 1" fill="none" stroke="#d9a94e" stroke-width="1.8"/>',
 head:'<path d="M-19-8h10v15q-6 0-8-5z" fill="#6b3a1c"/><path d="M-20-12q0-24 20-24t21 24z" fill="#1d2b25"/><path d="M4-34q14 4 14 22h4q0-18-18-22z" fill="#fff" opacity=".1"/><path d="M-20-17h41v4h-41z" fill="#0c1512"/><path d="M-26-14q26 9 53 0l-1 5h-51z" fill="#121c18"/><path d="M2 11q3-6 10-5 6-2 11 5-6 3-10 0-6 4-11 0z" fill="#6b3a1c"/><path d="M4 10q4-2 8-2M14 8q4 0 7 2" stroke="#9a6236" fill="none"/>'},
hob:{c:'#1c2824',d:'#0f1815',l:'#1a2320',s:'#e2b99a',len:14,f:0,g:'#eef0df',lp:'#0b1210',mo:[12,13],eye:'#5d6f74',old:1,idle:['bow','cloth','behind'],
 over:'<path d="M2-226h12l3 70-9 14-8-14z" fill="#eef0df"/><path d="M0-168l18 0-3 20-7 8-7-8z" fill="#d9ddcb"/><path d="M2-222l7 4 7-4v9l-7-4-7 4z" fill="#fff"/><circle cx="8" cy="-196" r="1.5" fill="#8a8f80"/><circle cx="8" cy="-182" r="1.5" fill="#8a8f80"/>',tail:'<path d="M-24-150h24l-8 92q-9 3-15 0z" fill="#0b1210"/>',
 head:'<path d="M-15-8q-5 16 4 26 7-2 6-10-5-5-3-16z" fill="#cfd3c6"/><path d="M-18-6q-1-12 6-17-1 9-2 16z" fill="#cfd3c6"/><path d="M-13 0q0 8 3 14" stroke="#9fa598" fill="none"/>',brow:'#cfd3c6'},
jul:{c:'#6d2a4f',d:'#4d1a37',l:'#2b2430',s:'#ecc6a4',len:16,f:2,lp:'#4a1734',mo:[13,14],eye:'#5b4526',idle:['sip','watch','sip','hips'],
 over:'<path d="M2-226h12l2 60-8 12-8-12z" fill="#eef0df"/><path d="M1-196l15 0-1 34-7 10-7-11z" fill="#b48a3f"/><path d="M2-221l7 4 7-4v9l-7-4-7 4z" fill="#1d2b25"/><circle cx="-8" cy="-196" r="3.4" fill="#eef0df"/><path d="M-8-193v7" stroke="#4c6b52" stroke-width="1.6"/>',
 head:'<path d="M-20 0q-6-32 20-30 22-2 20 18-14-2-20-8-8 4-10 18z" fill="#4a2414"/><path d="M-14-20q12-12 30-4M-17-12q6-10 16-13" fill="none" stroke="#8a4f2e" stroke-width="1.5"/><path d="M5 10q4-4 8-2 4-2 8 2-4 1.500-8 0-4 2-8 0z" fill="#4a2414"/>',brow:'#4a2414'},
cla:{c:'#1f5a80',d:'#143f5c',l:'#143f5c',s:'#f0cdb0',skirt:1,mo:[12,13],lip:'#a83a42',eye:'#3f6b4a',lash:1,idle:['dab','wring','wring'],
 over:'<path d="M-5-232h17v15q-8 5-17 0z" fill="#eef0df"/><path d="M-5-227q8 4 17 0M-5-222q8 4 17 0" fill="none" stroke="#bcc3ae"/><path d="M-8-216q14 12 24-2l-2 24q-10 8-20 0z" fill="#eef0df" opacity=".9"/><circle cx="5" cy="-214" r="4" fill="#8a2433" stroke="#d9a94e"/><g fill="#d9a94e"><circle cx="7" cy="-184" r="1.6"/><circle cx="7" cy="-172" r="1.6"/><circle cx="7" cy="-160" r="1.6"/><circle cx="7" cy="-148" r="1.6"/></g>',
 head:'<path d="M-22 4q-6-36 20-36 22 0 22 20-16-2-26-6-2 16-8 24-5 1-8-2z" fill="#a0592b"/><ellipse cx="-6" cy="-36" rx="14" ry="11" fill="#a0592b"/><path d="M-18-36q10-12 22-4M-18-4q0-20 14-24M-13 2q-2-16 6-22M-2-26q12-1 19 8" fill="none" stroke="#d08a52" stroke-width="1.4"/><path d="M-12 8q-3 8 1 13" fill="none" stroke="#a0592b" stroke-width="1.6"/><circle cx="-9" cy="9" r="1.7" fill="#eef0df"/>',brow:'#6b3a1c'},
qui:{c:'#8a7432',d:'#665523',l:'#4a3f2a',s:'#e6c0a0',len:22,f:3,cuff:1,lp:'#6d5b26',mo:[13,16],eye:'#4a6a7c',old:1,idle:['rattle','slump','slump'],
 over:'<path d="M2-226h12l2 50-8 10-8-10z" fill="#d6dcc6"/><path d="M0-200h17l0 46-9 8-9-9z" fill="#4a3f1d"/><path d="M-6-160q12 12 26 0" fill="none" stroke="#d9a94e" stroke-width="2"/><path d="M-20-164h12v11h-12z" fill="#75622a" stroke="#54461c"/>',
 head:'<path d="M-18 12q-14-4-9-18-4-14 9-18 6-14 20-9 14-6 20 6 6 8-4 11-14-4-22-2-6 10-6 24z" fill="#eef0df"/><path d="M-22-4q2-14 12-18M-18 6q-2-14 6-20M-4-28q10-6 18 1" fill="none" stroke="#b5bbaa" stroke-width="1.4"/><g fill="#dfeee8" fill-opacity=".25" stroke="#d9a94e" stroke-width="1.8"><circle cx="6" cy="-3" r="6"/><circle cx="17" cy="-3" r="5"/></g><path d="M0-3h-10" stroke="#d9a94e" stroke-width="1.4"/><path d="M2 11q4-6 10-4 6-2 11 4-5 3-11 1-5 3-10-1z" fill="#eef0df"/>',brow:'#cfd3c6'},
les:{c:'#7a6a55',d:'#5a4d3c',l:'#2c2a26',s:'#dcb78f',len:44,f:4,lp:'#655744',mo:[13,14],eye:'#3a2c1c',idle:['hips','watch'],
 over:'<path d="M2-226h12l2 54-8 12-8-12z" fill="#eef0df"/><path d="M6-222h6l2 40-5 8-5-8z" fill="#33262a"/>',nose:'M16-5q5 5 10 8.500-3 3-9 2z',
 head:'<path d="M-19-6h10v18q-5-1-7-5z" fill="#33261c"/><path d="M-20-13q0-21 20-21t21 21z" fill="#4a3a2c"/><path d="M-20-18q20 5 41 0v5h-41z" fill="#221910"/><path d="M-25-15q25 8 51 0v5h-51z" fill="#33261c"/><path d="M5 9q4-4 8-2 4-2 7 2-3 2-7 0-4 2-8 0z" fill="#33261c"/>',brow:'#33261c'},
con:{c:'#1f3350',d:'#142339',l:'#142339',s:'#e8bf9c',len:26,f:2,w:5,mo:[12,16],eye:'#3a5670',idle:['behind'],
 over:'<path d="M-24-146h54v9h-54z" fill="#0a1512"/><path d="M1-146h9v9h-9z" fill="#d6dcc6"/><g fill="#d6dcc6"><circle cx="9" cy="-208" r="2.6"/><circle cx="10" cy="-194" r="2.600"/><circle cx="10.500" cy="-180" r="2.600"/><circle cx="11" cy="-166" r="2.600"/></g><path d="M-6-222h20v7h-20z" fill="#142339"/>',
 head:'<path d="M-19-10q-2-34 20-38 22 4 20 38z" fill="#14231f"/><path d="M4-46q14 8 13 34" fill="none" stroke="#fff" stroke-width="3" opacity=".1"/><path d="M-22-12h47v6h-47z" fill="#0a1512"/><path d="M8-32l3 5 5 1-4 4 1 6-5-3-5 3 1-6-4-4 6-1z" fill="#d6dcc6"/><path d="M-12-6q0 32 16 32" fill="none" stroke="#0a1512" stroke-width="2.200"/><path d="M2 11q4-6 10-4 6-2 11 4-5 3-11 1-5 3-10-1z" fill="#8a4a22"/>',brow:'#8a4a22'},
lei:{c:'#39415a',d:'#272d40',l:'#22262f',s:'#e6bd9e',len:58,f:4,lp:'#2c3347',mo:[13,13],mz:1,eye:'#55656d',old:1,idle:['beard','watch','behind'],
 over:'<path d="M2-226h12l2 56-8 12-8-12z" fill="#eef0df"/><path d="M6-222h6l2 40-5 8-5-8z" fill="#1f5a49"/><circle cx="9" cy="-208" r="1.800" fill="#d9a94e"/><path d="M14-190q8 14-2 26" fill="none" stroke="#d9a94e" stroke-width="1.200"/>',
 head:'<path d="M-20 0q-4-30 20-30 22 0 20 18-14-4-20-6-8 6-10 18z" fill="#5d6660"/><path d="M-15-14q10-14 28-9M-17-6q3-10 11-14" fill="none" stroke="#a9b1a8" stroke-width="1.500"/><path d="M-10 4q6 6 12 4 8-4 19 1 2 22-13 25-16-4-18-30z" fill="#5d6660"/><path d="M-4 14q4 12 11 17M4 17q2 9 5 14M16 17q-1 8-5 13" fill="none" stroke="#8d968d" stroke-width="1.300"/><circle cx="16" cy="-3" r="6" fill="#dfeee8" fill-opacity=".2" stroke="#d9a94e" stroke-width="1.800"/>',brow:'#434b46'}};

/* things held in the front hand; drawn along the forearm, hand at 0,50 */
const PROP={
mag:'<path d="M-2 50h4v18h-4z" fill="#3a1a16"/><circle cy="80" r="12" fill="#dff0e8" fill-opacity=".4" stroke="#d9a94e" stroke-width="3"/><path d="M-6 74q4-5 9-4" fill="none" stroke="#fff" stroke-width="1.500"/>',
pipe:'<g transform="translate(2 50) rotate(150)"><path d="M0 0q12-2 18-12" fill="none" stroke="#2b1813" stroke-width="3"/><path d="M-9-9h11l-1 13q-5 3-9 0z" fill="#5a2415"/><path d="M-9-9h11v2.500h-11z" fill="#2b1813"/></g>',
pencil:'<path d="M-6 62l10-20" stroke="#d9a94e" stroke-width="2.500"/>',
hank:'<path d="M-9 50q9-8 18 0l3 14q-6-3-9 4-5-6-10 1-4-6-6-5z" fill="#fbfbf2"/><path d="M-3 52l-2 12M4 52l1 12" stroke="#c9cfbe"/>',
glass:'<g transform="translate(3 50) rotate(92)"><path d="M-7-13h14l-2 17h-10z" fill="#dff0e8" fill-opacity=".45" stroke="#eef6f0"/><path d="M-6-5h12l-1 9h-10z" fill="#c67a2c"/></g>',
watch:'<circle cx="2" cy="60" r="7.500" fill="#d9a94e"/><circle cx="2" cy="60" r="5.500" fill="#eef0df"/><path d="M2 60v-4M2 60h3" stroke="#1d2b25" stroke-width="1.200"/>',
cloth:'<path d="M-6 48h13l3 24q-7 5-14 1z" fill="#fbfbf2"/><path d="M0 50l1 22" stroke="#c9cfbe"/>',
poker:'<g transform="translate(0 50) rotate(-62)"><path d="M-2-12h4V88h-4z" fill="#4c524d"/><path d="M2 82h13v5h-13z" fill="#4c524d"/><circle cy="-14" r="5.500" fill="#d9a94e"/></g>',
paper:'<path d="M-10 48l20-3 4 26-21 4z" fill="#eef0df"/><path d="M-6 54l15-2M-5 60l15-2M-4 66l12-2" stroke="#6d7d72"/>',
pen:'<path d="M-4 64l12-24" stroke="#eef0df" stroke-width="3"/><path d="M-4 64l3-6" stroke="#1d2b25" stroke-width="2"/>',
match:'<path d="M0 50l5 17" stroke="#d6b98a" stroke-width="2.200"/><circle cx="6" cy="72" r="15" fill="#f4d06f" opacity=".28"/><path class="flame" d="M6 62q8 10 0 17-8-8 0-17z" fill="#fbe9a6"/>'};
const HOLD={hol:['mag','pipe'],wat:['pencil'],hob:['cloth'],jul:['glass','watch'],cla:['hank','paper'],qui:['cloth','poker'],les:['watch'],lei:['watch','poker','paper','match','cloth','pen']};

/* a drawn shape with light and shade laid over it */
const S2=(d,c,g='fsh')=>`<path d="${d}" fill="${c}"/><path d="${d}" fill="url(#${g})"/>`;
const limb=(j,x,y,a,b)=>`<g transform="translate(${x} ${y})"><g data-j="${j}">${a}<g transform="translate(0 ${j[0]==='a'?46:64})"><g data-j="${j}k">${b}</g></g></g></g>`;
const headArt=k=>{const L=LK[k],[mx,my]=L.mo,br=L.brow||'#2b1813',mouth=`<g transform="translate(${mx} ${my})"><path d="M-5.500-.5q5.500 2 9-.6" fill="none" stroke="${L.lip||'#7a3b30'}" stroke-width="${L.lip?2.4:1.8}" stroke-linecap="round"/><ellipse data-j="mo" cx="-.5" rx="3.800" ry="3.400" fill="#3a1216" transform="scale(1 0)"/></g>`,
 sk='M-18-7C-19-22-9-26 1-26 13-26 19-17 19-7 20 1 19 7 17 13 14 21 8 26 3 25-5 25-13 19-16 9-18 3-18-2-18-7z';
 return `<path d="M-12-3q-6-3-6 4t7 7z" fill="${L.s}"/>${S2(L.nose||'M16-3q4 5 8 7.500-3 3-8 2z',L.s,'fsk')}${S2(sk,L.s,'fsk')}<circle cx="13" cy="7" r="7" fill="url(#blush)" opacity="${L.ck??.7}"/>${L.old?'<path d="M-3-1q-3 1-4 3M3-16q6-2 12 0M4-12.500q5-1.500 10 0M4 6q-1 4 1 7" fill="none" stroke="#6b3420" stroke-width=".9" opacity=".6"/>':''}
 <path d="M16 6.500q-3 1.500-5-.5" fill="none" stroke="#6b3420" stroke-width="1.100" opacity=".7"/>
 <g class="ey"><ellipse cx="6" cy="-3" rx="3.900" ry="2.700" fill="#fbf7ea"/><ellipse cx="15.500" cy="-3" rx="3" ry="2.500" fill="#fbf7ea"/><g data-j="ir"><circle cx="6.800" cy="-3" r="2" fill="${L.eye}"/><circle cx="16" cy="-3" r="1.800" fill="${L.eye}"/><circle cx="7" cy="-3" r="1" fill="#120c0a"/><circle cx="16.200" cy="-3" r=".9" fill="#120c0a"/></g><path d="M1.800-3.500q4-3.500 8.400-.5M12.300-3.800q3-3 6.400-.3" fill="none" stroke="#1d120d" stroke-width="${L.lash?1.900:1.300}"/></g>
 <g data-j="bw" stroke="${br}" stroke-width="2.200" fill="none" stroke-linecap="round"><path d="M1.500-9.500q4-2.500 8.500-.8"/><path d="M13-10.200q3.500-1.500 6.500.7"/></g>${L.mz?'':mouth}${L.head}${L.mz?mouth:''}`};
const figure=(k,prop='')=>{const L=LK[k],
 leg=(j,x,c)=>limb(j,x,-130,S2('M-11-6q11-5 21 0 1 40-3 73-7 4-14 0-5-34-4-73z',c),S2('M-7.500-4q7-4 14.500 0l-2 60h-11z',c)+`<path d="M2 0l-1 54" stroke="#fff" opacity=".1"/><path d="M-7 54h12q4 4 12 6 7 2 7 8h-31z" fill="#17100d"/><path d="M-7 66h31v2.500h-31z" fill="#000"/><path d="M9 60q7 1 11 4" stroke="#fff" stroke-width="1.500" opacity=".28" fill="none"/>`),
 hand=`<path d="M-5.500 41q5.500-2 11 0l1 9q1 6-1.500 10-4 3-7.500 1-4-8-3-20z" fill="${L.g||L.s}"/><path d="M4.500 43q6 4 4 12-3 1-4-2z" fill="${L.g||L.s}"/><path d="M-1 53v7M2.500 53v6" stroke="#5a2410" stroke-width=".8" opacity=".45"/>`,
 arm=(j,x,c)=>limb(j,x,-210,(L.skirt?S2('M-12-6q12-12 24-1 7 20-3 36-9 5-17 0-10-16-4-35z',c)+S2('M-7 26h13l-1 24h-11z',c):S2('M-9-4q9-9 18 0 1 28-2 53-7 4-14 0-3-26-2-53z',c)),S2('M-7-4q7-4 14 0l-1.500 41h-11z',c)+`<path d="M-6 36h12v5.500h-12z" fill="#eef0df"/><g data-j="${j}h">${hand}</g>${j==='af'?prop+(HOLD[k]||[]).map(p=>`<g data-p="${p}" display="none">${PROP[p]}</g>`).join(''):k==='wat'?'<g data-p="pencil" display="none"><path d="M-12 44l22-6 7 24-22 6z" fill="#3a1a16"/><path d="M-9 45l18-5 5 20-18 5z" fill="#eef0df"/></g>':''}${L.cuff?'<path d="M-8 37h16v6h-16z" fill="#c3ccc6" stroke="#7d8a84"/>'+(j==='af'?'<path d="M-6 42q-9 5-13 1" fill="none" stroke="#c3ccc6" stroke-width="2.600" stroke-dasharray="4 2"/>':''):''}`),
 w=25+(L.w||0),f=L.f||0,n=L.len||0,cut=`M-20-222q20-9 40 0 9 30 ${w-20} 90l${f} ${n}q${-(w+f)} 7 ${-2*(w+f)} 0l${f} ${-n}q0-60 ${w-20}-90z`;
 const body=L.skirt?S2('M-17-142q17 5 34 0 6 60 36 135-53 13-106 0 28-74 36-135z',L.c)+'<path d="M-10-136q-6 66-26 128M-1-136q0 66-6 130M8-136q6 66 18 128M14-138q10 60 30 124" fill="none" stroke="#0c2a40" stroke-width="2" opacity=".6"/><path d="M-50-18q50 13 100 0" fill="none" stroke="#8fb3c6" stroke-width="2" opacity=".5"/>'.replace('<path','<path data-j="sk"')+S2('M-19-222q19-9 38 0 3 34-3 82-16 6-32 0-6-46-3-82z',L.c)+'<path d="M-17-145q17 6 34 0v7q-17 6-34 0z" fill="#8a2433"/>'
 :S2(cut,L.c)+`<path d="M12-160L${15+f} ${-131+n}" stroke="#000" stroke-width="1.600" opacity=".4"/><path d="M-12-168q-6 26-6 ${34+n*.8}M-4-140q-3 12-4 ${n}" fill="none" stroke="#000" stroke-width="1.800" opacity=".18"/>${n>30?`<path d="M-16-130h13v5h-13z" fill="#000" opacity=".28"/>`:''}<circle cx="15" cy="-146" r="1.900" fill="#1a120c" opacity=".7"/>`,
 lap=L.lp?`<path d="M2-227l-9 7 5 14-4 3 12 44 2-12-7-40zM14-227l6 7-1 14 2 3-10 44 3-46z" fill="${L.lp}"/>`:'';
 return `<ellipse rx="46" ry="8" fill="#000" opacity=".34"/><g data-j="bd"><g data-j="t1">${L.tail||''}${arm('ab',-4,L.d)}</g>${L.skirt?'<path d="M-6-8h16q8 2 10 7h-26z" fill="#17100d"/>':leg('lb',-5,L.l)+leg('lf',5,L.l)}<g data-j="t2">${body}
 <path d="M-7-238h17v16q-9 6-17 0z" fill="${L.s}"/><path d="M-7-232h17v7q-9 5-17 0z" fill="#5a2410" opacity=".35"/>${k==='hol'?arm('af',4,L.c)+L.over:L.over+lap+arm('af',0,L.c)}
 <g transform="translate(4 -246) scale(.95)"><g data-j="hd">${headArt(k)}</g></g></g></g>`};

/* gestures. f and b are where the front and back hands go; hd head tilt, ln lean, cr crouch, bw brows, p prop */
const sn=Math.sin,DEG=180/Math.PI;
const ACT={
talk:(t,a)=>({f:[42+9*sn(t*2.1+a.x),-178+12*sn(t*3.1)],hd:3*sn(t*2.7),bw:-1.5*Math.abs(sn(t*1.9)),ln:1.5*sn(t*1.4)}),
think:t=>({f:[20,-221+sn(t)],b:[24,-178],hd:6,bw:1,p:'pipe'}),
peer:t=>({f:[48+4*sn(t*1.8),-190],b:[-14,-152],hd:9,ln:17,p:'mag',bw:1.5}),
kneel:t=>({f:[48+5*sn(t*1.8),-168],b:[30,-146],hd:12,ln:18,cr:46,p:'mag',bw:1.5}),
touch:()=>({f:[78,-214],hd:0,ln:6}),
point:()=>({f:[92,-218],hd:-2,ln:5,bw:1.5}),
behind:()=>({f:[-13,-150],b:[-17,-150],hd:-2}),
hips:t=>({f:[6,-146],b:[-8,-146],hd:3*sn(t*.9),ln:-2}),
note:t=>({b:[34,-172],f:[36+4*sn(t*7),-184+2*sn(t*11)],hd:12,p:'pencil'}),
bow:t=>{const q=Math.sin(Math.min(1,t/3.4)*Math.PI);return{f:[14,-168],b:[-14,-148],ln:20*q,hd:8*q}},
cloth:t=>({f:[34+8*sn(t*6),-170],b:[36,-166],hd:9,p:'cloth'}),
dab:t=>({f:[21,-240+3*sn(t*5)],b:[12,-172],hd:10,bw:-2.5,p:'hank'}),
wring:t=>({f:[27+2*sn(t*4),-170],b:[25-2*sn(t*4),-168],hd:7,bw:-2}),
sip:t=>{const q=Math.max(0,sn(t*1.5));return{f:[34-13*q,-178-48*q],hd:-9*q*q+2,p:'glass'}},
watch:t=>({f:[30,-182],hd:12,p:'watch',bw:1}),
rattle:t=>({f:[30,-176-10*Math.abs(sn(t*4))],b:[25,-174-10*Math.abs(sn(t*4))],hd:4,bw:-2}),
slump:t=>({f:[26,-156],b:[22,-154],hd:15+sn(t),ln:6,bw:-2.5}),
beard:t=>({f:[20,-216+4*sn(t*2.4)],b:[14,-168],hd:3,bw:.8}),
shock:t=>({f:[34,-204],b:[22,-196],hd:-9,ln:-9,bw:-4}),
sag:()=>({f:[10,-140],b:[2,-140],hd:18,ln:9,bw:-2}),
hush:()=>({f:[24,-224],hd:4,ln:4}),
creep:t=>({f:[40,-176],b:[24,-176],ln:12,hd:-4,bw:1.5}),
grip:()=>({f:[30,-150],b:[-8,-146],ln:6,hd:4,bw:2,p:'poker'}),
raise:t=>({f:[8,-292+sn(t*9)],b:[34,-190],ln:-7,hd:6,bw:2.5,p:'poker'}),
strike:()=>({f:[84,-186],b:[10,-160],ln:18,p:'poker'}),
pen:t=>({f:[46+7*sn(t*2.2),-160+1.500*sn(t*13)],b:[34,-152],hd:13,ln:7,p:'pen'}),
show:t=>({f:[60,-190+2*sn(t*2)],b:[18,-168],hd:5,bw:-2,ln:4,p:'paper'}),
wipe:t=>({f:[40+9*sn(t*7),-172],b:[44,-164],hd:12,p:'cloth',bw:1}),
burn:()=>({f:[62,-172],b:[26,-150],cr:46,ln:16,hd:8,p:'paper'}),
light:()=>({f:[62,-222],b:[20,-176],ln:6,hd:2,p:'match',bw:1})};
const LOOKS={crates:'think',desk:'peer',wall:'think',win:'kneel',candle:'peer',clock:'touch',fire:'kneel',safe:'kneel',coat:'touch',book:'peer',pc:'peer',him:'think',her:'think'};
