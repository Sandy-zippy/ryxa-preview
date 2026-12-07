"""Shop-first RYXA home (Dal's feedback 6 Dec 2026): products and prices first, ~75% less copy.
Rebuilds index.html's <main> in place; keeps its head (schema, AEO tags), header, footer and scripts.
Cards come from rx-cards.js/css (one card on home, shop and product pages). Re-run is safe: it keeps the FAQ block it finds.
usage: python3 _shopfirst/home.py ."""
import re, sys, os

repo = sys.argv[1]
name = 'index.html'
src = open(os.path.join(repo, 'index.html'), encoding='utf-8').read()
head, rest = src.split('<main id="main">', 1)
tail = rest[rest.index('</main>'):]
main = rest[:rest.index('</main>')]
i = main.index('Who can buy from RYXA Labs?')
faq = main[main.rfind('<section', 0, i):main.index('</section>', i) + 10].replace('<details open>', '<details>')
tail = re.sub(r"<script>\n\(function\(\)\{const (?:g=document\.getElementById\('sfg'\)|F=).*?</script>\n", '', tail, flags=re.S)

FEAT = ['bpc-157', 'tb-500', 'retatrutide', 'ghk-cu']
FAMS = [('rx-01', 'Repair & recovery', 6, 'bpc-157'), ('rx-02', 'Metabolic & longevity', 7, 'retatrutide'),
        ('rx-03', 'Cognitive', 3, 'semax'), ('rx-04', 'Aesthetic & wellness', 3, 'ghk-cu')]

CSS = """<style>
.sf-hero{background:var(--ink);color:var(--bone);overflow:hidden}
.sf-hero .w{display:grid;grid-template-columns:1.05fr 1fr;gap:48px;align-items:center;padding:48px var(--pad) 56px;min-height:0}
.sf-hero h1{font:700 clamp(36px,4.2vw,60px)/1.02 Archivo;font-stretch:112%;letter-spacing:-.02em}
.sf-hero h1 span{display:block;font-weight:300;color:var(--silver)}
.sf-hero p.l{margin:18px 0 26px;font-size:18px;color:#c9c7c2;max-width:440px}
.sf-hero .acts{display:flex;gap:12px;flex-wrap:wrap}
.sf-shop{background:var(--bone);color:var(--ink);padding:56px var(--pad) 64px}
.sf-top{display:flex;justify-content:space-between;align-items:flex-end;gap:18px;margin-bottom:22px}
.sf-top h2{font:700 clamp(28px,3vw,40px)/1 Archivo;font-stretch:112%;position:static}
.sf-top h2 span{display:block;font-weight:300;color:#8a8d94}
.sf-top a{white-space:nowrap;color:var(--ink);font:600 15px Inter;text-underline-offset:4px}
.sf-more{margin-top:28px;text-align:center}.sf-more .btn{min-width:240px}
.foot .ftrust{display:none}
.sf-fam{background:#fff;color:var(--ink);padding:48px var(--pad)}
.sf-trust{background:var(--graphite);color:var(--bone);display:grid;grid-template-columns:repeat(4,minmax(0,1fr));padding:0 var(--pad);border-top:1px solid #2a2c31}.sf-trust span{padding:20px 20px 20px 0;font-size:14px;color:var(--silver)}.sf-trust span+span{padding-left:20px;border-left:1px solid #2a2c31}.sf-trust b a{color:inherit;text-underline-offset:3px}.sf-trust b{display:block;color:var(--bone);font-weight:600;margin-bottom:2px}
@media (max-width:860px){.sf-trust{grid-template-columns:1fr 1fr}.sf-trust span{padding:14px 12px 14px 0!important;border-left:0!important;font-size:13px}}
.sf-fam ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}
.sf-fam li a{display:block;position:relative;background:var(--ink);color:var(--bone);border-radius:6px;padding:22px 20px;height:200px;overflow:hidden;text-decoration:none;transition:background .15s}
.sf-fam li a span{position:relative;z-index:1;display:block;max-width:60%}
.sf-fam li a:hover{background:var(--graphite)}
.sf-fam b{font:700 19px/1.15 Archivo;font-stretch:108%;display:block}.sf-fam small{display:block;margin-top:6px;font:400 13px 'IBM Plex Mono',monospace;color:var(--silver)}
.sf-fam li a img{position:absolute;right:44px;bottom:-4px;height:150px;width:auto;opacity:.95}.sf-fam li a i{position:absolute;left:20px;bottom:18px;font:400 26px Inter;font-style:normal;color:#9AA8CF;transition:transform .15s}.sf-fam li a:hover i{transform:translateX(4px)}.sf-fam li a{height:150px!important;border-top:3px solid #9AA8CF}
.sf-proof{background:var(--ink);color:var(--bone);padding:56px var(--pad);display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:32px}
.sf-proof h3{font:700 20px Archivo;font-stretch:108%}.sf-proof p{margin:10px 0 0;color:#c9c7c2;font-size:15px;max-width:34ch}
.sf-proof a{color:var(--bone);display:inline-block;margin-top:12px;font:600 14px Inter;text-underline-offset:4px}
.sf-ladder{background:var(--bone);border-bottom:1px solid #e7e4dd;padding:28px var(--pad);display:grid;grid-template-columns:1.2fr repeat(3,1fr);gap:24px;align-items:center;color:var(--ink)}
.sf-ladder h3{font:700 22px Archivo;font-stretch:112%}
.sf-ladder h3 span{display:block;font-weight:300;color:#8a8d94}
.sf-ladder div{font:500 15px Inter}.sf-ladder div strong{display:block;font:600 26px 'IBM Plex Mono',monospace}
.sf-ladder div small{color:#6c6f76;font-size:13px}
@media (max-width:1100px){.sf-fam ul{grid-template-columns:1fr 1fr}}
@media (max-width:860px){.sf-hero .w{grid-template-columns:1fr;padding-top:32px;gap:24px;padding-bottom:36px}.sf-hero .vis{order:2;height:250px;max-width:100%;overflow:visible;justify-content:center}.sf-hero .vis img{margin:0 -34px;height:100%;width:auto}.sf-hero p.l{margin:12px 0 20px;font-size:16px}
.sf-shop,.sf-fam,.sf-proof{padding:40px var(--pad)}.sf-fam ul{gap:10px}.sf-fam li a{padding:16px;height:150px}.sf-fam li a span{max-width:none}.sf-fam li a{height:112px!important}.sf-fam li a span{max-width:none!important}.sf-fam li a img{display:none}.sf-fam li a i{left:auto;right:14px;bottom:10px}
.sf-proof{grid-template-columns:1fr;gap:28px}.sf-ladder{grid-template-columns:1fr 1fr 1fr}.sf-ladder h3{grid-column:1/-1}}
</style>"""

