#!/usr/bin/env python3
"""0.52d -> 0.52e: two header styles, switchable from the pause menu.
Paper (option A, default): no band, ink on the page, a thick outlined progress bar with a
tangerine fill. Scorecard (option D): the status row and the score become outlined cards.
The orange band is retired. Choice is stored in localStorage (letterati_hud) and set on
the root as data-hud, the same way dark mode works, and the play screen re-fits when it
changes. Styles come from tools/drafts/header_options via build_header_css.py and are
appended to the look sheet (tools/patches/paperback_052e.css).
usage: patch_052e.py in out"""
import sys, re, os
SRC, OUT = sys.argv[1], sys.argv[2]
s = open(SRC, encoding="utf-8").read()
def rep(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit("expected %d, got %d: %s" % (n, c, a[:160]))
    s = s.replace(a, b)
rep('gameVersion:"0.52d"', 'gameVersion:"0.52e"')
m = re.findall(r'const VERSION *= *"0\.52d"', s); assert len(m)==1
s = s.replace(m[0], m[0].replace("0.52d","0.52e"))

rep('''      <button class="theme-switch" id="themeSwitchP" role="switch" aria-label="Toggle dark mode"><span class="knob" id="themeKnobP">☀️</span></button>
    </div>''', '''      <button class="theme-switch" id="themeSwitchP" role="switch" aria-label="Toggle dark mode"><span class="knob" id="themeKnobP">☀️</span></button>
    </div>
    <div class="opt-row">
      <span class="opt-label">Header</span>
      <span class="hud-seg" role="group" aria-label="Header style">
        <button type="button" data-hud="paper" aria-pressed="true">Paper</button><button type="button" data-hud="card" aria-pressed="false">Scorecard</button>
      </span>
    </div>''')

rep('''function toggleTheme(){ applyTheme(currentTheme()==="dark"?"light":"dark"); haptic(12); }''',
    '''function toggleTheme(){ applyTheme(currentTheme()==="dark"?"light":"dark"); haptic(12); }
/* v0.52e: header style, Paper (default) or Scorecard, chosen in the pause menu. */
const HUD_KEY="letterati_hud", HUD_STYLES=["paper","card"];
function applyHudStyle(h, refit){
  if(!HUD_STYLES.includes(h)) h="paper";
  document.documentElement.setAttribute("data-hud", h);
  document.querySelectorAll(".hud-seg button").forEach(b=>b.setAttribute("aria-pressed", b.dataset.hud===h?"true":"false"));
  try{ localStorage.setItem(HUD_KEY, h); }catch(e){}
  if(refit){ const play=$("play"); if(play && !play.classList.contains("hidden") && typeof fitScreen==="function") fitScreen(true); }
}
(function initHud(){ let h="paper"; try{ h=localStorage.getItem(HUD_KEY)||"paper"; }catch(e){} applyHudStyle(h,false); })();
document.querySelectorAll(".hud-seg button").forEach(b=>b.addEventListener("click",()=>{ applyHudStyle(b.dataset.hud,true); haptic(10); }));''')

a = s.find('<style id="pbLook">'); b = s.find('</style>', a)
css = open(os.path.join(os.path.dirname(__file__), "paperback_052e.css"), encoding="utf-8").read()
s = s[:a] + '<style id="pbLook">\n' + css + '\n' + s[b:]
open(OUT, "w", encoding="utf-8").write(s)
print("wrote", OUT)
