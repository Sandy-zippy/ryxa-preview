#!/usr/bin/env python3
"""RYXA Bond (Rochelle's program, 1 Dec 2026) applied to the static site.
Idempotent: run from the repo root after any site rebuild, like _aeo/patch.py."""
import glob, re, sys, os

os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..')
changed = []

def rd(f): return open(f, encoding='utf-8').read()
def wr(f, t, old):
    if t != old:
        open(f, 'w', encoding='utf-8').write(t); changed.append(f)

def must(t, s, f):
    if s not in t: sys.exit(f'{f}: expected text not found: {s[:80]!r}')

EARN = "color:var(--silver);font-size:15px;margin:14px 0 0"

# ---------- 1. bond.html, built from the rewards.html shell ----------
BOND_MAIN = '''<main id="main">
<section class="hs ink hero1 inr"><div class="w"><div class="t"><h1>RYXA Bond.<span>Rewards for researchers who reorder.</span></h1><p class="lede">Free to join. Every order earns credit toward the next one. The price list stays the same for everyone.</p><p class="acts"><a class="btn btn-bone" href="members.html#join">Join free</a><a class="ul" href="#terms">Full program terms</a></p></div><div class="vis"><video src="h/s10.mp4" poster="h/s10.jpg" muted loop playsinline autoplay preload="none" aria-label="Two vials whose rings of light join: a researcher bonded to the lab that supplies them"></video></div></div></section>
<section class="sec bone fwide"><div class="head"><h2>Two tiers.<span>Set by your own orders.</span></h2><p class="lede">Every new account starts as a Member. Reach $1,000 of product in 12 months and you move up to Preferred on your own. Nothing to apply for.</p></div><div class="tscroll"><table class="ftab"><thead><tr><th></th><th>Member</th><th>Preferred</th><th>Labs and institutions</th></tr></thead><tbody>
<tr><th>How to join</th><td>Free account. 19+ and research use declared.</td><td>Automatic at $1,000 of product in 12 months</td><td><a href="institutions.html#apply">Apply for an account</a></td></tr>
<tr><th>Bond Credit back</th><td class="mono">5% of product subtotal</td><td class="mono">10% of product subtotal</td><td>None. Wholesale pricing instead.</td></tr>
<tr><th>Shipping</th><td>Free insulated shipping on your first order, then on orders over $200</td><td>Free insulated shipping on every order</td><td>Quoted</td></tr>
<tr><th>Link a Lab</th><td>Yes</td><td>Yes</td><td>No</td></tr>
<tr><th>Lot access</th><td>Restock and new-lot emails</td><td>48-hour early access to new lots. Hold up to 10 vials of one lot for 30 days.</td><td>One lot reserved for a whole study</td></tr>
<tr><th>Support</th><td>Email, call or text</td><td>Same business day reply from sales@ryxalabs.com</td><td>Direct contact</td></tr>
</tbody></table></div><p class="note" style="margin-top:18px">Credit is earned on the product subtotal once an order ships. Shipping, tax and orders paid with credit do not earn.</p></section>
<section class="sec ink"><div class="two"><h2>Link a Lab.<span>Introduce another researcher.</span></h2><div><ol class="steps" style="--n:3"><li><b>1</b><h3>Share your link</h3><p>Every Member has a personal link and code in their account. Send it yourself, person to person.</p></li><li><b>2</b><h3>They save $25</h3><p>On their first order of $150 or more, before tax and shipping.</p></li><li><b>3</b><h3>You get $25 in credit</h3><p>Once their order has shipped and 14 days pass with no refund or claim.</p></li></ol><p style="margin-top:36px"><a class="btn btn-bone" href="members.html#join">Join to get your link</a></p></div></div></section>
<section class="sec bone"><div class="two"><h2>About Bond Credit.<span>Four straight answers.</span></h2><div class="qa"><div><strong>No.</strong><span><h3>Does credit change the price list?</h3><p>The price list is the same for everyone. Credit comes off a future order at checkout. $1 of credit is $1 off.</p></span></div><div><strong>No.</strong><span><h3>Do I earn from other people's orders?</h3><p>Only the one-time $25 when someone you introduce places a first order. There are no teams and no levels beyond your own spend.</p></span></div><div><strong>No.</strong><span><h3>Do reviews or social posts earn credit?</h3><p>Credit is earned by ordering and by introducing another researcher. Nothing else.</p></span></div><div><strong>Yes.</strong><span><h3>Does credit expire?</h3><p>12 months after it is earned. We email you 30 days before any of it expires.</p></span></div></div></div></section>
<section class="sec bone rule" id="terms"><div class="art"><aside><b>Policies</b><a href="terms.html">Terms of sale</a><a href="privacy.html">Privacy</a><a href="refunds.html">Refunds and returns</a><a href="bond.html#terms">RYXA Bond terms</a></aside><article class="prose">
<h2>RYXA Bond program terms</h2>
<p><em>Draft for legal review. Last updated: December 2, 2026</em></p>
<h3>Who can join</h3>
<p>Anyone 19 or older, in Canada, who creates an account, declares that they buy for laboratory research use only, and whose account RYXA Labs approves. Guests can still order, but guest orders earn nothing.</p>
<h3>Earning Bond Credit</h3>
<p>Members earn 5% and Preferred clients earn 10% of the product subtotal of each order, added once the order ships. Shipping, tax and any part of an order paid with credit do not earn. A Member becomes Preferred after $1,000 of product spend in the last 12 months, and returns to Member if their spend in a rolling 12 months falls below $1,000. Credit already earned is kept.</p>
<h3>Using Bond Credit</h3>
<p>$1 of credit is $1 off a future product subtotal. Credit has no cash value and cannot be transferred, sold or redeemed for cash. It expires 12 months after it is earned. It can be used with the 5 and 10-vial prices. It cannot be combined with a coupon code such as RYXA15, Friends &amp; Family pricing or wholesale pricing on the same order. If an order is refunded, the credit it earned is removed.</p>
<h3>Link a Lab</h3>
<p>A new researcher who uses a Member's link gets $25 off a first order of $150 or more, before tax and shipping. They must create a Member account, confirm they are 19 or older and declare research use, and use a different name, email, shipping address and payment from the referrer. The referrer receives $25 in Bond Credit once that order has shipped and 14 days have passed without a refund or a damage, loss or out-of-spec claim. Rewards are paid for up to 10 referrals per account per year; contact sales@ryxalabs.com if your lab refers more.</p>
<p>Links are shared person to person. Codes posted on coupon sites, in public social posts or in paid ads are switched off. RYXA Labs does not email people whose addresses a member gives us. This is not an affiliate or influencer program. Self-referral and duplicate accounts cancel the reward and the credit.</p>
<h3>Preferred lot holds</h3>
<p>A Preferred client may hold up to 10 vials from one lot for 30 days, so a study can reorder from the same lot. Held vials are paid for when ordered.</p>
<h3>Changes and cancellation</h3>
<p>RYXA Labs may cancel credit on any account that breaches the <a href="terms.html">Terms of sale</a>, including any sign of resale for human use. We may change these program terms; credit already earned keeps its expiry date.</p>
<p class="ruo">For laboratory research use only. Not for human or veterinary use. Not a drug, food or cosmetic, and not authorized by Health Canada. 19+, Canada only.</p>
</article></div></section>
</main>'''

