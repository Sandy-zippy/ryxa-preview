"""Site fixes from the 7 Dec 2026 store review (idempotent; run from the repo root after any rebuild):
- p-*.html: the 'What is in the vial' spec table collapsed to one letter per line on desktop, because the
  section's .spec class also matched the vial-diagram .spec rule (430px column, 640px max width)
- shop.html: short hero; 2 columns on phones; each family's sold-out list folds into one 'Sold out for now' line you open
- c-*.html: the buy button under the intro shows the 1-vial price, not the 10+ price"""
import glob, re

MARK = '<style id="rx-fix-1207">'
CSS_P = MARK + ('.two.spec{display:grid;grid-template-columns:.9fr 1.4fr;max-width:none;margin-left:0;margin-right:0;align-items:start}'
                '.two.spec dd{min-width:0;overflow-wrap:anywhere}'
                '@media (max-width:860px){.two.spec{grid-template-columns:1fr}}</style>')
for f in glob.glob('p-*.html'):
    s = open(f, encoding='utf-8').read()
    if MARK not in s and 'class="two spec"' in s:
        s = s.replace('</head>', CSS_P + '</head>', 1)
        open(f, 'w', encoding='utf-8').write(s)

s = open('shop.html', encoding='utf-8').read()
if MARK not in s:
    s = s.replace('<h1>Research peptides in Canada.<span>Four families. Every price in the open.</span></h1><p class="lede">Every vial ships from Vancouver, tested lot by lot. Cheaper at 5 and at 10, and the same price for everyone.</p>',
                  '<h1>Shop all 19.<span>Cheaper at 5 and at 10.</span></h1><p class="lede">Tested lot by lot. Shipped from Vancouver.</p>')
    s = s.replace('</head>', MARK.replace('rx-fix-1207', 'rx-fix-1207h') + '@media (max-width:860px){.shoph .trio{display:none}.shoph .w{padding-top:28px;padding-bottom:20px;min-height:0}}</style></head>', 1)
    s = s.replace("'<div class=\"sold\"><h3>Sold out for now<span>'+so.length+'</span></h3>",
                  "'<details class=\"sold\"><summary class=\"soldh\"><h3>Sold out for now<span>'+so.length+'</span></h3><em>Join a waitlist</em></summary>")
    s = s.replace("</details></li>').join('')+'</ul></div>':'')", "</details></li>').join('')+'</ul></details>':'')")
    s = s.replace("if(d.tagName==='DETAILS'&&d.open){", "if(d.tagName==='DETAILS'&&d.open&&!d.classList.contains('sold')){")
    s = s.replace("<h3>Sold out for now<span>'+so.length+'</span></h3><em>", "<h3>Sold out for now<span>'+so.length+' other '+(so.length>1?'sizes and compounds':'item')+'</span></h3><em>")
    s = s.replace('loading="lazy" width="800" height="1000"></div><h3>', 'width="800" height="1000"></div><h3>')
    s = s.replace('</head>', MARK + '@media (max-width:560px){.shelf3{grid-template-columns:1fr 1fr;gap:32px 12px}.it3 .st{height:190px}.it3 h3{font-size:17px}.it3 .pk3{display:none}.it3 .addb{font-size:14px;padding:0 12px;gap:6px}.it3 .addb span:first-child{white-space:nowrap}}'
                  '.soldh h3 span{margin-left:10px;font:400 13px Inter;color:#5d6069}'
                  '.soldh{list-style:none;cursor:pointer;display:flex;align-items:baseline;justify-content:space-between;gap:16px}'
                  '.soldh::-webkit-details-marker{display:none}.soldh h3{margin:0}.soldh em{font-style:normal;font-size:14px;text-decoration:underline;text-underline-offset:4px}'
                  'details.sold[open] .soldh em{display:none}</style></head>', 1)
    open('shop.html', 'w', encoding='utf-8').write(s)

idx = open('index.html', encoding='utf-8').read()
P = {m[0]: (m[1], int(m[2])) for m in re.findall(r'\["([a-z0-9-]+)","([^"]+)","[^"]+","RX-0\d",[^,]+,\[(\d+),', idx)}
for f in glob.glob('c-*.html'):
    slug = f[2:-5]
    if slug not in P: continue
    s = open(f, encoding='utf-8').read()
    name, price = P[slug]
    s2 = re.sub(r'(<p class="acts hcta"[^>]*><a class="btn btn-bone" href="(?:p-[^"]+|price-list[^"]*)">)[^<]*(</a>)',
                lambda m: m.group(1) + (('Buy %s, $%d a vial' if 'href="p-' in m.group(1) else 'See %s on the price list, $%d a vial') % (name, price)) + m.group(2), s)
    s2 = re.sub(r'(<a class="btn btn-ink" href="p-%s\.html">View [^<]*?), from \$\d+(</a>)' % re.escape(slug), r'\g<1>, $%d a vial\g<2>' % price, s2)
    if s2 != s: open(f, 'w', encoding='utf-8').write(s2)
print('ok')
