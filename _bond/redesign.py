#!/usr/bin/env python3
"""RYXA Bond page, round 2 (Sandy 3 Dec 2026: make it as strong as the rest of the site and
show what membership is worth). Replaces the sections between the hero and the terms.
Idempotent: run from the repo root after _bond/patch.py."""
import re, sys

F = 'bond.html'
MARK = '<!--rb2-->'
CSS = r"""<style id="rb2">
.rb-w{max-width:1200px;margin:0 auto}
.rb-h{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.4fr);gap:clamp(32px,6vw,96px);align-items:end;margin-bottom:clamp(40px,5vw,64px)}
.rb-h h2{position:static}
.rb-h p{margin:0;max-width:52ch;color:#3a3c42}
.ink .rb-h p{color:#c9c7c2}
/* worth */
.rb-calc{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:clamp(28px,5vw,72px);border-top:1px solid var(--ink);padding-top:36px}
.rb-in label{display:flex;justify-content:space-between;align-items:baseline;font-size:15px;color:#3a3c42}
.rb-in output{font:500 18px 'IBM Plex Mono',monospace;color:var(--ink)}
.rb-in input[type=range]{width:100%;margin:18px 0 6px;accent-color:var(--ink);height:28px}
.rb-ticks{display:flex;justify-content:space-between;font:12px 'IBM Plex Mono',monospace;color:var(--silver-b)}
.rb-big{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px;margin-top:40px}
.rb-big div{display:grid;gap:4px;align-content:start}
.rb-big small{font-size:13px;color:#3a3c42}
.rb-big b{font:600 clamp(40px,5.4vw,72px)/1 'IBM Plex Mono',monospace;letter-spacing:-.03em}
.rb-big em{font-style:normal;font-size:13px;color:var(--navy)}
.rb-vials{display:flex;align-items:center;gap:0;margin-top:36px;min-height:96px}.rb-vials img{flex:none}
.rb-vials img{width:58px;height:auto;margin-right:-18px;filter:drop-shadow(0 8px 10px rgba(18,19,22,.18))}
.rb-vials span{flex:1 1 auto;min-width:0;margin-left:30px;font-size:14px;color:#3a3c42;align-self:center;max-width:30ch}
.rb-fine{margin:22px 0 0;font-size:12.5px;color:var(--silver-b);max-width:70ch}
/* receipt */
.rb-rc{background:var(--ink);color:var(--bone);border-radius:8px;padding:26px 26px 22px;align-self:start;box-shadow:0 30px 60px -30px rgba(18,19,22,.45);border-top:3px solid var(--amber)}
.rb-rc header{display:flex;justify-content:space-between;align-items:baseline;border-bottom:1px solid var(--line-i);padding-bottom:14px}
.rb-rc header b{font:700 15px Archivo,sans-serif;font-stretch:125%;letter-spacing:.14em}
.rb-rc header span{font:12px 'IBM Plex Mono',monospace;color:var(--silver)}
.rb-rc dl{margin:6px 0 0;font-size:14px}
.rb-rc dl div{display:flex;justify-content:space-between;gap:16px;padding:10px 0;border-bottom:1px solid var(--line-i)}
.rb-rc dd{margin:0;font-family:'IBM Plex Mono',monospace;white-space:nowrap}
.rb-rc .g dd,.rb-rc .g dt{color:var(--tint)}
.rb-rc .t{font-weight:600;font-size:16px;border-bottom:0}
.rb-rc .earn+.earn{margin-top:6px}.rb-rc .earn.p{background:rgba(154,168,207,.22)}.rb-rc .earn{margin-top:14px;align-items:baseline;padding:14px;border-radius:4px;background:rgba(154,168,207,.12);font-size:14px;display:flex;justify-content:space-between;gap:12px}
.rb-rc .earn b{font-family:'IBM Plex Mono',monospace;color:var(--bone)}
.rb-rc p{margin:12px 0 0;font-size:12px;color:var(--silver)}
/* tiers */
.rb-tiers{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
.rb-t{border:1px solid var(--line-i);border-radius:8px;padding:clamp(24px,3vw,36px);display:grid;gap:22px;align-content:start;position:relative;overflow:hidden}
.rb-t.p{background:linear-gradient(160deg,#1c2338 0%,#14161b 70%);border-color:rgba(154,168,207,.35)}
.rb-t .rb-top{display:flex;justify-content:space-between;align-items:flex-start;gap:12px}
.rb-t h3{font-size:clamp(26px,2.6vw,36px);font-weight:700;line-height:1}
.rb-t h3 small{display:block;font:400 14px Inter,sans-serif;color:var(--silver);margin-top:10px;letter-spacing:0}
.rb-t .pct{font:600 clamp(56px,7vw,96px)/.9 'IBM Plex Mono',monospace;letter-spacing:-.05em}
.rb-t .pct small{display:block;font:400 12px 'IBM Plex Mono',monospace;letter-spacing:0;color:var(--silver);text-align:right;margin-top:8px}
.rb-t ul{list-style:none;margin:0;padding:0;border-top:1px solid var(--line-i)}
.rb-t li{display:grid;grid-template-columns:22px 1fr;gap:10px;padding:13px 0;border-bottom:1px solid var(--line-i);font-size:15px;color:#dcdad5}
.rb-t li::before{content:"";width:10px;height:10px;border-radius:50%;border:1.5px solid var(--silver);margin-top:6px}
.rb-t.p li::before{background:var(--tint);border-color:var(--tint)}
.rb-t li b{color:var(--bone);font-weight:600}
.rb-t .how{font-size:13px;color:var(--silver);margin:0}
.rb-labs{margin-top:20px;display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap;padding:18px 0;border-top:1px solid var(--line-i);font-size:15px;color:#c9c7c2}
.rb-labs a{color:var(--bone)}
/* year */
.rb-year{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:20px;position:relative}
.rb-year::before{content:"";position:absolute;left:6px;right:0;top:6px;height:1px;background:var(--ink)}
.rb-year li{position:relative;padding-top:30px;display:grid;gap:6px;align-content:start}
.rb-year li::before{content:"";position:absolute;top:0;left:0;width:13px;height:13px;border-radius:50%;background:var(--ink)}
.rb-year li.p::before{background:var(--navy);box-shadow:0 0 0 5px rgba(35,55,102,.18)}
.rb-year small{font:12px 'IBM Plex Mono',monospace;color:var(--silver-b);letter-spacing:.04em;text-transform:uppercase}
.rb-year h3{font-size:18px;font-weight:600}
.rb-year p{margin:0;font-size:14.5px;color:#3a3c42}
.rb-year .pc{width:100%;max-width:200px;margin-top:8px;border-radius:4px;background:#fff;border:1px solid var(--line-b);padding:12px;font:12px/1.4 'IBM Plex Mono',monospace;color:var(--ink);transform:rotate(-2deg);box-shadow:0 10px 18px -12px rgba(18,19,22,.4)}
.rb-year .pc b{display:block;font:700 22px Archivo,sans-serif;font-stretch:125%;letter-spacing:.06em;margin:4px 0}
@media (max-width:900px){.rb-h,.rb-calc,.rb-tiers{grid-template-columns:minmax(0,1fr)}.rb-year{grid-template-columns:minmax(0,1fr);gap:26px}.rb-year::before{left:6px;right:auto;top:6px;bottom:0;width:1px;height:auto}.rb-year li{padding:0 0 0 32px}.rb-big{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}.rb-big div:last-child{grid-column:1/-1}}
@media (max-width:520px){.rb-big b{font-size:40px}.rb-vials img{width:44px;margin-right:-14px}}
</style>"""

