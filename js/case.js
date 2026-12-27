/* The story: evidence, suspects, testimony and what breaks it. Edit the plot here. Notes state facts only, never what they mean. */
/* ---------- the case ---------- */
const EV={
told:['What Quill was told','Lestrade told Quill one thing: the clock stopped at twenty past nine. “Not a word more.”'],
lay:['How the clock lay','On her left side, on a polishing cloth folded in four. One corner is turned in to make a small triangle, with a little round dent in it. The glass is broken just where the hands are, and there are drops of candle wax about the face.'],
quill:['How a count wheel works','Quill: every hour a notched wheel goes on by one, whatever the hands say. She struck nine, so with the hands at ten she ought to strike ten. “And stand her up first. She won’t strike properly lying down.”'],
clock:['What the clock struck','With her hands brought on to ten, she struck eleven.'],
hob:['The butler’s times','Candle lit at seven sharp. Coffee at nine, as the study clock struck. Body found at 11:40, and only then was a boy sent to Hampstead for the doctor, forty minutes away.'],
candle:['Candle, 4½ inches left','An eight-inch candle, lit at seven, burning an inch an hour. A draught put it out at about half past ten, and threw the wax towards the fireplace.'],
note:['Harlow’s note','“The number of the safe hangs on my wall. From the oldest to the youngest, hear how many times each would strike. On the hour, the hour. On the half, once.”'],
pym:['Harlow’s diary','“Friday, 9. Pym of Bond Street, for the clock.”'],
letter:['Burnt letter','Harlow to an “old friend”: £4,000 is missing from the hospital accounts. He gives the man one night to confess.'],
ledger:['Hospital fund ledger','Three payments without receipts, £4,000 in all, each approved by the treasurer, P.L. The note in the margin is signed C.W.'],
notes:['Harlow’s notes on his clocks','“If she strikes wrong, lift the little lever and let her run a count without her hands, until she comes right. S.Q. taught me.”'],
mud:['Mud by the garden window','Wet, muddy footprints just inside the French window, and a smell of carbolic disinfectant on the latch.'],
coat:['Julian’s coat','The hem is damp and the shoulders have been rubbed down with a cloth.'],
iou:['Club IOU','Julian Harlow owes £80, signed at his club at half past ten last night with the manager as witness.'],
book:['Visitors’ book','Leighton in at 7:05, Quill at 7:20. Quill out at 9:10, Leighton at 10:15. Leighton in again at 11:50, on foot. Each guest writes his own time.'],
pc:['Constable’s notebook','“10.00 by St Anne’s. Rain.” It stopped at 10:50. From ten until midnight, not one cab passed the corner. The Swan: Quill came in dry at 9:55 and stayed until 11:30.'],
silence:['Ten o’clock','Miss Winter heard the first drops of rain at ten exactly, in a silent room. She did not hear the study clock. Nor did Hobbs.'],
wax:['Wax on the broken glass','The wax lies on top of the cracks, and one drop went through the hole and fell on the dial. It was thrown there when the candle went out.'],
graver:['The chipped sevens','1712, 1745 and 1790, on the wall clocks, and “S. Quill, 1887”, inside the mantel clock. Every seven has a rising bar, with the same nick in it.'],
crates:['Quill’s list','“To collect before nine: the mantel clock, and 1712, 1745, 1790.” The clock of 1688 is not on it.'],
slip:['“Stand her up first”','Quill told us to stand the clock up. Nobody had told him that she was lying down.']};