r = rd('rewards.html')
if '<title>Bring a colleague' in r or not os.path.exists('bond.html'):
    must(r, '<main id="main">', 'rewards.html')
    b = re.sub(r'<main id="main">.*?</main>', lambda m: BOND_MAIN, r, count=1, flags=re.S)
    b = b.replace('Bring a colleague | RYXA Labs', 'RYXA Bond | RYXA Labs')
    b = b.replace('Bring a colleague to RYXA Labs and you both get credit. How the member link works.',
                  'RYXA Bond: 5% back in store credit for Members, 10% for Preferred clients, and $25 each way when you introduce another researcher. Full terms.')
    b = b.replace('https://ryxalabs.com/rewards.html', 'https://ryxalabs.com/bond.html')
    b = b.replace('"name": "Bring a colleague"', '"name": "RYXA Bond"')
    wr('bond.html', b, '')
    # old address keeps working
    red = ('<!doctype html><html lang="en-CA"><head><meta charset="utf-8"><title>RYXA Bond | RYXA Labs</title>'
           '<link rel="canonical" href="https://ryxalabs.com/bond.html"><meta name="robots" content="noindex">'
           '<meta http-equiv="refresh" content="0; url=bond.html"></head><body><p><a href="bond.html">RYXA Bond</a></p></body></html>\n')
    wr('rewards.html', red, r)

