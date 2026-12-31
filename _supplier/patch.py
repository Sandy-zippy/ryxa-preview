#!/usr/bin/env python3
"""Puts the test reports listed in R on their pages, and takes any other report block off (idempotent).

usage: patch.py <site folder>   Works on any copy of the site. Stops before writing
anything if a page does not look as expected. R mirrors SupplierReports.php.
R is empty: the first set was taken down and RYXA is sending new reports.
"""
import glob, os, sys

A, P, S = 'Amount only, no purity result', 'Amount and purity', 'Sterility only, no amount or purity result'
R = {}  # slug: (size, batch, covers). The first 15 were taken down on 31 Dec 2026; new reports go here.
NOPAGE = ('mt-2', 'pt-141')  # no product page: the report goes on the compound page
OPEN, CLOSE = '<!--rx-supplier-->', '<!--/rx-supplier-->'

def block(slug):
    size, batch, covers = R[slug]
    rows = [('Supplier', 'MyPurePeptide', ''), ('Tested by', 'Janoshik', ''), ('Supplier batch', batch, ' class="mono"'),
            ('Vial size tested', size, ' class="mono"'), ('What it covers', covers, '')]
    dl = ''.join('<div><dt>%s</dt><dd%s>%s</dd></div>' % (k, c, v) for k, v, c in rows)
    return (OPEN + '<section class="sec bone rule" id="supplier-report"><div class="two"><h2>Supplier&rsquo;s test report.<span>In our supplier&rsquo;s name.</span></h2>'
            '<div><dl class="dl one">' + dl + '</dl>'
            '<p style="margin:24px 0;max-width:60ch">This is MyPurePeptide&rsquo;s report for its batch ' + batch + '. Your vial may come from a different lot, so check the number on your label.</p>'
            '<a class="btn btn-ink" href="members.html?report=' + slug + '#join">Open the report</a>'
            '<p class="note" style="margin-top:14px">For members. Free to join.</p></div></div></section>' + CLOSE)

JS_CALL = "        if (q === 'ok') sec.scrollIntoView();\n"
JS_FN = "  /* The member's RYXA Bond:"
JS = '''  /* Reports issued to our supplier for its own batches. Listed apart from RYXA lots. */
  function supplierReports(after) {
    call('/supplier-reports').then(function (c) {
      if (!c.ok || !Array.isArray(c.json) || !c.json.length) return;
      var sec = document.createElement('section');
      sec.className = 'sec';
      sec.id = 'supplier-reports';
      sec.innerHTML = '<div class="head"><h2>Supplier test reports.<span>In our supplier\\u2019s name.</span></h2></div>' +
        '<p>These reports belong to our supplier and cover the batch shown. Your vial may come from a different lot, so check the number on your label.</p>' +
        '<ul style="list-style:none;padding:0;margin:24px 0 0">' + c.json.map(function (x) {
          return '<li id="supplier-' + esc(x.slug) + '" style="display:flex;flex-wrap:wrap;gap:8px 24px;justify-content:space-between;align-items:center;padding:16px 0;border-top:1px solid rgba(128,130,136,.35)"><span><b>' + esc(x.product) + '</b><br>' +
            esc(x.supplier) + ', batch <span class="mono">' + esc(x.batch) + '</span>. Tested by ' + esc(x.lab) + '. ' + esc(x.covers) + '.</span>' +
            '<a href="' + API + '/supplier-reports/' + encodeURIComponent(x.slug) + '/file" target="_blank" rel="noopener">Open report</a></li>';
        }).join('') + '</ul>';
      after.parentNode.insertBefore(sec, after.nextSibling);
      var want = new URLSearchParams(location.search).get('report');
      var row = want && document.getElementById('supplier-' + want);
      if (row) row.scrollIntoView({ block: 'center' });
    });
  }

'''

def once(s, a, f):
    if s.count(a) != 1:
        sys.exit('%s: expected one %r, found %d. Nothing written.' % (f, a[:60], s.count(a)))

def main(root):
    out = {}
    for f in sorted(glob.glob(os.path.join(root, '[pc]-*.html'))):
        s = open(f, encoding='utf-8', newline='').read()
        if OPEN in s:
            once(s, OPEN, f); once(s, CLOSE, f)
            i, j = s.index(OPEN), s.index(CLOSE) + len(CLOSE)
            out[f] = s[:i] + s[j:]
    for slug in R:
        f = os.path.join(root, ('c-' if slug in NOPAGE else 'p-') + slug + '.html')
        s = out.get(f) or open(f, encoding='utf-8', newline='').read()
        a = ('<section class="sec ink"><div class="two"><h2>About ' if slug in NOPAGE
             else '<section class="sec bone"><div class="head"><h2>Also in ')
        once(s, a, f)
        out[f] = s.replace(a, block(slug) + a)
    f = os.path.join(root, 'store.js')
    s = open(f, encoding='utf-8', newline='').read()
    if 'function supplierReports(' not in s:
        once(s, JS_CALL, f); once(s, JS_FN, f)
        s = s.replace(JS_CALL, JS_CALL + '        supplierReports(sec);\n').replace(JS_FN, JS + JS_FN)
        out[f] = s
    for f, s in out.items():
        open(f, 'w', encoding='utf-8', newline='').write(s)
    print('files written:', len(out))

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