WORTH = """<section class="sec bone" id="worth"><div class="rb-w">
<div class="rb-h"><h2>What it is worth.<span>On your own orders.</span></h2><p>Bond Credit is money off your next order, earned on what you already buy. Here is a year of it, worked out the same way the store does: on the product subtotal, once each order ships.</p></div>
<div class="rb-calc"><div class="rb-in">
<label for="rbm">You order each month<output id="rbo">$300</output></label>
<input type="range" id="rbm" min="85" max="1500" step="5" value="300" aria-describedby="rbf">
<div class="rb-ticks"><span>$85</span><span>$500</span><span>$1,000</span><span>$1,500</span></div>
<div class="rb-big" aria-live="polite"><div><small>Bond Credit in a year</small><b id="rbc">$270</b><em id="rbt">Preferred from month 4</em></div><div><small>RYXA15 on order two</small><b id="rbs">$45</b><em>15% off, once</em></div><div><small>Back to you in all</small><b id="rbx">$330</b><em id="rbsn">credit, code and shipping</em></div></div>
<div class="rb-vials" id="rbv" aria-hidden="true"></div>
<p class="rb-fine" id="rbf">Example: one order a month of the same size, standard shipping, the RYXA15 postcard used on order two. Credit is $1 off for every $1, has no cash value and expires 12 months after it is earned. Preferred needs $1,000 of products in 12 months.</p>
</div>
<div class="rb-rc" aria-label="Example receipt"><header><b>RYXA</b><span>Order 1042 · example</span></header><dl id="rbr"></dl><div class="earn"><span>Earns as a Member</span><b id="rbe">$15.00</b></div><div class="earn p"><span>Earns as Preferred</span><b id="rbe2">$30.00</b></div><p>Your members page shows the balance, every line and what expires next.</p></div>
</div></div></section>"""