# ---------- 2. links on every page ----------
for f in glob.glob('*.html') + ['sitemap.xml', 'llms.txt']:
    if f == 'rewards.html': continue
    t = rd(f); o = t
    t = t.replace('<a href="rewards.html">Bring a colleague</a>', '<a href="bond.html">RYXA Bond</a>')
    t = t.replace('ryxalabs.com/rewards.html', 'ryxalabs.com/bond.html')
    t = t.replace('href="rewards.html"', 'href="bond.html"')
    t = t.replace('(rewards.html)', '(bond.html)')
    wr(f, t, o)

# ---------- 3. home: the band after the lab proof ----------
f = 'index.html'; t = rd(f); o = t
OLD_H = re.compile(r'<h2>Bring a colleague\.<span>You both get credit\.</span></h2>.*?</p></div><div class="vis"><video src="h/s10\.mp4"', re.S)
NEW_H = ('<h2>RYXA Bond.<span>Rewards for researchers who reorder.</span></h2><p class="lede">Free to join. Every order earns credit toward the next one, and the price list stays the same for everyone.</p>'
         '<ol class="num"><li><b>Member, free</b><span>5% back in Bond Credit on every order. Free insulated shipping on your first.</span></li>'
         '<li><b>Preferred, at $1,000 a year</b><span>10% back, free insulated shipping on every order, early access to new lots and 30-day lot holds.</span></li>'
         '<li><b>Link a Lab</b><span>Introduce another researcher. They get $25 off a first order of $150 or more, and you get $25 in credit.</span></li></ol>'
         '<p class="acts"><a class="btn btn-bone" href="members.html#join">Join free</a><a class="ul" href="bond.html">How RYXA Bond works</a></p>'
         '<p class="fine" style="margin-top:14px">Credit has no cash value and expires after 12 months. For laboratory research use only. 19+. <a class="ul" href="bond.html#terms">Full program terms</a></p></div><div class="vis"><video src="h/s10.mp4"')
if 'RYXA Bond.<span>' not in t:
    if not OLD_H.search(t): sys.exit('index.html: colleague band not found')
    t = OLD_H.sub(lambda m: NEW_H, t, count=1)
    t = t.replace('aria-label="Two vials whose rings of light join"', 'aria-label="Two vials whose rings of light join: a researcher bonded to the lab that supplies them"')
wr(f, t, o)

# ---------- 4. members page ----------
f = 'members.html'; t = rd(f); o = t
t = t.replace('<strong>Credit</strong><span><h3>A link to bring a colleague</h3><p>When they order, you both get credit. <a href="bond.html">See how it works</a></p>',
              '<strong>Credit</strong><span><h3>RYXA Bond</h3><p>5% back in Bond Credit on every order, free insulated shipping on your first, and a link to introduce another researcher. <a href="bond.html">See how it works</a></p>')
JOIN_OLD = '<button class="btn btn-ink" type="submit">Join free</button></form><p class="note" data-ok hidden></p><p class="note">19+, Canada only. Unsubscribe any time.</p>'
JOIN_NEW = ('<button class="btn btn-ink" type="submit">Join free</button><label class="ck" style="flex-basis:100%;margin-top:14px"><input type="checkbox" required><span>I am 19 or older, in Canada, and joining for laboratory research use only.</span></label></form>'
            '<p class="note" data-ok hidden></p><p class="note">Unsubscribe any time. Membership includes <a href="bond.html">RYXA Bond</a>.</p>')
