#!/usr/bin/env python3
"""Lets every page take products live from the store (idempotent; run from the repo root
after each site rebuild, like _aeo, _bond and _soldout).

- loads /catalog.js (served by the store) before the page's own product list; on github.io
  or if the store is down it 404s and the built-in list is used unchanged
- wraps the built-in lists: const P=RYXA_P([...]), const SOLD=RYXA_SOLD([...])
- photos uploaded in the desk (full URLs) work wherever a vial picture is drawn
- products with no page of their own (new in the desk) link to the price list
"""
import glob, os, re, sys

MARK = '<!--rx-live-->'
SHIM = (MARK + '<script src="catalog.js"></script><script>window.RYXA_P=window.RYXA_P||function(x){return x};'
        'window.RYXA_SOLD=window.RYXA_SOLD||function(x){return x};</script>')

def wrap(s, name, fn):
    key = 'const %s=[' % name
    i = s.find(key)
    if i < 0:
        return s
    j = i + len(key) - 1  # at '['
    depth, k, q = 0, j, None
    while k < len(s):
        c = s[k]
        if q:
            if c == '\\': k += 1
            elif c == q: q = None
        elif c in '"\'': q = c
        elif c == '[': depth += 1
        elif c == ']':
            depth -= 1
            if depth == 0: break
        k += 1
    return s[:i] + 'const %s=%s(' % (name, fn) + s[j:k + 1] + ')' + s[k + 1:]

def main():
    pages = sorted(re.sub(r'^p-|\.html$', '', os.path.basename(f)) for f in glob.glob('p-*.html'))
    pages_js = 'const RYXA_PAGES=' + '[' + ','.join('"%s"' % p for p in pages) + '];'
    changed = 0
    for f in sorted(glob.glob('*.html')):
        s = open(f, encoding='utf-8').read()
        if 'const P=[' not in s or MARK in s:
            continue
        o = s
        anchor = '<script>// Shared catalogue'
        if anchor not in s:
            print('skip (no shared script):', f); continue
        s = s.replace(anchor, SHIM + anchor, 1)
        s = wrap(s, 'P', 'RYXA_P')
        s = wrap(s, 'SOLD', 'RYXA_SOLD')
        s = s.replace('const BY=Object.fromEntries(', pages_js + '\nconst RX_IMG=v=>/\\//.test(v)?v:\'v/\'+v+\'.webp\';\nconst RX_HREF=p=>RYXA_PAGES.includes(p[0])?\'p-\'+p[0]+\'.html\':\'price-list.html#\'+p[3].toLowerCase();\nconst BY=Object.fromEntries(', 1)
        s = s.replace("'v/'+p[4]+'.webp'", 'RX_IMG(p[4])')
        s = s.replace('"v/\'+p[4]+\'.webp"', '"\'+RX_IMG(p[4])+\'"')
        s = s.replace('href="p-\'+p[0]+\'.html"', 'href="\'+RX_HREF(p)+\'"')
        if s != o:
            open(f, 'w', encoding='utf-8').write(s); changed += 1
    print('pages changed:', changed)

if __name__ == '__main__':
    sys.exit(main())
