/* Shared helpers, saved progress and settings. Loaded first. */
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const KEY='holmes-920-v1',fresh=()=>({v:1,scr:'cover',who:null,seen:{},ev:[],solved:{},broken:{},hints:0,miss:0,strips:[3,0,5,2,4,1],dial:[0,0,0,0],claim:{},end:false,frag:{},gaps:{}});
let S=fresh(),sound=true,open=null,say='';