if 'joining for laboratory research use only' not in t:
    must(t, JOIN_OLD, f); t = t.replace(JOIN_OLD, JOIN_NEW)
    i = t.find('id="join"'); j = t.find('<form class="inline"', i)
    if i < 0 or j < 0: sys.exit('members.html: join form not found')
    t = t[:j] + '<form class="inline" style="flex-wrap:wrap"' + t[j + len('<form class="inline"'):]
wr(f, t, o)

# ---------- 5. product pages: earn line under the price ----------
for f in sorted(glob.glob('p-*.html')):
    t = rd(f); o = t
    if 'data-bond' in t: continue
    m = re.search(r'<ul class="tiers" id="tiers"><li class="on"><span>[^<]*</span><span class="p">\$(\d+)<small>', t)
    if not m: sys.exit(f + ': price tiers not found')
    earn = int(m.group(1)) * 5 / 100
    line = (f'<p class="earn" data-bond style="{EARN}">Members earn <b class="mono" style="color:var(--bone)">${earn:.2f}</b> in Bond Credit on this vial. '
            f'<a class="ul" href="bond.html">RYXA Bond</a></p>')
    i = t.find('</ul>', m.end()) + 5
    t = t[:i] + line + t[i:]
    wr(f, t, o)

# ---------- 6. cart and checkout: credit earned + guest prompt ----------
for f, var in (('cart.html', 'tot'), ('checkout.html', 't')):
    t = rd(f); o = t
    if 'id="sb"' in t: continue
    row_old = '<div class="tot"><dt>Subtotal</dt><dd id="st">$0</dd></div></dl>'
    must(t, row_old, f)
    t = t.replace(row_old, row_old + '<p class="note" style="margin:14px 0 0">Members earn <b class="mono" id="sb">$0</b> in Bond Credit on this order, added when it ships. Not a member yet? <a href="members.html#join">Join free</a> before you pay.</p>', 1)
    js_old = f"getElementById('st').textContent=money({var});"
    must(t, js_old, f)
    t = t.replace(js_old, js_old + f"document.getElementById('sb').textContent=money(Math.round({var}*5)/100);", 1)
    wr(f, t, o)

# ---------- 7. terms and privacy ----------
f = 'terms.html'; t = rd(f); o = t
if 'RYXA Bond' not in t.split('<main', 1)[1]:
    a = '<h2>16. Contact</h2>'; must(t, a, f)
    t = t.replace(a, '<h2>16. RYXA Bond</h2>\n<p>Store credit, Preferred status and Link a Lab referrals are governed by the <a href="bond.html#terms">RYXA Bond program terms</a>, which form part of these Terms. Credit has no cash value and may be cancelled on any account that breaches these Terms.</p>\n<h2>17. Contact</h2>', 1)
wr(f, t, o)

f = 'privacy.html'; t = rd(f); o = t
if 'Link a Lab' not in t:
    m = re.search(r'</article>', t); 
    if not m: sys.exit('privacy.html: article end not found')
    add = ('<h2>RYXA Bond and referrals</h2>\n<p>If you join RYXA Bond, we keep a record of your orders, the Bond Credit you earn and spend, and its expiry, so we can apply your tier and credit. '
           'If you use a Link a Lab link, we record which member introduced you, so we can pay their reward and check that the referral is not a duplicate account. '
           'We never email people whose addresses a member gives us, and we never sell this information.</p>\n')
    t = t[:m.start()] + add + t[m.start():]
wr(f, t, o)

# ---------- 8. shipping page ----------
f = 'shipping.html'; t = rd(f); o = t
t = t.replace('<h3>Standard</h3><p>Free on orders over $200.</p>',
              '<h3>Standard</h3><p>Free on orders over $200, and on a Member\'s first order. <a class="ul" href="bond.html">RYXA Bond</a></p>', 1)
