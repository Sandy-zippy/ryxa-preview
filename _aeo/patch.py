"""AEO/SEO patch for the RYXA guides (30 Nov 2026).
Idempotent: safe to run again after any rebuild of the site. Run from the repo root:
    python3 _aeo/patch.py
Folder starts with "_" so GitHub Pages (Jekyll) does not publish it."""
import re, json, glob, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..')
PUB, MOD = '2026-11-29', '2026-11-30'
PUB_T, MOD_T = '29 Nov 2026', '30 Nov 2026'
BASE = 'https://ryxalabs.com/'

GUIDES = sorted(f for f in glob.glob('*.html') if '"@type": "Article"' in open(f).read() or '"@type": "BlogPosting"' in open(f).read())

ICH = ('https://www.fda.gov/regulatory-information/search-fda-guidance-documents/q2r2-validation-analytical-procedures',
       'Q2(R2) Validation of Analytical Procedures', 'ICH guideline, published by the US FDA. How HPLC and other test methods are shown to be accurate.')
HCADV = ('https://recalls-rappels.canada.ca/en/alert-recall/think-twice-injecting-peptides-bought-online-unauthorized-products-can-seriously-harm',
         'Think twice before injecting peptides bought online', 'Health Canada public advisory, 9 April 2026.')
HCCON = ('https://recalls-rappels.canada.ca/en/alert-recall/health-canada-warns-about-contaminated-unauthorized-injectable-peptides-and-non',
         'Health Canada warns about contaminated unauthorized injectable peptides', 'Health Canada public advisory, 2026. Why a purity result is not a sterility result.')
GMP = ('https://www.canada.ca/en/health-canada/services/drugs-health-products/compliance-enforcement/good-manufacturing-practices/guidance-documents/gmp-guidelines-0001/document.html',
       'Good manufacturing practices guide for drug products (GUI-0001)', 'Health Canada. How lots and batch records are defined and traced.')
TEMP = ('https://www.canada.ca/en/health-canada/services/drugs-health-products/compliance-enforcement/good-manufacturing-practices/guidance-documents/guidelines-temperature-control-drug-products-storage-transportation-0069.html',
        'Guidelines for environmental control of drugs during storage and transportation (GUI-0069)', 'Health Canada. Temperature, light and moisture during storage and shipping.')
INTERAC = ('https://www.interac.ca/en/interac-e-transfer-help/', 'Interac e-Transfer help topics', 'Interac Corp. How e-Transfers are sent, received and secured.')
FCAC = ('https://www.canada.ca/en/financial-consumer-agency/services/payment/digital-currency.html', 'Crypto assets', 'Financial Consumer Agency of Canada. What to know before paying with crypto.')
def pc(cid, name): return (f'https://pubchem.ncbi.nlm.nih.gov/compound/{cid}', f'{name}, PubChem CID {cid}', 'US National Library of Medicine compound record.')

