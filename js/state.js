/* Shared helpers, saved progress and settings. Loaded first. */
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
/* act: 1 the clock accuses, 2 the old friend, 3 the missing ten. mid: the false ending is playing. gave: asked to see the ending unsolved.
   th: the one theory on trial in the casebook. k its name, x the statements it strikes out. hl: how far each hint has gone */
const KEY='holmes-920-v1',fresh=()=>({v:1,scr:'cover',who:null,seen:{},ev:[],solved:{},broken:{},hints:0,miss:0,strips:[3,0,5,2,4,1],dial:[0,0,0,0],claim:{},end:false,frag:{},gaps:{},act:1,mid:false,gave:false,th:{k:'',x:{}},hl:{},sv:{}});
let S=fresh(),sound=true,open=null,say='';
/* A save from before the new story has no act. What was found by hand still holds; what was concluded does not. */
const revive=o=>{const s={...fresh(),...o};if(o.act)return s;
 return{...s,seen:Object.fromEntries(Object.entries(s.seen).filter(([k])=>!k.startsWith('w_')&&k!=='clock')),ev:s.ev.filter(e=>['candle','note','letter','ledger','mud','iou','book','pc'].includes(e)),solved:{...s.solved,clock:0},broken:{},claim:{},end:false}};