TIERS = """<section class="sec ink" id="tiers"><div class="rb-w">
<div class="rb-h"><h2>Two tiers.<span>Set by your own orders.</span></h2><p>Every new account starts as a Member. Reach $1,000 of product in 12 months and you move up to Preferred on your own. Nothing to apply for, no fee, no points to convert.</p></div>
<div class="rb-tiers">
<article class="rb-t"><div class="rb-top"><h3>Member<small>Free account. 19+, research use declared.</small></h3><div class="pct">5%<small>credit back</small></div></div>
<ul><li><span><b>5% of every product subtotal</b> back as Bond Credit</span></li><li><span><b>Free shipping on your first order</b>, then on orders over $200</span></li><li><span><b>RYXA15 postcard</b> in your first parcel: 15% off your second order</span></li><li><span><b>Link a Lab</b>: $25 to you, $25 off for them</span></li><li><span><b>Restock and new-lot emails</b> first</span></li><li><span><b>Both lab certificates</b> for every lot</span></li></ul>
<p class="how">Join with one email. We approve the account, then every order counts.</p></article>
<article class="rb-t p"><div class="rb-top"><h3>Preferred<small>Automatic at $1,000 of product in 12 months.</small></h3><div class="pct">10%<small>credit back</small></div></div>
<ul><li><span><b>10% of every product subtotal</b> back as Bond Credit</span></li><li><span><b>Free shipping on every order</b>, any size</span></li><li><span><b>48 hours early</b> on every new lot</span></li><li><span><b>Hold up to 10 vials</b> of one lot for 30 days, so a study reorders from the same lot</span></li><li><span><b>Same business day replies</b> from sales@ryxalabs.com</span></li><li><span><b>RYXA15 and Link a Lab</b>, as a Member</span></li></ul>
<p class="how">Kept while your last 12 months stay over $1,000. Credit already earned is always yours to use.</p></article>
</div>
<div class="rb-labs"><span>Labs and institutions get wholesale pricing and a lot reserved for a whole study instead of credit.</span><a class="ul" href="contact.html">Apply for a lab account</a></div>
</div></section>"""