SOURCES = {
 'glow-and-klow-blends.html': [pc(73587,'GHK-Cu'), pc(9941957,'BPC-157'), pc(16132341,'TB-500'), pc(125672,'KPV')],
 'how-lot-numbers-work.html': [GMP],
 'how-to-read-a-coa.html': [ICH, HCCON],
 'how-to-spot-a-fake-coa.html': [ICH, HCADV],
 'paying-by-e-transfer-or-crypto.html': [INTERAC, FCAC],
 'purity-vs-net-peptide-content.html': [ICH],
 'storing-freeze-dried-peptides.html': [TEMP],
 'what-98-percent-purity-means.html': [ICH],
 'when-your-parcel-arrives.html': [TEMP],
 'winter-shipping.html': [TEMP],
}
TITLES = {
 'how-to-spot-a-fake-coa.html': 'Fake peptide COA: how to spot one',
 'storing-freeze-dried-peptides.html': 'Storing freeze-dried peptides in a sealed vial',
 'where-to-go-for-peptide-advice.html': 'Peptide advice in Canada: where to go',
 'canadian-vs-imported-peptides.html': 'Canadian vs imported peptides: what changes at the border',
 'when-your-parcel-arrives.html': 'Peptide parcel arrived: what to check',
 'how-to-check-a-peptide-supplier.html': 'Peptide supplier check in five minutes',
 'how-lot-numbers-work.html': 'Peptide lot numbers: how they work',
 'how-the-price-list-works.html': 'Peptide price list: how it works',
}
COMPARE = {
 'canadian-vs-imported-peptides.html': ('whether the parcel crosses a border, what gets added to the price, transit time, how it ships, whether it can be stopped, and whether the powder differs',
    'RYXA ships only from inside Canada, so we have an interest in this answer.'),
 'cjc-1295-dac-vs-no-dac.html': ('the shared sequence, what the DAC addition is, how the two differ, how to tell which one is on your label, and a side-by-side table',
    'RYXA sells both, so neither one earns us more.'),
 'purity-vs-net-peptide-content.html': ('what each number measures, how they relate, what the amount on a label means, and a worked example',
    'These are the numbers on our own certificates.'),
 'semax-vs-selank.html': ('origin, what each compound is, a side-by-side table, and what the two share',
    'RYXA sells both, so neither one earns us more.'),
}
FIGS = {
 'ghk-cu-copper-peptide.html': [('v/ghk-cu.webp','RYXA Labs GHK-Cu 50 mg vial')],
 'kpv-three-amino-acids.html': [('v/kpv.webp','RYXA Labs KPV 10 mg vial')],
 'nad-is-not-a-peptide.html': [('v/nad.webp','RYXA Labs NAD+ 500 mg vial')],
 'glow-and-klow-blends.html': [('v/glow.webp','RYXA Labs GLOW 70 mg vial'),('v/klow.webp','RYXA Labs KLOW 80 mg vial')],
 'semax-vs-selank.html': [('v/semax.webp','RYXA Labs Semax 10 mg vial'),('v/selank.webp','RYXA Labs Selank 10 mg vial')],
 'cjc-1295-dac-vs-no-dac.html': [('v/cjcdac-5mg.webp','RYXA Labs CJC-1295 with DAC 5 mg vial'),('v/cjc-1295-no-dac.webp','RYXA Labs CJC-1295 no DAC 10 mg vial')],
}
# (file, anchor-after regex, html to insert)
LINKS = [
 ('how-to-read-a-coa.html', r'(<h2 id="flags">Red flags</h2><ul>.*?</ul>)', '<p data-aeo="l">Seen a certificate that looks off? Here is <a href="how-to-spot-a-fake-coa.html">how to spot a fake peptide COA</a>.</p>'),
 ('what-a-coa-proves.html', r'(?=<h2 id="sources">)', '<p data-aeo="l">A certificate can also be forged. Read <a href="how-to-spot-a-fake-coa.html">the signs of a fake COA</a>.</p>'),
 ('how-to-check-a-peptide-supplier.html', r'(?=<h2 id="sources">)', '<p data-aeo="l">Step one is the certificate. Use our <a href="how-to-spot-a-fake-coa.html">fake COA checklist</a>.</p>'),
 ('glow-and-klow-blends.html', r'(<h2 id="klow">[^<]*</h2><p>.*?</p>)', '<p data-aeo="l">The extra compound in KLOW is KPV. Read <a href="kpv-three-amino-acids.html">what KPV is, three amino acids</a>.</p>'),
 ('c-kpv.html', r'(<h2 id="structure">Structure</h2><p>.*?</p>)', '<p data-aeo="l">The longer guide: <a href="kpv-three-amino-acids.html">KPV, the three-amino-acid peptide</a>.</p>'),
 ('p-kpv.html', r'(<div><dt>CAS number</dt><dd class="mono">[^<]*</dd></div>)', '<div data-aeo="l"><dt>Guide</dt><dd><a href="kpv-three-amino-acids.html">KPV explained</a></dd></div>'),
]
CSS = ('<style data-aeo="css">.byline{font:500 13px/1.4 "IBM Plex Mono",ui-monospace,monospace;color:inherit;opacity:.72;margin-top:14px;letter-spacing:.02em}'
       '.hwc{border:1px solid currentColor;border-color:rgba(35,55,102,.35);border-left:3px solid #233766;border-radius:8px;padding:16px 18px;margin:0 0 28px}'
       '.hwc b{display:block;font-family:"Archivo",system-ui,sans-serif;font-stretch:125%;margin-bottom:6px}.hwc p{margin:0}'
       '.vfig{display:flex;gap:12px;justify-content:center;background:#121316;border-radius:8px;padding:18px;margin:0 0 28px}'
       '.vfig img{height:clamp(180px,30vw,280px);width:auto;max-width:48%;object-fit:contain}.vfig figcaption{display:none}</style>')

def src_html(items):
    lis = ''.join(f'<li><a href="{u}" rel="noopener nofollow">{n}</a>. {d}</li>' for u, n, d in items)
    return f'<h2 id="sources" data-aeo="s">Sources</h2><ul>{lis}</ul>'

