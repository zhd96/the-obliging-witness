/* Toasts, evidence helper and every sound (Web Audio, no files). */
/* ---------- helpers ---------- */
const has=e=>S.ev.includes(e);
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(S))}catch{}};
let tt;const toast=t=>{const e=$('#toast');e.textContent=t;e.hidden=false;clearTimeout(tt);tt=setTimeout(()=>e.hidden=true,3200)};
const add=e=>{if(!has(e)){S.ev.push(e);toast('In your casebook: '+EV[e][0])}};
let ac;const bell=()=>{if(!sound)return;try{ac??=new AudioContext();ac.resume();const t=ac.currentTime;[[392,.3],[784,.14],[1100,.08],[1660,.04]].forEach(([f,g])=>{const o=ac.createOscillator(),v=ac.createGain();o.frequency.value=f;v.gain.setValueAtTime(g,t);v.gain.exponentialRampToValueAtTime(.0008,t+1.5);o.connect(v).connect(ac.destination);o.start(t);o.stop(t+1.6)})}catch{}};

const crash=()=>{if(!sound||!ac)return;try{const n=ac.sampleRate*.5,b=ac.createBuffer(1,n,ac.sampleRate),d=b.getChannelData(0);for(let i=0;i<n;i++)d[i]=(Math.random()*2-1)*Math.exp(-i/n*9);const o=ac.createBufferSource(),f=ac.createBiquadFilter(),v=ac.createGain();o.buffer=b;f.type='highpass';f.frequency.value=2600;v.gain.value=.22;o.connect(f).connect(v).connect(ac.destination);o.start()}catch{}};
const tap=()=>{if(!sound||!ac)return;try{const t=ac.currentTime,o=ac.createOscillator(),v=ac.createGain();o.type='triangle';o.frequency.setValueAtTime(120+Math.random()*30,t);o.frequency.exponentialRampToValueAtTime(50,t+.06);v.gain.setValueAtTime(.09,t);v.gain.exponentialRampToValueAtTime(.0008,t+.08);o.connect(v).connect(ac.destination);o.start(t);o.stop(t+.09)}catch{}};
