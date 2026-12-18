#!/usr/bin/env python3
"""0.52c -> 0.52d: bigger type everywhere and an overlap audit.
(1) Root size 16px -> 17.5px (every rem-sized text grows about 9%), and any text rule
    under 0.75rem is raised to 0.75rem (about 13px), except tile internals (point
    values, multiplier badges, chain marks) that must stay in proportion to the tile.
(2) Fixes from the new tools/checks/overlap_audit.js: the shop's rarity label and sale
    tag no longer float over the tile art; the sale price no longer crowds the coin; deck
    view perk names sit above their descriptions; the header score clears the menu
    button on small phones.
The look sheet is now tools/patches/paperback_052d.css (0.52c sheet plus these rules).
usage: patch_052d.py in out"""
import sys, re, os
SRC, OUT = sys.argv[1], sys.argv[2]
s = open(SRC, encoding="utf-8").read()
def rep(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit("expected %d, got %d: %s" % (n, c, a[:160]))
    s = s.replace(a, b)
rep('gameVersion:"0.52c"', 'gameVersion:"0.52d"')
m = re.findall(r'const VERSION *= *"0\.52c"', s); assert len(m)==1
s = s.replace(m[0], m[0].replace("0.52c","0.52d"))

# (1) floor small text in the main stylesheet (the first <style>, before the look sheet)
start = s.find('<style'); end = s.find('<style id="pbLook">')
assert 0 <= start < end
main = s[start:end]
KEEP = re.compile(r'tile|\.val\b|\.mv\b|badge|mult|dom-|clone|pip|chain|mini|slug|heart|\.mark|kbd|sup\b', re.I)
FLOOR = 0.75
count = 0
def fix_rule(mo):
    global count
    sel, body = mo.group(1), mo.group(2)
    if KEEP.search(sel): return mo.group(0)
    def bump(fm):
        global count
        v = float(fm.group(1))
        if v < FLOOR: count += 1; return 'font-size:%srem' % FLOOR
        return fm.group(0)
    nb = re.sub(r'font-size:\s*([0-9]*\.?[0-9]+)rem', bump, body)
    return sel + '{' + nb + '}'
main2 = re.sub(r'([^{}]+)\{([^{}]*)\}', fix_rule, main)
s = s[:start] + main2 + s[end:]
print("raised", count, "small text sizes to", FLOOR, "rem")

# (3) bank tiles never grow mid-round: they keep the size the round started with, so the
# bank can't grow taller as it empties (that forced a mid-round tighten once the bigger
# type used up the spare height, and tiles changed size under the player's thumb)
rep('''let _bankBig=false;   // v0.51s: chosen once per round by fitScreen
function fitHand(){ fitUnits($("hand"), G.hand, "hand", 2, Object.assign({},HAND_FIT,{max:Math.min(HAND_FIT.max, _fitCap.hand), preferBig:_bankBig})); }''',
'''let _bankBig=false;   // v0.51s: chosen once per round by fitScreen
let _bankCapRound=0;   // v0.52d: bank tile size at round start; the bank never grows past it mid-round
function fitHand(){ fitUnits($("hand"), G.hand, "hand", 2, Object.assign({},HAND_FIT,{max:Math.min(HAND_FIT.max, _fitCap.hand, _bankCapRound||999), preferBig:_bankBig})); }''')
rep('''  if(fresh){
    _bankBig=false; _fitLevel=0; $("app").style.removeProperty("--hand-h"); settle();''',
'''  if(fresh){
    _bankCapRound=0;   // v0.52d
    _bankBig=false; _fitLevel=0; $("app").style.removeProperty("--hand-h"); settle();''')
rep('''  if(fresh) spreadSlack();
  markClamped();''',
'''  if(fresh){ spreadSlack(); _bankCapRound=bankW(); }   // v0.52d: lock the bank's size for the round
  markClamped();''')

# (4) shorter label so the bank tool row fits a 375px phone at the bigger type size
rep('''<button class="icon-btn" id="recallBtn">Clear canvas</button>''', '''<button class="icon-btn" id="recallBtn">Clear</button>''')

# (2) swap in the updated look sheet
a = s.find('<style id="pbLook">'); b = s.find('</style>', a)
css = open(os.path.join(os.path.dirname(__file__), "paperback_052d.css"), encoding="utf-8").read()
s = s[:a] + '<style id="pbLook">\n' + css + '\n' + s[b:]
open(OUT, "w", encoding="utf-8").write(s)
print("wrote", OUT)