YEAR = """<section class="sec bone" id="year"><div class="rb-w">
<div class="rb-h"><h2>Your first year.<span>What happens, in order.</span></h2><p>No points, no tiers to chase by hand. The store keeps count and tells you by email.</p></div>
<ol class="rb-year">
<li><small>Day 1</small><h3>Join free</h3><p>One email, no card. We approve research accounts by hand.</p></li>
<li><small>Order 1</small><h3>Ships free</h3><p>Your first order ships free at any size, and earns 5% once it is on its way.</p></li>
<li><small>In the parcel</small><h3>The postcard</h3><p>15% off your second order, once.</p><div class="pc">RYXA LABS<b>RYXA15</b>15% off order two</div></li>
<li><small>Every order</small><h3>Credit builds</h3><p>Use it at checkout whenever you like. $1 of credit is $1 off.</p></li>
<li class="p"><small>$1,000 in 12 months</small><h3>Preferred</h3><p>10% back, free shipping always, 48 hours early on new lots, lot holds.</p></li>
</ol></div></section>"""

JS = r"""<script id="rb2js">(function(){var r=document.getElementById('rbm');if(!r)return;
var $=function(i){return document.getElementById(i)},m0=function(n){return '$'+Math.round(n).toLocaleString('en-CA')},m2=function(n){return '$'+n.toLocaleString('en-CA',{minimumFractionDigits:2,maximumFractionDigits:2})};
var SHIP=15,FREE=200,PREF=1000,V=85;
function year(m){var cum=0,credit=0,ship=0,code=0,pm=0;
 for(var i=1;i<=12;i++){var pref=cum>=PREF;if(pref&&!pm)pm=i;var sub=m,disc=0;if(i===2){disc=Math.round(m*0.15*100)/100;code=disc}
  credit+=(sub-disc)*(pref?0.10:0.05);if(m<FREE&&(i===1||pref))ship+=SHIP;cum+=sub-disc}
 return {credit:credit,ship:ship,code:code,pm:pm}}
function draw(){var m=+r.value,y=year(m);$('rbo').textContent=m0(m);
 $('rbc').textContent=m0(y.credit);$('rbt').textContent=y.pm?'Preferred from order '+y.pm:'Member all year';
 $('rbs').textContent=m0(y.code);$('rbsn').textContent=y.ship?'includes '+m0(y.ship)+' of shipping you do not pay':'every order over $200 ships free';
 var all=y.credit+y.ship+y.code;$('rbx').textContent=m0(all);
 var n=Math.floor(y.credit/V),v=$('rbv'),h='';for(var k=0;k<Math.min(n,14);k++)if(k<(innerWidth<520?5:14))h+='<img src="v/bpc-157.webp" alt="" width="58" height="72" loading="lazy">';
 v.innerHTML=n?h+'<span>Your credit alone pays for '+n+(n===1?' vial':' vials')+' of BPC-157 at the single-vial price.</span>':'<span>Credit builds from the first order.</span>';
 var sub=m,rate=0.05,ship=m>=FREE?0:SHIP,rows='<div><dt>Products</dt><dd>'+m2(sub)+'</dd></div><div><dt>Shipping, standard tracked</dt><dd>'+(ship?m2(ship):'Free')+'</dd></div>';
 $('rbr').innerHTML=rows+'<div class="t"><dt>Total</dt><dd>'+m2(sub+ship)+'</dd></div>';$('rbe').textContent=m2(sub*rate);$('rbe2').textContent=m2(sub*0.10)}
r.addEventListener('input',draw);draw()})();</script>"""

def main():
    s = open(F, encoding='utf-8').read()
    if MARK in s:
        print('bond.html already redesigned'); return 0
    i = s.find('<section class="sec bone fwide">')
    k = s.find('<section class="sec ink"><div class="two"><h2>Link a Lab.')
    if i < 0 or k < 0:
        print('bond.html layout not found', file=sys.stderr); return 1
    s = s[:i] + MARK + WORTH + TIERS + YEAR + s[k:]
    s = s.replace('</head>', CSS + '</head>', 1)
    s = s.replace('</body>', JS + '</body>', 1)
    open(F, 'w', encoding='utf-8').write(s)
    print('bond.html redesigned')
    return 0

if __name__ == '__main__':
    sys.exit(main())
