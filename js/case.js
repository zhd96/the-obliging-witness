/* The story: evidence, suspects, testimony and lies. Edit the plot here. */
/* ---------- the case ---------- */
const EV={
clock:['The clock that struck eleven','The hands say 9:20, yet the clock was waiting to strike eleven. Ten had already struck and eleven had not, so someone turned the hands back afterwards.'],
candle:['Candle, 4½ inches left','A new eight-inch candle lit at seven, burning an inch an hour. Three and a half inches are gone, so it went out at about half past ten.'],
note:['Harlow’s note','“The number of the safe hangs on my wall. From the oldest to the youngest, hear how many times each would strike. On the hour, the hour. On the half, once.”'],
letter:['Burnt letter','Harlow to an “old friend”: £4,000 is missing from the hospital accounts. He gives the man one night, and will hand the ledger to the board at nine in the morning.'],
ledger:['Hospital fund ledger','Three payments without receipts, £4,000 in all, each approved by the treasurer, P.L. The note in the margin is signed C.W.'],
mud:['Mud by the garden window','Wet, muddy footprints just inside the French window, and a smell of carbolic disinfectant on the latch.'],
iou:['Club IOU','Julian Harlow owes £80, signed at his club at half past ten last night with the manager as witness.'],
book:['Visitors’ book','Dr Leighton left at 10:15 and returned, on foot, at 11:50. Quill left at 9:10.'],
pc:['Constable’s notebook','Rain began at 10:00 and stopped at 10:50. From 10:00 until midnight, not one cab passed the corner.'],
hob:['The butler’s account','The candle was lit at seven sharp. The body was found at 11:40, and only then was a boy sent to Hampstead for the doctor, forty minutes each way at least.'],
quill:['How a count wheel works','An old clock knows only how many times to strike next. It never looks at its hands. Force the hands backwards and chime and dial no longer agree.']};

const W={
hob:{n:'George Hobbs',f:'Hobbs',r:'Butler, thirty years in the house',gives:'hob',s:[
 'At seven sharp I lit a new candle for the master. Gaslight hurt his eyes, sir. He would have only candles in the study.',
 'From nine to ten Mr Julian, Miss Winter and Dr Leighton took coffee in the drawing room, and I waited on them throughout. Mr Quill had left at ten past nine.',
 'After ten, Cook and I polished silver downstairs until eleven. Miss Winter was at the piano from a quarter past ten, and she never once stopped.',
 'At eleven forty I took up his hot milk. The study was pitch dark, and the master was past help. I sent the boy to Hampstead for Dr Leighton at once. It is forty minutes each way at the very least.']},
jul:{n:'Julian Harlow',f:'Julian',r:'Nephew and heir',s:[
 'I was in the drawing room from nine to ten. Everybody saw me.',
 'After ten I went up to bed, and slept until Hobbs started shouting.',
 'Yes, Uncle talked of changing his will. But alive, he paid me an allowance. Dead, he brings every creditor in London to my door by morning.']},
cla:{n:'Clara Winter',f:'Miss Winter',r:'Private secretary',s:[
 'I was in the drawing room from nine to ten. Then I practised in the music room until eleven.',
 'I know nothing of Mr Harlow’s private accounts, and I have never seen any hospital ledger.',
 'He had something on his mind and hardly touched his dinner. When I asked, he said only, “It will all be clear in the morning.”']},
qui:{n:'Samuel Quill',f:'Quill',r:'Clockmaker, and Scotland Yard’s chief suspect',gives:'quill',s:[
 'I left at ten past nine and walked the Embankment alone for the better part of an hour. Nobody saw me. I know how that sounds.',
 'After that I sat in the Swan until they threw me out.',
 'We quarrelled yesterday, yes, over the price of a clock. You do not kill a friend of thirty years over that.',
 'That mantel clock has a count wheel. It knows only how many to strike next, and never looks at the hands. So you turn them forwards, and let it strike its way round. Every apprentice learns that on his first day.']},
lei:{n:'Percival Leighton',f:'Dr Leighton',r:'Family doctor and old friend',s:[
 'I was in the drawing room from nine to ten. At a quarter past I said good night and took a cab from the door home to Hampstead.',
 'I knew nothing until the boy knocked at my house. Then I came as fast as I could.',
 'In my judgement he died at about twenty past nine, exactly as the clock says.',
 'I examined the body and nothing else. I never went near the garden window.']}};

/* lies: witness + line number, evidence that breaks it, what comes out */
const LIE={
jul1:[['iou'],'“All right. I slipped out the back at ten and went to my club. I signed that IOU at half past, with the manager watching, and got home near half past eleven. Please don’t tell my creditors.”'],
cla1:[['ledger'],'“That is my handwriting. Three payments, three firms, and none of them exists. Mr Harlow made me swear to keep quiet. He said the man who signed was an old friend and deserved one night to own up.”'],
lei0:[['pc'],'“In that fog? What could a constable see? Perhaps I walked to the next corner before I found a cab.”'],
lei1:[['book','hob'],'“The boy left at 11:40,” you say. “You were here at 11:50, on foot. Your house is forty minutes away.” Leighton turns white. “I met him on the road.”'],
lei2:[['clock','candle','mud'],'“These estimates are never exact! An hour either way means nothing.” A moment ago it was “exactly as the clock says”.'],
lei3:[['mud'],'“Carbolic? Every house has disinfectant!” Not this one: they use soap. Only one man here has that smell on his hands.']};
const LIES=Object.keys(LIE);