const NM={hol:'Holmes',wat:'Watson',les:'Lestrade',hob:'Hobbs',jul:'Julian',cla:'Miss Winter',qui:'Quill',lei:'Dr Leighton',har:'Harlow',con:'Constable'};
const SUS=['hob','jul','cla','qui','lei'];
/* Testimony. A line may be [words, first act, last act]. Its number is its name in LIE, so add new lines at the end. */
const W={
hob:{n:'George Hobbs',f:'Hobbs',r:'Butler, thirty years in the house',gives:'hob',s:[
 'At seven sharp I lit a new candle for the master. Gaslight hurt his eyes, sir. He would have only candles in the study.',
 'We all heard her strike nine as I brought the coffee. Mr Julian, Miss Winter and Dr Leighton sat there until ten, and I waited on them throughout. Mr Quill went out by the front door at ten past nine.',
 'The master would have one voice in the house, sir, and that was the study clock. The one in the hall is dumb. He had the bell taken out. But the study clock… you may hear her in the coal cellar. One stops noticing. That is the trouble with her.',
 'After ten, Cook and I polished silver downstairs until eleven. Miss Winter was at the piano from a quarter past ten, and she never once stopped.',
 'Mr Julian went up at ten, sir. As far as I am concerned.',
 'At eleven forty I took up the master’s hot milk. The study was pitch dark, and he was past help. I sent the boy to Hampstead for Dr Leighton at once. It is forty minutes at the very least.',
 ['Mr Quill is taking the clocks away to be cleaned. He has left one, sir. The oldest. He says that one keeps good time.',3]]},
jul:{n:'Julian Harlow',f:'Julian',r:'Nephew and heir',s:[
 'I was in the drawing room from nine to ten. By my watch. I had been looking at it for an hour.',
 'Then I went to bed. Is that a crime?',
 'Yes, Uncle talked of changing his will. But alive, he paid me an allowance. Dead, he brings every creditor in London to my door by morning.']},
cla:{n:'Clara Winter',f:'Miss Winter',r:'Private secretary',s:[
 'We heard her strike nine as Hobbs brought the coffee. We were all four together until ten. Then the party broke up.',
 'Nothing disturbed us. Nobody was speaking by then. At ten it was so quiet, I heard the first drops of rain on the window. I sat on alone for a quarter of an hour, and then I played until eleven.',
 'I know nothing of Mr Harlow’s private accounts, and I have never seen any hospital ledger.',
 'He had something on his mind, and hardly touched his dinner. When I asked, he said only, “It will all be put right in the morning.”']},
qui:{n:'Samuel Quill',f:'Quill',r:'Clockmaker, and Scotland Yard’s only suspect',gives:'quill',sc:'s3',s:[
 'I went out at ten past nine and walked the Embankment for the better part of an hour. Nobody saw me. I know how that sounds.',
 'After that I sat in the Swan until they put me out.',
 'He was in good spirits. He told me a gentleman was coming in the morning, to look at them. I have cared for his clocks for a good many years, sir.',
 'It’s a count wheel, sir. It has no notion what the hands say. Bring them on to ten, and she ought to strike ten. Turn her slowly. And stand her up first. She won’t strike properly lying down.',
 ['I only gave you the wheel, sir. You did the rest.',2,2],
 ['I’ll mend her for nothing, and give the others a clean while I’m about it. I should like to have them all away before nine.',3]]},
lei:{n:'Percival Leighton',f:'Dr Leighton',r:'Family doctor and old friend',s:[
 'I was in the drawing room from nine to ten. At a quarter past I said good night, and took a cab from the door home to Hampstead.',
 'I knew nothing until the boy knocked at my house. Then I came as fast as I could.',
 'In my judgement he died at about twenty past nine. I have been a doctor for thirty-six years.',
 'I examined the body and nothing else. I never went near the garden window.']},
les:{n:'Inspector Lestrade',f:'Lestrade',r:'Scotland Yard',gives:'told',sc:'s1',s:[
 ['It is as plain as a pikestaff. The clock stopped at twenty past nine, and only Quill has no witness for it. The doctor puts the death at the same time.',1,1],
 ['One blow to the back of the head, with the poker from the fireplace. It has been wiped clean.',1,2],
 ['So the hands were put back. Then I want a man with no witness for the time when he really died.',2,2],
 ['The case is closed, Mr Holmes. Quarter past eight, and it is in my notebook. What more do you want?',3]]}};
const role=k=>k==='qui'&&S.act>1?'Clockmaker, cleared of murder':W[k].r;
const lines=k=>W[k].s.map((s,i)=>{const [t,a,b]=[].concat(s);return{t,i,on:S.act>=(a||1)&&S.act<=(b||3)}}).filter(l=>l.on);

/* who + line number: evidence that opens it, what is said then, and
   act: not before this act (early: what Watson says until then); key: true but not a lie; gives: evidence it yields */
