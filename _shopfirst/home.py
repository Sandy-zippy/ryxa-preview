"""Shop-first RYXA home (Dal's feedback 6 Dec 2026): products and prices first, ~75% less copy.
Rebuilds index.html's <main> in place; keeps its head (schema, AEO tags), header, footer and scripts.
Product photos: ph/<slug>.webp (Blender renders). Re-run is safe: it keeps the FAQ block it finds.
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
tail = re.sub(r"<script>\n\(function\(\)\{const g=document\.getElementById\('sfg'\).*?</script>\n", '', tail, flags=re.S)

FAM = [('all', 'All', None), ('RX-01', 'Repair & recovery', 'var(--amber)'), ('RX-02', 'Metabolic & longevity', 'var(--teal)'),
       ('RX-03', 'Cognitive', 'var(--violet)'), ('RX-04', 'Aesthetic & wellness', 'var(--coral)')]

CSS = """<style>
.sf-hero{background:var(--ink);color:var(--bone)}
.sf-hero .w{display:grid;grid-template-columns:1.05fr 1fr;gap:48px;align-items:center;padding:48px var(--pad) 56px;min-height:0}
.sf-hero h1{font:700 clamp(36px,4.2vw,60px)/1.02 Archivo;font-stretch:112%;letter-spacing:-.02em}
.sf-hero h1 span{display:block;font-weight:300;color:var(--silver)}
.sf-hero p.l{margin:18px 0 26px;font-size:18px;color:#c9c7c2;max-width:440px}
.sf-hero .acts{display:flex;gap:12px;flex-wrap:wrap}

.sf-shop{background:var(--bone);color:var(--ink);padding:56px var(--pad) 64px}
.sf-top{display:flex;flex-direction:column;align-items:flex-start;gap:18px;margin-bottom:22px}
.sf-top h2{font:700 clamp(28px,3vw,40px)/1 Archivo;font-stretch:112%;position:static}
.sf-top h2 span{display:block;font-weight:300;color:#8a8d94}
.sf-f{display:flex;gap:8px;flex-wrap:wrap}
.sf-f button{height:38px;padding:0 14px;border:1px solid #d9d6cf;background:transparent;border-radius:4px;font:500 14px Inter;color:var(--ink);cursor:pointer;display:inline-flex;align-items:center;gap:8px}
.sf-f button i{width:8px;height:8px;border-radius:2px;background:var(--c)}
.sf-f button[aria-pressed=true]{background:var(--ink);color:var(--bone);border-color:var(--ink)}
.sf-g{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;list-style:none;margin:0;padding:0}
.sf-c{background:#fff;border:1px solid #e7e4dd;border-radius:6px;display:flex;flex-direction:column;overflow:hidden;transition:border-color .15s}
.sf-c:hover{border-color:#bdb9b1}
.sf-c a{color:inherit;text-decoration:none;display:flex;flex-direction:column;flex:1}
.sf-c .im{aspect-ratio:4/5;background:var(--imbg,#efede8);display:grid;place-items:center;overflow:hidden}
.sf-c .im img{width:100%;height:100%;object-fit:cover;transform:scale(1.12);transform-origin:50% 54%;transition:transform .25s}.sf-c:hover .im img{transform:scale(1.16)}
.sf-c .bd{padding:14px 14px 0;display:flex;flex-direction:column;gap:4px;flex:1}
.sf-c .nm{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
.sf-c b{font:600 17px Inter}
.sf-c .mg{font:400 13px 'IBM Plex Mono',monospace;color:#6c6f76}
.sf-c .pr{display:flex;align-items:baseline;gap:8px;margin-top:6px}
.sf-c .pr strong{font:600 20px 'IBM Plex Mono',monospace}
.sf-c .pr em{font:400 12.5px Inter;color:#6c6f76;font-style:normal}
.sf-c .chip{align-self:flex-start;margin-top:2px}
.sf-c .btn{margin:14px;height:44px;font-size:15px;flex:none}
.sf-soon{margin-top:22px;font:400 14px Inter;color:#6c6f76}
.sf-soon a{color:var(--ink)}
.sf-ladder{background:#fff;border-top:1px solid #e7e4dd;border-bottom:1px solid #e7e4dd;padding:28px var(--pad);display:grid;grid-template-columns:1.2fr repeat(3,1fr);gap:24px;align-items:center;color:var(--ink)}
.sf-ladder h3{font:700 22px Archivo;font-stretch:112%}
.sf-ladder h3 span{display:block;font-weight:300;color:#8a8d94}
.sf-ladder div{font:500 15px Inter}.sf-ladder div strong{display:block;font:600 26px 'IBM Plex Mono',monospace}
.sf-ladder div small{color:#6c6f76;font-size:13px}
@media (max-width:1100px){.sf-g{grid-template-columns:repeat(3,1fr)}}
@media (max-width:860px){.sf-hero .w{grid-template-columns:1fr;padding-top:32px}.sf-hero .w{gap:24px;padding-bottom:36px}.sf-hero .vis{order:2;height:210px}.sf-hero .vis img{margin:0 -40px}.sf-hero p.l{margin:12px 0 20px;font-size:16px}.sf-c .nm{flex-direction:column;gap:0}
.sf-g{grid-template-columns:1fr 1fr;gap:10px}.sf-c .bd{padding:10px 10px 0}.sf-c b{font-size:15px}.sf-c .pr strong{font-size:17px}.sf-c .pr em{display:none}.sf-c .btn{margin:10px;height:40px;font-size:14px}
.sf-ladder{grid-template-columns:1fr 1fr 1fr}.sf-ladder h3{grid-column:1/-1}.sf-f{overflow-x:auto;flex-wrap:nowrap;width:100%}.sf-f button{flex:none}}
</style>"""

FAMC = {k: c for k, _, c in FAM}
cards = """<script>
(function(){const g=document.getElementById('sfg');const C=%s;
g.innerHTML=P.filter(p=>p[4]).map((p,i)=>{const img=RX_IMG(p[4]);const pr=p[5];
return '<li class="sf-c" data-f="'+p[3]+'"><a href="'+RX_HREF(p)+'"><span class="im"><img src="'+img+'" alt="RYXA Labs '+p[1]+' '+p[2]+' vial" '+(i>7?'loading="lazy" ':'')+'width="800" height="1000"></span><span class="bd"><span class="nm"><b>'+p[1]+'</b><span class="mg">'+p[2]+'</span></span><span class="chip" style="--c:'+C[p[3]]+'">'+p[3]+'</span><span class="pr"><strong>'+money(pr[0])+'</strong><em>'+money(pr[2])+' each for 10+</em></span></span></a><button class="btn btn-ink qa" type="button" data-qa="'+p[0]+'">Add to cart</button></li>'}).join('');
document.querySelectorAll('.sf-f button').forEach(b=>b.onclick=()=>{document.querySelectorAll('.sf-f button').forEach(x=>x.setAttribute('aria-pressed',x===b));
g.querySelectorAll('.sf-c').forEach(c=>c.hidden=b.dataset.f!=='all'&&c.dataset.f!==b.dataset.f)});
})();
</script>""" % ('{' + ','.join(f'"{k}":"{c}"' for k, _, c in FAM if c) + '}')

filters = ''.join(
    f'<button type="button" data-f="{k}" aria-pressed="{str(k == "all").lower()}">' + (f'<i style="--c:{c}"></i>' if c else '') + f'{n}</button>'
    for k, n, c in FAM)

body = f"""{CSS}
<section class="sf-hero"><div class="w"><div class="t">
<h1>Research peptides.<span>Tested every lot.</span></h1>
<p class="l">19 compounds, shipped from Vancouver. Every lot comes with its own lab report.</p>
<p class="acts"><a class="btn btn-bone" href="#shop">Shop all 19</a><a class="btn btn-line" href="price-list.html">Price list</a></p>
</div><div class="vis trio" aria-hidden="true"><img src="v/tb-500.webp" alt="" width="800" height="1000"><img src="v/bpc-157.webp" alt="" width="800" height="1000"><img src="v/kpv.webp" alt="" width="800" height="1000"></div></div></section>
<section class="sf-shop" id="shop"><div class="sf-top"><h2>Shop<span>19 compounds</span></h2><div class="sf-f" role="group" aria-label="Filter by family">{filters}</div></div>
<ul class="sf-g" id="sfg"></ul>
</section>
<section class="sf-ladder"><h3>Buy more, pay less.<span>Every compound gets cheaper per vial.</span></h3><div><strong>$85</strong><small>1 to 4 vials of BPC-157</small></div><div><strong>$80</strong><small>each for 5 or more</small></div><div><strong>$75</strong><small>each for 10 or more</small></div></section>
"""
body += faq

out = head + '<main id="main">\n' + body + '\n' + tail.replace('</body>', cards + '\n</body>', 1)
open(os.path.join(repo, name), 'w', encoding='utf-8').write(out)
print('ok', len(re.sub('<[^>]+>', ' ', body).split()), 'words in body')
