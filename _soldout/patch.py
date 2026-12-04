"""Shop: list every compound beyond the launch 19 as 'Sold out' with a notify-me box (Rochelle, WhatsApp 2 Dec).
Reads the backend catalog seed so slugs match /notify. Idempotent."""
import json, re, sys
seed = sys.argv[1]
d = json.load(open(seed))
rows = []
for p in d['products']:
    if p['status'] == 'live':
        continue
    m = re.match(r'^(.*?) (\d[\d.,]*\s*mg)$', p['name'])
    name, st = (m.group(1), m.group(2)) if m else (p['name'], p.get('strength', ''))
    rows.append([p['slug'], name, st, p['family']])
SOLD = 'const SOLD=' + json.dumps(rows, separators=(',', ':')) + ';'
s = open('shop.html').read()
s = re.sub(r'const (SOON|SOLD)=\[.*?\];', lambda _: SOLD, s, count=1)
s = s.replace('so=SOON.filter(s=>s[1]===f[0])', 'so=SOLD.filter(s=>s[3]===f[0])')
old_soon = """ (so.length?'<p class="next"><b>'+so.map(s=>s[0]).join(' and ')+(so.length>1?' are next.':' is next.')+'</b><a href="members.html">Join the list to hear first</a></p>':'')+'</div></section>'}).join('');"""
new_soon = """ (so.length?'<div class="sold"><h3>Sold out for now<span>'+so.length+'</span></h3><p>Leave your email on any of these. We write once, the day it is back or opens for preorder.</p><ul>'+so.map(s=>'<li><details><summary><span class="cn"><b>'+s[1]+'</b> <small>'+s[2]+'</small></span><em>Sold out</em><span class="nm">Join the waitlist</span></summary><form data-notify="'+s[0]+'" novalidate-off><input type="email" required autocomplete="email" placeholder="Your email" aria-label="Your email, for '+s[1]+' '+s[2]+'"><button type="submit">Join</button></form></details></li>').join('')+'</ul></div>':'')+'</div></section>'}).join('');
sh.addEventListener('toggle',e=>{const d=e.target;if(d.tagName==='DETAILS'&&d.open){sh.querySelectorAll('.sold details[open]').forEach(x=>{if(x!==d)x.open=false});const i=d.querySelector('input');i&&i.focus({preventScroll:true})}},true);
sh.addEventListener('submit',e=>{const f=e.target.closest('form[data-notify]');if(!f)return;e.preventDefault();if(!f.checkValidity()){f.reportValidity();return}const s=SOLD.find(x=>x[0]===f.dataset.notify);let o=f.nextElementSibling;if(!o||!o.hasAttribute('data-ok')){o=document.createElement('p');o.className='note';o.setAttribute('data-ok','');o.setAttribute('role','status');f.after(o)}o.textContent='Done. You are on the waitlist. We email you once when '+s[1]+' '+s[2]+' is back or opens for preorder.'});"""
if old_soon in s:
    s = s.replace(old_soon, new_soon)
s = s.replace(' novalidate-off', '')
CSS = """
/* sold-out list (beyond the launch 19) */
.sold{grid-column:1/-1;margin-top:8px;border-top:1px solid var(--ink);padding-top:20px}
.sold h3{display:flex;align-items:baseline;gap:10px;font-size:19px;font-weight:600}
.sold h3 span{font:400 13px 'IBM Plex Mono',monospace;color:#5d6069}
.sold>p{margin:6px 0 14px;color:#3a3c42;font-size:15px}
.sold ul{list-style:none;margin:0;padding:0;columns:2;column-gap:clamp(20px,2.6vw,40px)}
.sold li{border-bottom:1px solid var(--line-b);break-inside:avoid}
.sold summary{display:grid;grid-template-columns:minmax(0,1fr) auto auto;align-items:baseline;gap:10px;padding:13px 0;cursor:pointer;list-style:none}
.sold summary::-webkit-details-marker{display:none}
.sold summary::before,.sold summary::after{content:none;display:none}
.sold summary b{font-weight:600;font-size:16px}
.sold summary small{font:400 13px 'IBM Plex Mono',monospace;color:#5d6069}
.sold summary em{font:500 11px 'IBM Plex Mono',monospace;font-style:normal;text-transform:uppercase;letter-spacing:.06em;color:#5d6069;border:1px solid var(--line-b);border-radius:3px;padding:2px 6px}
.sold summary .nm{font-size:14px;font-weight:500;text-decoration:underline;text-decoration-color:var(--c);text-decoration-thickness:2px;text-underline-offset:4px}
.sold details[open] summary .nm{text-decoration-color:var(--ink)}
.sold form{display:flex;gap:8px;padding:0 0 14px}
.sold input{flex:1;min-width:0;height:44px;padding:0 12px;border:1px solid var(--ink);border-radius:4px;font:400 15px Inter;background:#fff;color:var(--ink)}
.sold button{height:44px;padding:0 16px;border:0;border-radius:4px;background:var(--ink);color:var(--bone);font:500 14px Inter;cursor:pointer}
.sold button[disabled]{opacity:.6}
.sold .note{margin:-6px 0 14px;font-size:14px;color:#3a3c42}
@media (max-width:760px){.sold ul{columns:1}}
"""
if '/* sold-out list' not in s:
    s = s.replace('</style></head>', CSS + '</style></head>', 1)
open('shop.html', 'w').write(s)
print(len(rows), 'sold-out rows;', 'SOON' in s and 'SOON still present' or 'ok')