const LIE={
hob4:{e:['coat'],l:[['hol','You dried his coat, Hobbs.'],['hob','I did, sir. He came in wet, near half past eleven, by the back door. He is only a boy, sir. I taught him to ride.']]},
jul1:{e:['iou','coat'],l:[['jul','All right. I slipped out at ten and went to my club. I signed that IOU at half past, with the manager watching. Please don’t tell my creditors.'],['jul','And if you want to know who quarrelled with him, it wasn’t me. Before dinner I heard him through the door. “One night,” he said, “and no more.”']]},
cla2:{e:['ledger'],l:[['cla','That is my handwriting. Three payments, three firms, and none of them exists. My brother died waiting for a bed in that ward, Mr Holmes.'],['cla','Mr Harlow made me promise to keep quiet until morning. He said the man was an old friend, and deserved one night.']]},
lei0:{e:['pc'],l:[['lei','In that fog? What could a constable see? Perhaps I walked to the next corner before I found a cab.']]},
lei1:{e:['book','hob'],l:[['hol','The boy left at eleven forty. You signed the book at eleven fifty, on foot. Your house is forty minutes away.'],['wat','Leighton turned white.'],['lei','I… met him on the road.']]},
lei3:{e:['mud'],l:[['lei','Carbolic? Every house has disinfectant!'],['hob','Not this one, sir. We use soap.']]},
cla1:{e:['pc','hob'],act:3,key:1,gives:'silence',early:'They both say ten. I see no quarrel there, Holmes.',l:[['hol','At ten o’clock you heard the first drops of rain. What else did you hear?'],['cla','Nothing.'],['hol','Nothing at all?'],['cla','It was perfectly… It was ten o’clock.'],['hob','She never struck, sir. Thirty years, and the one night she didn’t, I never noticed.'],['wat','But she must have struck ten. You proved it. Someone put back the hands afterwards.'],['hol','So I said. You can hear her in the coal cellar, Watson. Who heard her?']]},
hob2:{e:['pc','silence'],act:3,key:1,gives:'silence',early:'A loud clock. I have made a note of it, Holmes.',l:[['hol','You may hear her in the coal cellar. Did you hear her at ten last night?'],['hob','At ten I was carrying down the coffee things… She never struck, sir. Thirty years, and the one night she didn’t, I never noticed.'],['cla','I was sitting in the quiet. I heard the rain begin. I did not hear her.'],['hol','So I proved that she struck ten, Watson, and nobody heard her.']]},
qui3:{e:['told','lay'],act:3,key:1,gives:'slip',early:'He was only being helpful, Holmes. What of it?',l:[['hol','You were good enough to remind me to stand her up.'],['qui','It’s the first thing we teach a boy, sir.'],['wat','That was civil of him. Why do you look like that, Holmes?'],['hol','Because Lestrade told him that she had stopped, Watson. Not that she had fallen.']]},
qui2:{e:['pym'],act:3,key:1,early:'A gentleman from Bond Street. That agrees with the diary, surely?',l:[['hol','To look at them, you said. Mr Harlow wrote: for the clock.'],['qui','Them. It. A slip of the tongue, sir. I think of them as a family.']]}};
const LIES=Object.keys(LIE);

