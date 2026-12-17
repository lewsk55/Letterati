#!/usr/bin/env python3
"""0.52b -> 0.52c: Paperback look and a hidden debug menu.
(1) Paperback look: mid-century paperback covers. Flat tangerine and teal on white,
    Jost throughout, ink outlines and hard offset shadows on tiles, cards and buttons.
    Dark mode becomes "Paperback Night": deep slate with the same structure, softer
    outlines, deep shadows. The sheet (tools/patches/paperback_052c.css) is inlined as
    the last <style> in <head> and works through the shared tokens. Fraunces is
    replaced by Jost. The share card is redrawn in the same look.
(2) Debug menu: four taps within 1.5 seconds in the bottom-right corner of the screen
    open it. Pick any seed (or roll one), any built desk (locked ones too) and any
    ascension, then start. A debug run never touches the daily, never unlocks a desk
    or a rung, stays off the leaderboard, and is flagged dev and debug in telemetry.
    Replaying a debug run keeps it a debug run.
usage: patch_052c.py in out"""
import sys, re, os
SRC, OUT = sys.argv[1], sys.argv[2]
s = open(SRC, encoding="utf-8").read()
def rep(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit("expected %d, got %d: %s" % (n, c, a[:160]))
    s = s.replace(a, b)
rep('gameVersion:"0.52b"', 'gameVersion:"0.52c"')
m = re.findall(r'const VERSION *= *"0\.52b"', s); assert len(m)==1
s = s.replace(m[0], m[0].replace("0.52b","0.52c"))

# ---------- (1) look ----------
rep('''<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,500;0,9..144,600;0,9..144,700;1,9..144,500&display=swap" rel="stylesheet" />''',
    '''<link href="https://fonts.googleapis.com/css2?family=Jost:wght@400;500;600;700;800&display=swap" rel="stylesheet" />''')
css = open(os.path.join(os.path.dirname(__file__), "paperback_052c.css"), encoding="utf-8").read()
rep('''</head>''', '<style id="pbLook">\n' + css + '\n</style>\n</head>')

# share card in the Paperback look
new_card = r'''function drawShareCard(d){
  // v0.52c: Paperback look. White sheet, tangerine band, ink outlines, hard offset shadows.
  const W=1080, H=1080, cv=document.createElement("canvas"); cv.width=W; cv.height=H;
  const x=cv.getContext("2d");
  const INK="#1C2440", SOFT="#5B6382", BAND="#F26A2E", TEAL="#13807A", SKY="#BFE3E6", WHITE="#FFFFFF", GROUND="#F5F6F9";
  const F='"Jost", "Futura", "Avenir Next", "Helvetica Neue", Arial, sans-serif';
  const box=(l,t,w,h,r,fill,off,shadow)=>{ x.fillStyle=shadow||INK; shareCardRoundRect(0,x,l+off,t+off,w,h,r); x.fill();
    x.fillStyle=fill; shareCardRoundRect(0,x,l,t,w,h,r); x.fill(); x.strokeStyle=INK; x.lineWidth=6; x.stroke(); };
  x.fillStyle=GROUND; x.fillRect(0,0,W,H);
  box(70,70,W-140,H-150,40,WHITE,14);
  // tangerine band across the top of the sheet
  x.save(); shareCardRoundRect(0,x,70,70,W-140,H-150,40); x.clip(); x.fillStyle=BAND; x.fillRect(70,70,W-140,250);
  x.fillStyle=INK; x.fillRect(70,317,W-140,6); x.restore();
  x.strokeStyle=INK; x.lineWidth=6; shareCardRoundRect(0,x,70,70,W-140,H-150,40); x.stroke();
  x.textAlign="center"; x.textBaseline="alphabetic";
  x.fillStyle=WHITE; x.font=`800 112px ${F}`; x.fillText("Letterati", W/2, 214);
  x.font=`600 34px ${F}`; x.fillText("Daily press, "+prettyDate(d.date||localDateKey()), W/2, 276);
  const who=(CHARACTERS[d.character]||CHARACTERS.writer).name.replace(/^The /,"");
  const res = d.wonRun ? ("Cleared all "+WIN_LEVEL+" rounds") : ("Reached round "+(d.finalRound||1)+" of "+WIN_LEVEL);
  x.fillStyle=d.wonRun?TEAL:INK; x.font=`700 46px ${F}`; x.fillText(res, W/2, 402);
  x.fillStyle=SOFT; x.font=`500 36px ${F}`; x.fillText(who+", A"+(+d.ascension||0), W/2, 452);
  x.fillStyle=INK; x.font=`800 150px ${F}`; x.fillText((d.runScore||0).toLocaleString(), W/2, 608);
  x.fillStyle=SOFT; x.font=`600 32px ${F}`; x.fillText("points", W/2, 652);
  const word=String(d.bestWord||"").replace(/[^A-Z]/gi,"").toUpperCase().slice(0,12);
  if(word){
    x.fillStyle=BAND; x.font=`700 32px ${F}`; x.fillText("Best word", W/2, 722);
    const n=word.length, gap=14, maxW=W-240, tw=Math.min(92, Math.floor((maxW-gap*(n-1))/n)), th=Math.round(tw*1.12);
    let left=(W-(tw*n+gap*(n-1)))/2; const top=748;
    for(const ch of word){
      box(left,top,tw,th,Math.round(tw*0.16),WHITE,6);
      x.fillStyle=INK; x.font=`700 ${Math.round(tw*0.6)}px ${F}`; x.textBaseline="middle"; x.fillText(ch, left+tw/2, top+th/2+3); x.textBaseline="alphabetic";
      left+=tw+gap;
    }
    x.fillStyle=INK; x.font=`700 40px ${F}`; x.fillText((+d.bestScore||0).toLocaleString()+" pts", W/2, top+th+60);
  }
  x.fillStyle=SOFT; x.font=`500 28px ${F}`; x.fillText("lewsk55.github.io/Letterati", W/2, H-40);
  return cv;
}
async function shareDailyCard(){'''
s2, k = re.subn(r'function drawShareCard\(d\)\{.*?\n  return cv;\n\}\nasync function shareDailyCard\(\)\{', lambda _m: new_card, s, count=1, flags=re.S)
assert k==1, "share card not replaced"; s = s2

# ---------- (2) debug menu ----------
rep('''<div class="overlay hidden" id="optionsScreen">''', '''<!-- v0.52c: hidden debug menu (four taps in the bottom-right corner) -->
<div class="overlay hidden" id="debugScreen">
  <div class="sheet sheet-center dbg-sheet">
    <div class="sheet-title">Debug run</div>
    <p class="dbg-note">Plays any seed with any desk. It does not use up the daily, unlock anything or reach the leaderboard.</p>
    <div class="dbg-label">Seed</div>
    <div class="field dbg-seed"><input id="dbgSeed" autocomplete="off" autocapitalize="characters" spellcheck="false" maxlength="12" /><button class="menu-btn alt" id="dbgRoll" type="button">New seed</button></div>
    <div class="dbg-label">Desk</div>
    <div class="dbg-chips" id="dbgDesks"></div>
    <div class="dbg-label">Ascension</div>
    <div class="dbg-chips" id="dbgAsc"></div>
    <button class="menu-btn" id="dbgStart" type="button">Start debug run</button>
    <button class="menu-btn alt" id="dbgClose" type="button">Close</button>
  </div>
</div>
<div class="overlay hidden" id="optionsScreen">''')

# a debug run flags the next newRun
rep('''function newRun(seed, charId, asc, mode){
  flushAbandonedSave();   // v0.5a telemetry: a saved run being replaced still gets recorded''',
    '''let _debugNext=false;   // v0.52c: set by the debug menu for the next newRun only
function newRun(seed, charId, asc, mode){
  const debugRun=_debugNext; _debugNext=false;
  flushAbandonedSave();   // v0.5a telemetry: a saved run being replaced still gets recorded''')
rep('''  G.dailyDate = G.mode==="daily" ? localDateKey() : null;
  G.dev = devMode();
  G.pendingFreeGild=0;''', '''  G.dailyDate = G.mode==="daily" ? localDateKey() : null;
  G.dev = devMode() || debugRun;
  G.debugRun = debugRun;   // v0.52c: no unlocks, no leaderboard, no daily
  G.pendingFreeGild=0;''')
rep('''    finalRound:1, finalDeck:null, runMs:0, runScore:0, bestWord:"", bestScore:0, runRounds:WIN_LEVEL };''',
    '''    finalRound:1, finalDeck:null, runMs:0, runScore:0, bestWord:"", bestScore:0, runRounds:WIN_LEVEL, debug:!!G.debugRun };   // v0.52c: debug''')
rep('''      v:SAVE_VERSION, runRounds:WIN_LEVEL, phase,''', '''      v:SAVE_VERSION, runRounds:WIN_LEVEL, debugRun:!!G.debugRun, phase,''')
rep('''G.mode = d.mode==="daily" ? "daily" : "free"; G.dailyDate=d.dailyDate||null; G.dev=!!d.dev;''',
    '''G.mode = d.mode==="daily" ? "daily" : "free"; G.dailyDate=d.dailyDate||null; G.dev=!!d.dev; G.debugRun=!!d.debugRun;''')
rep('''  const stale = (d.runRounds!==WIN_LEVEL) || (d.mode!=="daily" && !devMode());''',
    '''  const stale = (d.runRounds!==WIN_LEVEL) || (d.mode!=="daily" && !devMode() && !d.debugRun);   // v0.52c: debug saves are kept''')
rep('''  const newRung = recordAscWin(G.character||"writer", ascLevel());''',
    '''  const newRung = G.debugRun ? false : recordAscWin(G.character||"writer", ascLevel());   // v0.52c: debug runs unlock nothing''')
rep('''  const top=runs.filter(r=>(r&&r.runScore||0)>0 && (!cut || (r.startedAt||"")>cut))''',
    '''  const top=runs.filter(r=>(r&&r.runScore||0)>0 && !r.debug && (!cut || (r.startedAt||"")>cut))   // v0.52c: debug runs stay off''')
rep('''$("overSeedBtn").addEventListener("click",()=>{ if(G.mode==="daily" && !devMode()) return; newRun(G.seed, G.character, G.ascension, G.mode==="daily"?"daily":"free"); });''',
    '''$("overSeedBtn").addEventListener("click",()=>{ if(G.mode==="daily" && !devMode()) return; _debugNext=!!G.debugRun; newRun(G.seed, G.character, G.ascension, G.mode==="daily"?"daily":"free"); });   // v0.52c: a debug replay stays debug''')

# the corner detector and menu logic
rep('''$("overSeedBtn").addEventListener("click",''', '''/* ---- v0.52c debug menu ----------------------------------------------------
   Four taps within 1.5 seconds inside the bottom-right 72px of the screen open it,
   from any screen. Taps there still reach whatever is under them. */
let _dbgTaps=[], _dbgChar="writer", _dbgAsc=0;
function openDebugMenu(){
  const inp=$("dbgSeed"); if(inp && !inp.value) inp.value=randomSeed();
  const desks=$("dbgDesks");
  if(desks) desks.innerHTML=CHAR_ORDER.filter(id=>CHARACTERS[id]).map(id=>`<button type="button" class="dbg-chip${id===_dbgChar?" on":""}" data-char="${id}">${escHtml(CHARACTERS[id].name.replace(/^The /,""))}</button>`).join("");
  const asc=$("dbgAsc");
  if(asc) asc.innerHTML=Array.from({length:MAX_ASC+1},(_,i)=>`<button type="button" class="dbg-chip${i===_dbgAsc?" on":""}" data-asc="${i}">A${i}</button>`).join("");
  $("debugScreen").classList.remove("hidden"); haptic([8,30,8]);
}
function closeDebugMenu(){ $("debugScreen").classList.add("hidden"); }
document.addEventListener("pointerdown",ev=>{
  if(ev.clientX < innerWidth-72 || ev.clientY < innerHeight-72) { _dbgTaps=[]; return; }
  const now=Date.now(); _dbgTaps=_dbgTaps.filter(t=>now-t<1500); _dbgTaps.push(now);
  if(_dbgTaps.length>=4){ _dbgTaps=[]; openDebugMenu(); }
}, {capture:true, passive:true});
$("dbgDesks").addEventListener("click",ev=>{ const b=ev.target.closest("[data-char]"); if(!b) return; _dbgChar=b.dataset.char; openDebugMenu(); });
$("dbgAsc").addEventListener("click",ev=>{ const b=ev.target.closest("[data-asc]"); if(!b) return; _dbgAsc=+b.dataset.asc; openDebugMenu(); });
$("dbgRoll").addEventListener("click",()=>{ $("dbgSeed").value=randomSeed(); });
$("dbgClose").addEventListener("click",closeDebugMenu);
$("dbgStart").addEventListener("click",()=>{
  const seed=String($("dbgSeed").value||"").toUpperCase().replace(/[^A-Z0-9]/g,"") || randomSeed();
  document.querySelectorAll(".overlay").forEach(o=>o.classList.add("hidden"));
  _debugNext=true; newRun(seed, _dbgChar, _dbgAsc, "free");
});
$("overSeedBtn").addEventListener("click",''')

open(OUT, "w", encoding="utf-8").write(s)
print("wrote", OUT)
