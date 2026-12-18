#!/usr/bin/env python3
"""0.52e -> 0.52f: shop prices +30% across the board, round targets -10%.
Every shop item goes through px() (and the daily predictor's predPx), both of which read
SHOP_PRICE_SCALE, so one constant moves all prices. Rerolls keep their $1-and-up ladder.
Every target (rounds, boss, endless, challenge) comes from targetFor(), which reads
TARGET_SCALE. Sim (45 runs x 4 desks, A0, seed 7): win 75% -> 77%, first-shop buys
8.5 -> 7.0, buys per run -16%.
usage: patch_052f.py in out"""
import sys, re
SRC, OUT = sys.argv[1], sys.argv[2]
s = open(SRC, encoding="utf-8").read()
def rep(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit("expected %d, got %d: %s" % (n, c, a[:160]))
    s = s.replace(a, b)
rep('gameVersion:"0.52e"', 'gameVersion:"0.52f"')
m = re.findall(r'const VERSION *= *"0\.52e"', s); assert len(m)==1
s = s.replace(m[0], m[0].replace("0.52e","0.52f"))
rep('const SHOP_PRICE_SCALE = 0.8;', 'const SHOP_PRICE_SCALE = 1.04;  // v0.52f: x1.3 (was 0.8) so early shops force choices; v3a set 0.8')
rep('const TARGET_SCALE = 1.04;', 'const TARGET_SCALE = 0.936;  // v0.52f: x0.9 (was 1.04) to offset the pricier shop')
open(OUT, "w", encoding="utf-8").write(s)
print("wrote", OUT)