/* Conversations that play once, by name. [who, words] */
const SC={
s1:[['les','Left at ten past nine. No witness until five to ten. And a clock stopped at twenty past nine. I could have sent you a telegram.'],['hol','What have you told him?'],['les','That the clock stopped at twenty past nine. Not a word more. It was enough. He sat down on his own doorstep.'],['hol','Then pray keep it so. I like to know what a man has been told.']],
s2:[['wat','It went over in the struggle, and stopped. That seems plain enough.'],['hol','And landed on a folded cloth?'],['wat','The butler’s, no doubt. He was dusting.'],['hol','The glass is gone just where the hands are. Anyone could have put a finger to them.'],['wat','You think they were moved?'],['hol','I think they could have been. I do not know how one would tell.']],
s3:[['hol','You learned your trade abroad, Mr Quill.'],['qui','Geneva, sir. As a boy. How could you know?'],['hol','You count from the thumb. A Londoner begins with the forefinger.'],['wat','Remarkable.'],['hol','A trifle, Watson. Mr Quill, could the hands of that clock have been moved?'],['qui','Hands go where they’re pushed, sir. They’d tell you nothing. But the striking might.'],['hol','Explain.'],['qui','It’s an old French work, with a count wheel. A notched wheel, sir, and every hour it goes on by one notch. It has no notion what the hands say. It struck nine, so next it will strike ten. Then eleven.'],['hol','So if I bring the hands on to ten, she ought to strike ten?'],['qui','If nobody has meddled with her. And then I’m a dead man, for I’ve no witness. I’d still sooner you tried it.'],['hol','And if she strikes eleven?'],['qui','Then her count has gone on without her hands.'],['hol','As it would, if she had struck ten in the ordinary way, and someone had then put the hands back.'],['qui','As it would, sir. Yes.'],['hol','Thank you. You have been most clear.'],['qui','Turn her slowly. And stand her up first. She won’t strike properly lying down.']],
s6:[['hol','She had struck ten already, before anyone put back her hands. He did not die at twenty past nine.'],['wat','Then someone meant to hang that poor man!'],['les','Take off the handcuffs. But I shall want somebody else to put in them, Mr Holmes.'],['qui','I only gave you the wheel, sir. You did the rest.']],
s9:[['wat','Then nobody put back the hands at all.'],['hol','Nobody. She told the truth from the first, and I called her a liar. She stopped at twenty past nine. It was her voice that was forged.'],['wat','But why make a murder seem later than it was?'],['hol','To whom would that be worth anything? I have been clever, Watson. Somebody was counting on it.']],
con:[['con','I set my watch by their clock most nights, sir. You can hear her from the corner. Last night I had to use the church. I put it down to the rain.']]};

/* ---------- the casebook: one theory at a time ---------- */
/* ST: statements on the table. from: the act they appear in, need: evidence first. firm: it cannot be struck out, and why */
const ST={
A:{t:'The hands: the clock stopped at twenty past nine.',from:1},
D:{t:'Dr Leighton: he died at about twenty past nine.',from:1},
B:{t:'The strike: with her hands at ten, she struck eleven.',from:1,need:'clock',firm:'We stood here and counted eleven, Holmes. We can’t strike that out.'},
H:{t:'Holmes, this morning: she had struck ten aloud before anyone touched her hands.',from:3},
C:{t:'Miss Winter, Hobbs and the constable: nobody heard her strike ten.',from:3,need:'silence',firm:'One in the drawing room, one on the stairs, and one out in the street. They can’t all have gone deaf at ten o’clock.'},
X:{t:'The wax: the glass was already broken when the candle went out, at half past ten.',from:3,need:'wax',firm:'The wax is on top of the cracks. I saw it through your own glass, Holmes.'}};
/* TH: theories. no: the statements that cannot be true if it is */
const TH={
fall:{t:'He died at twenty past nine. The fall damaged the clock, so she miscounts.',from:1,to:3,no:['B','H']},
back:{t:'She struck ten in the ordinary way. Then someone put the hands back.',from:1,to:3,no:['A','D','C','X']},
wind:{t:'She ran on until half past ten. The wind threw her down, and the fall moved her hands.',from:3,to:3,no:['A','D','C','X']},
mute:{t:'She was stopped at twenty past nine. Then her ten was let off by hand, and somebody hushed it.',from:3,to:3,no:['H']}};
const onTable=()=>Object.keys(ST).filter(k=>ST[k].from<=S.act&&(!ST[k].need||has(ST[k].need)));
/* returns [solved, what Watson says] */
const tryTheory=()=>{const {k,x}=S.th,on=onTable(),no=TH[k].no.filter(i=>on.includes(i)),miss=no.filter(i=>!x[i]),extra=on.filter(i=>x[i]&&!no.includes(i));
 if(miss.length)return[false,`If that is so, then this cannot be true as well: “${ST[miss[0]].t}” You have left it standing.`];
 if(extra.length)return[false,`You have struck out “${ST[extra[0]].t}” I don’t see that your theory quarrels with it.`];
 const f=no.find(i=>ST[i].firm);if(f)return[false,`It hangs together, but only without this: “${ST[f].t}” ${ST[f].firm}`];
 return[true,'']};
