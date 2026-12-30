#!/usr/bin/env python3
"""Adds the supplier's test report to the 15 products it matches (idempotent).

usage: patch.py <site folder>   Works on any copy of the site. Stops before writing
anything if a page does not look as expected. Data mirrors SupplierReports.php.
Not covered on purpose: GHK-Cu, MOTS-c, CJC-1295 no DAC (report is for another size)
and CJC-1295 with DAC (no report).
"""
import os, sys

A, P, S = 'Amount only, no purity result', 'Amount and purity', 'Sterility only, no amount or purity result'
R = {
 'bpc-157': ('10 mg', '10242025B2', P), 'tb-500': ('10 mg', '10292025T5', P),
 'bpc-157-tb-500': ('10 + 10 mg', '12272025T2', A), 'kpv': ('10 mg', '11012025P4', P),
 'glow': ('70 mg', '03012026G8', A), 'klow': ('80 mg', '12182025E3', A),
 'retatrutide': ('10 mg', '09242026M3', S), 'tesamorelin': ('10 mg', '09242026T8', S),
 'nad': ('500 mg', '11262025G8', A), 'epitalon': ('10 mg', '03032026E10', P),
 'semax': ('10 mg', '10242025S4', P), 'selank': ('10 mg', '10272025S7', P),
 'dsip': ('10 mg', '03012026D9', P), 'mt-2': ('10 mg', '12182025E3', P), 'pt-141': ('10 mg', '09182025P2', P),
}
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
    for slug in R:
        f = os.path.join(root, ('c-' if slug in NOPAGE else 'p-') + slug + '.html')
        s = open(f, encoding='utf-8', newline='').read()
        if OPEN in s:
            i, j = s.index(OPEN), s.index(CLOSE) + len(CLOSE)
            s = s[:i] + s[j:]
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
