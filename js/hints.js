/* Watson's hints, in the order the case is usually solved. */
/* ---------- Watson's hints ---------- */
const hint=()=>{
 if(!has('hob'))return 'Hobbs found the body. Hear him first.';
 if(!S.seen.desk)return 'We have not been through the desk drawer. Harlow strikes me as a man who left notes.';
 if(!has('candle'))return 'A candle keeps time of its own. We need how much is left, when it was lit and how fast it burns. The butler knows one, and the box in the desk knows another.';
 if(!has('quill'))return 'Quill is a clockmaker. Nobody understands that stopped clock better.';
 if(!has('clock'))return 'Turn the minute hand of the mantel clock forwards to ten, and count the strokes carefully.';
 if(!has('letter'))return S.seen.fire&&Object.keys(S.frag).length===FR.length?'Look at the letters the fire left at each end of a missing word, then ask what Harlow would do with a ledger, and what he would want from a friend.':'Most of the letter in the fireplace is burnt, but the words were torn across. Begin with the greeting and the signature, then match the halves of broken words.';
 if(!has('ledger'))return S.seen.wall?'Each wall clock has a year. Oldest first, they would strike seven, four, one and two.':'The note says the number hangs on the wall. Look at the years and the hands of those four clocks.';
 for(const [k,t] of [['book','There is a visitors’ book in the hall. See who came and went.'],['pc','The constable watched the corner all night. His notebook is on the bench in the hall.'],['mud','The carpet by the garden window does not look clean.'],['coat','Julian’s coat is still in the hall, with something in the pocket.']])if(!S.seen[k==='mud'?'win':k])return t;
 if(!S.broken.jul1)return 'Julian says he was in bed after ten. That IOU says otherwise.';
 if(!S.broken.cla1)return 'The note in the ledger is signed C.W. Who in this house has those initials?';
 if(!S.broken.lei1)return 'The boy set out at 11:40, and Hampstead is forty minutes away. When does the book say Leighton arrived?';
 return 'Open the casebook and look down the half past ten column. Who is still in red? Then make your accusation.'};
const sayBar=t=>`<div id="say"><p><b>Watson: </b><span id="wt">${say||t}</span></p><button id="hint">Ask for a hint</button></div>`;
