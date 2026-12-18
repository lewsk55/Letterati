#!/usr/bin/env python3
"""Scope the header drafts under :root[data-hud=...] so both can ship side by side.
usage: build_header_css.py > header_052e.css"""
import re, os
D = os.path.join(os.path.dirname(__file__), "..", "drafts", "header_options")
def scope(css, key):
    out = []
    for mo in re.finditer(r'([^{}]+)\{([^{}]*)\}', re.sub(r'/\*.*?\*/', '', css, flags=re.S)):
        sels = [x.strip() for x in mo.group(1).split(',') if x.strip()]
        ns = []
        for x in sels:
            if x.startswith(':root[data-theme="dark"]'):
                ns.append(x.replace(':root[data-theme="dark"]', ':root[data-theme="dark"][data-hud="%s"]' % key, 1))
            else:
                ns.append(':root[data-hud="%s"] %s' % (key, x))
        out.append(','.join(ns) + '{' + mo.group(2).strip() + '}')
    return '\n'.join(out)
common = open(os.path.join(D, "common.css")).read()
print('/* ---- v0.52e header styles, switchable in the pause menu (data-hud="paper" | "card") ---- */')
print('/* Paper (option A): no band, ink on the page, the progress bar is the hero */')
print(scope(common + open(os.path.join(D, "a.css")).read(), "paper"))
print('/* Scorecard (option D): status row and score as outlined cards */')
print(scope(common + open(os.path.join(D, "d.css")).read(), "card"))
