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
    s = s.replace("<h3>Sold out for now<span>'+so.length+'</span></h3><em>", "<h3>Waitlist<span>'+so.length+' more '+(so.length>1?'sizes and compounds coming':'coming')+'</span></h3><em>")
    s = s.replace('loading="lazy" width="800" height="1000"></div><h3>', 'width="800" height="1000"></div><h3>')
    s = s.replace('</head>', MARK + '.famb{grid-template-columns:1fr!important;gap:24px;padding-top:clamp(40px,5vw,64px)}.famb header{position:static;display:flex;align-items:baseline;gap:14px;flex-wrap:wrap}'
                  '.famb header h2{margin-top:0}.famb header h2 span{display:inline;margin-left:10px}.famb header p{display:none}'
                  '@media (min-width:1001px){.shelf3{grid-template-columns:repeat(4,minmax(0,1fr))}}'
                  '@media (max-width:560px){.shelf3{grid-template-columns:1fr 1fr;gap:32px 12px}.it3 .st{height:190px}.it3 h3{font-size:17px}.it3 .pk3{display:none}.it3 .addb{font-size:14px;padding:0 12px;gap:6px}.it3 .addb span:first-child{white-space:nowrap}}'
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
    # one label everywhere (round 5): "Buy X, $P a vial" / "See X on the price list, $P a vial"
    s2 = re.sub(r'(<a class="btn btn-ink" href="p-%s\.html">)View ([^<]*?), \$(\d+) a vial(</a>)' % re.escape(slug), r'\g<1>Buy \g<2>, $\g<3> a vial\g<4>', s2)
    s2 = re.sub(r'(<a class="btn btn-ink" href="price-list\.html">See [^<]*? on the price list), from \$\d+(</a>)', r'\g<1>, $%d a vial\g<2>' % price, s2)
    if s2 != s: open(f, 'w', encoding='utf-8').write(s2)
print('ok')

# ---- product pages: everything below the buy box folds into one 'Details' list (judge: page too long)
PMARK = '<!--rx-pdet-->'
PCSS = ('<style id="rx-pdet">.pdet .acc{max-width:1100px}.pdet details{border-top:1px solid var(--line-i)}.pdet details:last-child{border-bottom:1px solid var(--line-i)}'
        '.pdet summary{list-style:none;cursor:pointer;display:flex;justify-content:space-between;align-items:center;gap:16px;padding:22px 0;font:700 clamp(20px,2vw,26px)/1.2 Archivo,sans-serif;font-stretch:112%}'
        '.pdet summary::-webkit-details-marker{display:none}.pdet summary::after{content:"+";font:300 30px/1 Inter;color:var(--silver)}.pdet details[open] summary::after{content:"\\2212"}'
        '.pdet .bd{padding:4px 0 36px}.pdet .bd .two{display:block}.pdet .bd .two.spec{border-top:0!important;padding-top:0!important;margin-top:0!important}'
        '.pdet .bd .qa{border-top:0}</style>')


def h2text(h):
    t = re.sub(r'<span>.*?</span>', '', h)
    return re.sub(r'<[^>]+>', '', t).strip().rstrip('.')


for f in glob.glob('p-*.html'):
    s = open(f, encoding='utf-8').read()
    if PMARK in s or '<section class="sec bone"><div class="two"><h2>Before you add it' not in s: continue
    a = s.index('<section class="sec bone"><div class="two"><h2>Before you add it')
    b = s.index('</section>', a) + 10
    sec2 = s[a:b]
    c = s.index('<section class="sec ink">', b); d = s.index('</section>', c) + 10
    coa = s[c:d]
    e = s.index('<section class="sec ink"><h2>What happens', d); g = s.index('</section>', e) + 10
    steps = s[e:g]
    qa_part, spec_part = sec2.split('<div class="two spec"', 1)
    spec_part = '<div class="two spec"' + spec_part
    spec_part = spec_part[:spec_part.rindex('</section>')]
    items = []
    for title, html in (('What is in the vial', spec_part), ('How every lot is tested', coa), ('Before you add it', qa_part), ('What happens after you order', steps)):
        body = re.sub(r'<h2>.*?</h2>', '', html, count=1, flags=re.S)
        body = re.sub(r'^<section[^>]*>', '', body).replace('</section>', '')
        items.append(f'<details><summary>{title}</summary><div class="bd">{body}</div></details>')
    new = f'{PMARK}<section class="sec ink pdet"><div class="acc">' + ''.join(items) + '</div></section>'
    s = s[:a] + new + s[b:c] + s[d:e] + s[g:]
    s = s.replace('</head>', PCSS + '</head>', 1)
    open(f, 'w', encoding='utf-8').write(s)

# ---- family badges and dots on the core palette (judge: four accent colours read off-brand)
FMARK = '<style id="rx-fam">'
FCSS = FMARK + ':root{--amber:#9AA8CF;--teal:#9AA8CF;--violet:#9AA8CF;--coral:#9AA8CF}</style>'
for f in glob.glob('*.html'):
    s = open(f, encoding='utf-8').read()
    if FMARK in s or '</head>' not in s: continue
    open(f, 'w', encoding='utf-8').write(s.replace('</head>', FCSS + '</head>', 1))