changed = []
for f in GUIDES + ['c-kpv.html', 'p-kpv.html']:
    t = o = open(f).read()
    is_guide = f in GUIDES
    if is_guide:
        # 1. schema: Article -> BlogPosting with dates
        def fix(m):
            j = json.loads(m.group(1))
            if j.get('@type') in ('Article', 'BlogPosting'):
                j['@type'] = 'BlogPosting'; j['datePublished'] = PUB; j['dateModified'] = MOD
                j['author'] = {'@type': 'Organization', 'name': 'RYXA Labs research desk', 'url': BASE + 'research.html'}
                if f in FIGS: j['image'] = [BASE + p for p, _ in FIGS[f]] + [BASE + 'a/share.jpg']
                sec = re.search(r'<h2 id="sources"[^>]*>Sources</h2><ul>(.*?)</ul>', t, re.S)
                if sec: j['citation'] = list(dict.fromkeys(re.findall(r'href="(https?://[^"]+)"', sec.group(1))))
                return '<script type="application/ld+json">' + json.dumps(j, ensure_ascii=False) + '</script>'
            return m.group(0)
        t = re.sub(r'<script type="application/ld\+json">(.*?)</script>', fix, t, flags=re.S)
        # 2. visible dates under the lede
        if 'class="byline"' not in t:
            t = re.sub(r'(<p class="lede">.*?</p>)', r'\1' + f'<p class="byline">Published <time datetime="{PUB}">{PUB_T}</time> · Updated <time datetime="{MOD}">{MOD_T}</time> · RYXA Labs research desk</p>', t, count=1, flags=re.S)
        # css
        if 'data-aeo="css"' not in t: t = t.replace('</head>', CSS + '</head>', 1)
        # 3. sources
        if f in SOURCES and 'id="sources"' not in t:
            block = src_html(SOURCES[f])
            if '<h2 id="faq">' in t: t = t.replace('<h2 id="faq">', block + '<h2 id="faq">', 1)
            else: t = t.replace('<div class="how">', block + '<div class="how">', 1)
        # 4. how we compared
        if f in COMPARE and 'class="hwc"' not in t:
            crit, interest = COMPARE[f]
            box = (f'<div class="hwc"><b>How we compared</b><p>Criteria: {crit}. Facts come from the sources listed on this page. '
                   f'Checked {MOD_T}. {interest} There are no affiliate links on this page.</p></div>')
            t = re.sub(r'(<div class="kt">.*?</div>)', r'\1' + box, t, count=1, flags=re.S)
        # 5. own vial photos
        if f in FIGS and 'class="vfig"' not in t:
            imgs = ''.join(f'<img src="{p}" alt="{a}" width="800" height="1000" loading="lazy">' for p, a in FIGS[f])
            cap = ' and '.join(a.replace('RYXA Labs ', '') for _, a in FIGS[f])
            fig = f'<figure class="vfig">{imgs}<figcaption>{cap}</figcaption></figure>'
            t = re.sub(r'(<div class="kt">.*?</div>)', r'\1' + fig, t, count=1, flags=re.S)
        # 6. keyword-first titles (<title> and og/twitter titles only; the H1 keeps the approved copy)
        if f in TITLES:
            new = TITLES[f] + ' | RYXA Labs'
            t = re.sub(r'<title>[^<]*</title>', f'<title>{new}</title>', t, count=1)
            t = re.sub(r'(property="og:title" content=")[^"]*', r'\g<1>' + new, t)
            t = re.sub(r'(name="twitter:title" content=")[^"]*', r'\g<1>' + new, t)
    # 7. internal links
    for lf, pat, ins in LINKS:
        if lf == f and ins.split('>')[0] + '>' not in t and ins not in t:
            t2 = re.sub(pat, (r'\1' if pat.startswith('(<') else '') + ins.replace('\\', '\\\\'), t, count=1, flags=re.S)
            if t2 == t: print('LINK NOT PLACED', f, file=sys.stderr)
            t = t2
    if is_guide and 'id="sources"' in t and 'Checked against' not in t:
        t = t.replace(' · RYXA Labs research desk</p>', ' · RYXA Labs research desk · Checked against the <a href="#sources">primary sources</a> below</p>', 1)
    if t != o:
        open(f, 'w').write(t); changed.append(f)

# 8. robots.txt: name the AI crawlers explicitly
BOTS = ['GPTBot','OAI-SearchBot','ChatGPT-User','PerplexityBot','Perplexity-User','ClaudeBot','Claude-SearchBot','Claude-User','Google-Extended','Googlebot','Bingbot','Applebot','Applebot-Extended','Amazonbot','DuckAssistBot','CCBot']
rules = 'Allow: /\nDisallow: /cart.html\nDisallow: /checkout.html\n'
robots = 'User-agent: *\n' + rules + ''.join(f'\nUser-agent: {b}\n' + rules for b in BOTS) + '\nSitemap: https://ryxalabs.com/sitemap.xml\n'
if open('robots.txt').read() != robots: open('robots.txt', 'w').write(robots); changed.append('robots.txt')

# 9. sitemap lastmod for changed pages
sm = open('sitemap.xml').read(); sm0 = sm
for f in changed:
    if f.endswith('.html'):
        sm = re.sub(r'(<loc>' + re.escape(BASE + f) + r'</loc>\s*<lastmod>)[^<]*', r'\g<1>' + MOD, sm)
if sm != sm0: open('sitemap.xml', 'w').write(sm); changed.append('sitemap.xml')
print(len(changed), 'files changed'); print(' '.join(changed))
