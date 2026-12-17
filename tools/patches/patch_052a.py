#!/usr/bin/env python3
"""0.51t -> 0.52a: five-round daily.
(1) The run is five rounds; round 5 is the boss and the win, endless continues after.
    eqLevel already maps live rounds onto the old ten-round curve, so targets, shop
    prices and word cash compress on their own (round 5 asks the old round 10 target),
    and RUN_PAY_SCALE becomes 9/4 so four shops pay what the run used to.
(2) Challenges on rounds 2, 3 and 4. A1 Challenger now makes the round 4 challenge
    mandatory. Challenge cash follows the compressed curve. Ranks: Nice, Great,
    Stellar, Letterati. Short King's scoring curve resampled onto five rounds.
(3) One run a day: free play is gone outside dev mode. When today's press is done the
    title shows the result, a live countdown to local midnight and a share card.
(4) Share card: a rendered image (desk, rounds, run score, best word), sent through
    the phone's share sheet or downloaded.
(5) Runs saved under the six-round rules are closed out on load (today's daily counts
    as played). Saves now record the round count.
The daily is deliberately re-seeded at this version: the predictor follows WIN_LEVEL
and CHALLENGE_LEVELS, so seed_baseline.json is re-recorded with --write.
usage: patch_052a.py in out"""
import sys, re
SRC, OUT = sys.argv[1], sys.argv[2]
s = open(SRC, encoding="utf-8").read()
def rep(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit("expected %d, got %d: %s" % (n, c, a[:160]))
    s = s.replace(a, b)
rep('gameVersion:"0.51t"', 'gameVersion:"0.52a"')
m = re.findall(r'const VERSION *= *"0\.51t"', s); assert len(m)==1
s = s.replace(m[0], m[0].replace("0.51t","0.52a"))

# ---------------- (1) five rounds ----------------
rep('''const WIN_LEVEL = 6;    // v0.5a: clear this round to WIN (rank "Letterati"); afterwards, optional endless mode. Was 10.''',
    '''const WIN_LEVEL = 5;    // v0.52a: clear this round to WIN (rank "Letterati"); afterwards, optional endless mode. Was 6 (v0.5a), 10 before that.''')
rep('''<!-- ===== Run won (all 6 rounds) ===== -->''', '''<!-- ===== Run won (all rounds) ===== -->''')
rep('''<div class="boss-kicker" id="bossKicker">ROUND 6 · THE FINAL PROOF</div>''',
    '''<div class="boss-kicker" id="bossKicker">ROUND 5 · THE FINAL PROOF</div>''')

# ---------------- (2) challenges, A1, ranks, cash, Short King ----------------
rep('''const CHALLENGE_LEVELS = new Set([2,4,5]);   // v0.5a: six-round run''',
    '''const CHALLENGE_LEVELS = new Set([2,3,4]);   // v0.52a: five-round run, a challenge on every round between the opener and the boss (was 2,4,5)''')
rep('''const ASC_CHALLENGE_LEVEL = 3;   // A1 Challenger adds round 3 (v0.5a: was round 9), live game only
const ASC_MANDATORY_LEVEL = 5;   // v0.5a: and the round 5 challenge can no longer be skipped''',
    '''const ASC_CHALLENGE_LEVEL = 3;   // v0.52a: round 3 already has a challenge, so A1 no longer adds one
const ASC_MANDATORY_LEVEL = 4;   // v0.52a: A1 Challenger makes the round 4 challenge mandatory (was round 5)''')
rep('''  { n:1,  name:"Challenger",     badge:"challenges 2 to 5",
    desc:"A challenge is offered on every round from 2 to 5, and the round 5 challenge cannot be skipped." },''',
    '''  { n:1,  name:"Challenger",     badge:"round 4 challenge forced",
    desc:"The round 4 challenge cannot be skipped." },   // v0.52a''')
rep('''  if(challengeMandatory(G.level)) return;   // A1 Challenger: the round 5 challenge cannot be skipped''',
    '''  if(challengeMandatory(G.level)) return;   // A1 Challenger: the round 4 challenge cannot be skipped (v0.52a)''')
# the late-only challenge types: round 4 is now the late slot (it sits where old round 5 did)
rep('''  const pool=CHALLENGE_ORDER.filter(t=>!(CHALLENGE_EARLY_ONLY.has(t) && level>4));   // v0.5a: rounds 2 and 4 are the early pair''',
    '''  const pool=CHALLENGE_ORDER.filter(t=>!(CHALLENGE_EARLY_ONLY.has(t) && level>3));   // v0.52a: rounds 2 and 3 are the early pair''', 2)
rep('''  const pool=CHALLENGE_ORDER.filter(x=>x!=="longform" && x!=="reprints" && !(CHALLENGE_EARLY_ONLY.has(x) && level>4));''',
    '''  const pool=CHALLENGE_ORDER.filter(x=>x!=="longform" && x!=="reprints" && !(CHALLENGE_EARLY_ONLY.has(x) && level>3));   // v0.52a''')
rep('''function challengeCashFor(level,key){
  const mult = key==="cash20" ? 1.25 : key==="cash15" ? 1 : 0.8;
  return Math.round((6+6*(+level||1))*mult);''',
    '''function challengeCashFor(level,key){
  const mult = key==="cash20" ? 1.25 : key==="cash15" ? 1 : 0.8;
  // v0.52a: read the round on the six-round scale this was tuned for, so a five-round
  // run pays the same cash at the same point in the curve (round 4 here is old round 4.75).
  const L6 = 1 + ((+level||1)-1)*5/(WIN_LEVEL-1);
  return Math.round((6+6*L6)*mult);''')
rep('''const VICTORY_RANKS = [
  {level:2,  name:"Nice"},
  {level:3,  name:"Great"},
  {level:4,  name:"Fantastic"},
  {level:5,  name:"Stellar"},
  {level:6,  name:"Letterati"}
];''', '''const VICTORY_RANKS = [   // v0.52a: five-round ladder (Fantastic retired)
  {level:2,  name:"Nice"},
  {level:3,  name:"Great"},
  {level:4,  name:"Stellar"},
  {level:5,  name:"Letterati"}
];''')
rep('''  scoreCurve:[1/1.15, 1/1.15, 1/1.15, 1/1.15, 1/1.1, 1],''',
    '''  scoreCurve:[1/1.15, 1/1.15, 1/1.15, 1/1.1125, 1],   // v0.52a: the six-round curve resampled at five points''')

# How to Play
rep('''      <p>There is one <b>daily press</b> a day, and everyone plays the same seed. Finish it and <b>free play</b> opens until midnight.</p>''',
    '''      <p>There is one <b>daily press</b> a day, and everyone plays the same seed. You get one run. When it ends, come back after midnight for the next press.</p>''')
rep('''Beat all <b>6 rounds</b> to win the press''', '''Beat all <b>5 rounds</b> to win the press''')
rep('''      <p>At rounds <b>2, 4 and 5</b> you can take an optional <b>challenge</b>''', '''      <p>At rounds <b>2, 3 and 4</b> you can take an optional <b>challenge</b>''')

# telemetry: tag the round count
rep('''    finalRound:1, finalDeck:null, runMs:0, runScore:0, bestWord:"", bestScore:0 };''',
    '''    finalRound:1, finalDeck:null, runMs:0, runScore:0, bestWord:"", bestScore:0, runRounds:WIN_LEVEL };   // v0.52a: runRounds splits 5- from 6-round runs''')

# ---------------- (5) saves record the round count; old ones are closed out ----------------
rep('''      v:SAVE_VERSION, phase, seed:G.seed, level:G.level,''',
    '''      v:SAVE_VERSION, runRounds:WIN_LEVEL, phase, seed:G.seed, level:G.level,''')

# ---------------- (3) one run a day ----------------
rep('''function freePlayUnlocked(){ return devMode() || dailyStatus()==="done"; }''',
    '''function freePlayUnlocked(){ return devMode(); }   // v0.52a: one run a day; free play is a dev tool now''')
rep('''function markDailyDone(){
  if(G.mode!=="daily" || !G.stats) return;
  const d=loadDaily();
  if(d.date && d.date!==G.dailyDate && d.date>G.dailyDate) return;   // a newer day already started; leave it alone
  saveDaily({date:G.dailyDate, seed:G.seed, status:"done", character:G.character, ascension:+G.ascension||0,
    result:G.stats.ending||G.stats.result, runScore:G.runScore||0, finalRound:G.level, wonRun:!!G.wonRun});
}''', '''function markDailyDone(){
  if(G.mode!=="daily" || !G.stats) return;
  const d=loadDaily();
  if(d.date && d.date!==G.dailyDate && d.date>G.dailyDate) return;   // a newer day already started; leave it alone
  saveDaily({date:G.dailyDate, seed:G.seed, status:"done", character:G.character, ascension:+G.ascension||0,
    result:G.stats.ending||G.stats.result, runScore:G.runScore||0, finalRound:G.level, wonRun:!!G.wonRun,
    bestWord:G.runBestWord||"", bestScore:Math.round(G.runBestScore||0)});   // v0.52a: best word for the recap and share card
}
/* v0.52a: a run saved under another round count (the six-round build) cannot carry on.
   Close it out: if it was today's daily, today counts as played with what it reached.
   Outside dev mode a saved free play run is closed too, since free play is gone. */
function closeOutStaleSave(){
  let d; try{ d=JSON.parse(localStorage.getItem(SAVE_KEY)); }catch(e){ return; }
  if(!d || d.v!==SAVE_VERSION) return;
  const stale = (d.runRounds!==WIN_LEVEL) || (d.mode!=="daily" && !devMode());
  if(!stale) return;
  if(d.mode==="daily" && d.dailyDate===localDateKey()){
    saveDaily({date:d.dailyDate, seed:d.seed, status:"done", character:d.character||"writer", ascension:+d.ascension||0,
      result:"closed", runScore:d.runScore||0, finalRound:d.level||1, wonRun:!!d.wonRun,
      bestWord:d.runBestWord||"", bestScore:Math.round(d.runBestScore||0)});
  }
  try{ localStorage.removeItem(SAVE_KEY); }catch(e){}
  return true;
}''')

rep('''function renderDailyCard(){
  const card=$("dailyCard"), play=$("playBtn"), note=$("dailyNote"), free=$("freePlayBtn"), seedF=$("seedField"), cont=$("continueBtn");
  if(!card||!play) return;''', '''function renderDailyCard(){
  const card=$("dailyCard"), play=$("playBtn"), note=$("dailyNote"), free=$("freePlayBtn"), seedF=$("seedField"), cont=$("continueBtn");
  if(!card||!play) return;
  if(closeOutStaleSave() && cont) cont.classList.add("hidden");   // v0.52a''')
rep('''    html+=`${res} · <b>${(d.runScore||0).toLocaleString()}</b> pts<br>${escHtml(who)} · A${+d.ascension||0}<br>Next press in <b>${fmtUntilMidnight()}</b>. Free play is open.`;''',
    '''    // v0.52a: the day is spent. Recap, countdown, share card.
    const bw = d.bestWord ? `<br>Best word <b>${escHtml(d.bestWord)}</b> · ${(+d.bestScore||0).toLocaleString()}` : "";
    html+=`${res} · <b>${(d.runScore||0).toLocaleString()}</b> pts<br>${escHtml(who)} · A${+d.ascension||0}${bw}`
      + `<div class="dc-next">Next press in <b id="dcCountdown">${fmtUntilMidnight()}</b></div>`
      + `<button class="menu-btn dc-share" id="dcShareBtn" type="button">Share today's result</button>`;''')
rep('''  } else {
    html+=`${WIN_LEVEL} rounds, one try. Everyone plays the same seed today.`;
  }
  card.innerHTML=html;''', '''  } else {
    html+=`${WIN_LEVEL} rounds, one try. Everyone plays the same seed today.`;
  }
  card.innerHTML=html;
  { const sb=$("dcShareBtn"); if(sb) sb.addEventListener("click", shareDailyCard); }   // v0.52a''')
rep('''  if(willEnd) note.textContent = "Starting today's press ends your saved "+(sv.mode==="daily"?"daily":"free play")+" run.";''',
    '''  if(willEnd) note.textContent = "Starting today's press ends your saved "+(sv.mode==="daily"?"daily":"free play")+" run.";
  startDailyCountdown();   // v0.52a''')
rep('''function startFreeFlow(seed){
  if(!freePlayUnlocked()){ toast("Free play opens after today's press"); return; }''',
    '''/* v0.52a: keep the title countdown live while the title is up. */
let _dcTimer=null;
function startDailyCountdown(){
  if(_dcTimer) return;
  _dcTimer=setInterval(()=>{
    const el=$("dcCountdown"), ts=$("titleScreen");
    if(!el || !ts || ts.classList.contains("hidden")) return;
    if(dailyStatus()!=="done"){ renderDailyCard(); return; }   // midnight passed: a new press is open
    el.textContent=fmtUntilMidnight();
  }, 20000);
}
/* ---- v0.52a share card -------------------------------------------------
   A rendered picture of today's result: desk, rounds, run score and the single best
   word (one word only, so friends who have not played yet see little of the letters).
   Sent through the phone's share sheet when it can take files, downloaded otherwise. */
function shareCardRoundRect(x,ctx,l,t,w,h,r){ ctx.beginPath(); ctx.moveTo(l+r,t); ctx.arcTo(l+w,t,l+w,t+h,r); ctx.arcTo(l+w,t+h,l,t+h,r); ctx.arcTo(l,t+h,l,t,r); ctx.arcTo(l,t,l+w,t,r); ctx.closePath(); }
function drawShareCard(d){
  const W=1080, H=1080, cv=document.createElement("canvas"); cv.width=W; cv.height=H;
  const x=cv.getContext("2d");
  const INK="#23202E", SOFT="#6A6478", PAGE="#E7DCC4", PAPER="#FBF6EA", TILE="#F6EFDD", EDGE="#D8C8A4", BRASS="#8A6418", MOSS="#3C6E63";
  const SERIF='"Fraunces", Georgia, "Times New Roman", serif', UI='"Helvetica Neue", Arial, sans-serif';
  x.fillStyle=PAGE; x.fillRect(0,0,W,H);
  x.fillStyle=PAPER; shareCardRoundRect(0,x,60,60,W-120,H-120,48); x.fill();
  x.strokeStyle=EDGE; x.lineWidth=4; x.stroke();
  x.textAlign="center"; x.textBaseline="alphabetic";
  x.fillStyle=INK; x.font=`700 104px ${SERIF}`; x.fillText("Letterati", W/2, 220);
  x.fillStyle=BRASS; x.font=`800 30px ${UI}`;
  const dateTxt=("Daily press · "+prettyDate(d.date||localDateKey())).toUpperCase();
  x.fillText(dateTxt.split("").join(String.fromCharCode(8202)), W/2, 284);
  const who=(CHARACTERS[d.character]||CHARACTERS.writer).name.replace(/^The /,"");
  const res = d.wonRun ? ("Cleared all "+WIN_LEVEL+" rounds") : ("Reached round "+(d.finalRound||1)+" of "+WIN_LEVEL);
  x.fillStyle=d.wonRun?MOSS:SOFT; x.font=`700 44px ${UI}`; x.fillText(res, W/2, 380);
  x.fillStyle=SOFT; x.font=`500 36px ${UI}`; x.fillText(who+" · A"+(+d.ascension||0), W/2, 436);
  x.fillStyle=INK; x.font=`700 150px ${SERIF}`; x.fillText((d.runScore||0).toLocaleString(), W/2, 610);
  x.fillStyle=SOFT; x.font=`700 30px ${UI}`; x.fillText("POINTS", W/2, 656);
  const word=String(d.bestWord||"").replace(/[^A-Z]/gi,"").toUpperCase().slice(0,12);
  if(word){
    x.fillStyle=BRASS; x.font=`800 28px ${UI}`; x.fillText("BEST WORD", W/2, 724);
    const n=word.length, gap=10, maxW=W-200, tw=Math.min(96, Math.floor((maxW-gap*(n-1))/n)), th=Math.round(tw*1.15);
    let left=(W-(tw*n+gap*(n-1)))/2; const top=752;
    for(const ch of word){
      x.fillStyle=TILE; shareCardRoundRect(0,x,left,top,tw,th,Math.round(tw*0.16)); x.fill();
      x.strokeStyle=EDGE; x.lineWidth=3; x.stroke();
      x.fillStyle=INK; x.font=`700 ${Math.round(tw*0.62)}px ${SERIF}`; x.textBaseline="middle"; x.fillText(ch, left+tw/2, top+th/2+2); x.textBaseline="alphabetic";
      left+=tw+gap;
    }
    x.fillStyle=INK; x.font=`700 40px ${UI}`; x.fillText((+d.bestScore||0).toLocaleString()+" pts", W/2, top+th+58);
  }
  x.fillStyle=SOFT; x.font=`500 28px ${UI}`; x.fillText("lewsk55.github.io/Letterati", W/2, H-86);
  return cv;
}
async function shareDailyCard(){
  const d=loadDaily(); if(!d || d.status!=="done"){ toast("Finish today's press first"); return; }
  try{ if(document.fonts && document.fonts.ready) await document.fonts.ready; }catch(e){}
  const cv=drawShareCard(d);
  const blob=await new Promise(r=>cv.toBlob(r,"image/png"));
  if(!blob){ toast("Could not make the card"); return; }
  const name="letterati-"+(d.date||localDateKey())+".png";
  let file=null; try{ file=new File([blob], name, {type:"image/png"}); }catch(e){}
  try{
    if(file && navigator.canShare && navigator.canShare({files:[file]}) && navigator.share){
      await navigator.share({files:[file], title:"Letterati", text:"Today's Letterati press. lewsk55.github.io/Letterati"});
      return;
    }
  }catch(e){ if(e && e.name==="AbortError") return; }
  const url=URL.createObjectURL(blob), a=document.createElement("a");
  a.href=url; a.download=name; document.body.appendChild(a); a.click(); a.remove();
  setTimeout(()=>URL.revokeObjectURL(url), 4000);
  toast("Card saved");
}
function startFreeFlow(seed){
  if(!freePlayUnlocked()){ toast("One run a day. Come back after midnight"); return; }''')

# styles for the recap bits
rep('''.daily-card b{color:var(--ink)}''',
    '''.daily-card b{color:var(--ink)}
.daily-card .dc-next{margin-top:6px}
.daily-card .dc-share{margin:10px auto 2px;max-width:260px;font-size:.85rem;padding:10px 14px}   /* v0.52a */''')

open(OUT, "w", encoding="utf-8").write(s)
print("wrote", OUT)
