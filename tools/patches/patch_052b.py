#!/usr/bin/env python3
"""0.52a -> 0.52b: a much softer endless wall. Each endless round multiplied the target
by 1.25 + 0.15 per round past the win (R6 x1.40, R7 x1.55, R8 x1.70 ...), which outran
Adam's engines within two or three rounds (his endless scores grew about x1.3 to x1.4 a
round). Now 1.10 + 0.04 per round: R6 x1.14, R7 x1.18, R8 x1.22, R10 x1.30, still
compounding so every engine runs out eventually. Round 10 asks about 3,460 at A0
(was about 17,550). The predictor never plays endless, so daily seeds are unchanged.
usage: patch_052b.py in out"""
import sys, re
SRC, OUT = sys.argv[1], sys.argv[2]
s = open(SRC, encoding="utf-8").read()
def rep(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit("expected %d, got %d: %s" % (n, c, a[:160]))
    s = s.replace(a, b)
rep('gameVersion:"0.52a"', 'gameVersion:"0.52b"')
m = re.findall(r'const VERSION *= *"0\.52a"', s); assert len(m)==1
s = s.replace(m[0], m[0].replace("0.52a","0.52b"))
rep('''const ENDLESS_WALL_BASE = 1.25;   // v0.51e: was 1.5   // v492d: post-win escalation starts here...
const ENDLESS_WALL_STEP = 0.15;   // v0.51e: was 0.25  // ...and each endless round multiplies by 0.25 more than the last''',
    '''const ENDLESS_WALL_BASE = 1.10;   // v0.52b: was 1.25 (v0.51e), 1.5 before   // post-win escalation starts here...
const ENDLESS_WALL_STEP = 0.04;   // v0.52b: was 0.15 (v0.51e), 0.25 before  // ...and each endless round multiplies by this much more than the last''')
rep('''    // Endless walls up super-exponentially, Balatro-style: R11 ×1.75, R12 a further
    // ×2.0, R13 ×2.25 and so on, compounding. Every engine dies eventually; the
    // question the mode asks is how far yours carries you.''',
    '''    // Endless walls up super-exponentially: v0.52b the first endless round is ×1.14,
    // then ×1.18, ×1.22 and so on, compounding. Every engine dies eventually; the
    // question the mode asks is how far yours carries you.''')
open(OUT, "w", encoding="utf-8").write(s)
print("wrote", OUT)