wr(f, t, o)

# ---------- 9. RYXA15 kept (Rochelle's postcard code): soften "no codes", add it to the program ----------
ROW_SHIP = '<tr><th>Shipping</th><td>Free insulated shipping on your first order, then on orders over $200</td><td>Free insulated shipping on every order</td><td>Quoted</td></tr>'
ROW_CODE = '<tr><th>Postcard code</th><td>RYXA15 in your first parcel: 15% off your second order</td><td>Same, if not used yet</td><td>No</td></tr>'
COMBO_OLD = 'It cannot be combined with a coupon code such as RYXA15, Friends &amp; Family pricing or wholesale pricing on the same order.'
COMBO_NEW = 'It cannot be combined with a coupon code such as RYXA15, Friends &amp; Family pricing or wholesale pricing on the same order.'
CODE_TERMS = '<h3>RYXA15 postcard code</h3>\n<p>A Member\'s first parcel includes a postcard with the code RYXA15: 15% off the product subtotal of their second order. One use per account, for Members only. It cannot be combined with Bond Credit on the same order.</p>\n<h3>Link a Lab</h3>'
f = 'bond.html'; t = rd(f); o = t
if ROW_CODE not in t:
    must(t, ROW_SHIP, f); t = t.replace(ROW_SHIP, ROW_SHIP + '\n' + ROW_CODE, 1)
t = t.replace(COMBO_OLD, COMBO_NEW)
if 'RYXA15 postcard code' not in t:
    must(t, '<h3>Link a Lab</h3>', f); t = t.replace('<h3>Link a Lab</h3>', CODE_TERMS, 1)
wr(f, t, o)

SOFT = [
    ('There are no codes and no timers. The price on this page is the price everyone pays.',
     'There are no timers and no hidden discounts. The price on this page is the price everyone pays. Members earn Bond Credit back, and the first parcel carries one postcard code for the second order.'),
    ('No codes, no timers and no member-only prices.', 'No timers and no member-only prices.'),
    ('No codes, no timers, and shipping is free over $200.', 'No timers, and shipping is free over $200.'),
    ('There are no codes and no timers. ', 'There are no timers and no hidden discounts. '),
    ('No codes, no timers.', 'No timers. Members earn credit back.'),
    ('There are no codes and no timers.</li>', 'There are no timers and no hidden discounts.</li>'),
]
for f in sorted(glob.glob('*.html')):
    t = rd(f); o = t
    for a, b in SOFT:
        t = t.replace(a, b)
    wr(f, t, o)

# ---------- 10. checkout: Bond Credit, postcard code, Link a Lab ----------
f = 'checkout.html'; t = rd(f); o = t
if 'id="kcode"' not in t:
    a = ' <label class="ck full" style="margin-top:12px"><input type="checkbox" required>'
    must(t, a, f)
    box = (' <h2 class="full" style="font-size:22px;margin-top:24px">RYXA Bond</h2>\n'
           ' <label class="ck full" id="kcw" hidden><input type="checkbox" id="kcredit"><span>Use my Bond Credit. <b class="mono" id="kcb">$0</b> available, taken off the products.</span></label>\n'
           ' <p class="note full" id="krefw" hidden style="margin:0">Link a Lab saves you $25 on a first order of $150 or more. <button type="button" id="krefx" style="background:none;border:0;padding:0;font:inherit;color:inherit;text-decoration:underline;text-underline-offset:4px;cursor:pointer">Remove</button></p>\n'
           ' <div><label for="kcode">Postcard code <small>optional</small></label><input class="in mono" id="kcode" autocomplete="off" autocapitalize="characters" placeholder="RYXA15" maxlength="20"></div>\n')
    t = t.replace(a, box + a, 1)
wr(f, t, o)

print('changed:', len(changed)); [print(' ', c) for c in changed[:12]]