cards = """<script>
(function(){const F=%s,g=document.getElementById('sfg');
g.innerHTML=F.map(s=>P.find(p=>p[0]===s)).filter(p=>p&&p[4]).map(RX_CARD).join('');})();
</script>""" % ('[' + ','.join(f'"{x}"' for x in FEAT) + ']')

tiles = ''.join(f'<li><a href="shop.html#{k}"><span><b>{n.replace("&", "&amp;")}</b><small>{c} compounds</small></span><img src="v/{v}.webp" alt="" loading="lazy" width="800" height="1000"><i aria-hidden="true">&rarr;</i></a></li>'
                for k, n, c, v in FAMS)

body = f"""{CSS}
<section class="sf-hero"><div class="w"><div class="t">
<h1>Research peptides.<span>Tested every lot.</span></h1>
<p class="l">19 compounds, shipped from Vancouver. Every lot is tested before it ships.</p>
<p class="acts"><a class="btn btn-bone" href="shop.html">Shop all 19</a><a class="btn btn-line" href="price-list.html">Price list</a></p>
</div><div class="vis trio" aria-hidden="true"><img src="v/tb-500.webp" alt="" width="800" height="1000"><img src="v/bpc-157.webp" alt="" width="800" height="1000"><img src="v/kpv.webp" alt="" width="800" height="1000"></div></div></section>
<section class="sf-trust"><span><b>Tested lot by lot</b>Purity by HPLC, identity by mass spec</span><span><b>Reports for members</b>Both certificates, free to join</span><span><b>Ships from Vancouver</b>Monday to Thursday, tracked</span><span><b>No border to cross</b>No customs, duty or brokerage</span></section>
<section class="sf-fam"><div class="sf-top"><h2>Shop by family</h2></div><ul>{tiles}</ul></section>
<section class="sf-shop" id="shop"><div class="sf-top"><h2>Featured</h2></div>
<ul class="sf-g" id="sfg"></ul>
<p class="sf-more"><a class="btn btn-ink" href="shop.html">Shop all 19 compounds</a></p>
</section>
"""
body += faq

out = head + '<main id="main">\n' + body + '\n' + tail.replace('</body>', cards + '\n</body>', 1)
open(os.path.join(repo, name), 'w', encoding='utf-8').write(out)
print('ok', len(re.sub('<[^>]+>', ' ', body).split()), 'words in body')
