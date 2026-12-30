/* RYXA store connector: wires the site's forms to the store backend at /store.
 * On the GitHub preview (or a file:// copy) it does nothing, so the pages keep their demo behaviour.
 * It listens for form submits in the capture phase and stops them before the pages' demo handlers run. */
(function () {
  'use strict';
  if (location.protocol === 'file:' || /\.github\.io$/.test(location.hostname)) return;

  var API = '/store/wp-json/ryxa/v1';
  var PHONE = '672-230-3023';
  var OFFLINE = 'We could not reach the store. Check your connection and try again, or call or text ' + PHONE + '.';

  function call(path, opt) {
    opt = opt || {};
    var init = { method: opt.method || 'GET', credentials: 'same-origin', headers: { Accept: 'application/json' } };
    if (opt.body) { init.headers['Content-Type'] = 'application/json'; init.body = JSON.stringify(opt.body); }
    return fetch(API + path, init).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) { return { ok: r.ok, status: r.status, json: j || {} }; });
    }, function () { return { ok: false, status: 0, json: { message: OFFLINE } }; });
  }
  function $(id) { return document.getElementById(id); }
  function val(id) { var e = $(id); return e ? e.value.trim() : ''; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function msgOf(res, fallback) {
    if (res.status === 429) return 'Too many tries from this connection. Wait a few minutes and try again.';
    return (res.json && res.json.message) || fallback || OFFLINE;
  }
  function firstField(res) {
    var f = res.json && res.json.data && res.json.data.fields;
    if (!f) return null;
    var k = Object.keys(f)[0];
    return k ? { key: k, text: f[k] } : null;
  }
  function busy(form, on) {
    var b = form.querySelector('button[type=submit],button:not([type])');
    if (!b) return;
    if (on) { b.dataset.label = b.textContent; b.disabled = true; b.setAttribute('aria-busy', 'true'); }
    else { b.disabled = false; b.removeAttribute('aria-busy'); }
  }
  /* Where a demo form shows its answer: its [data-ok] node, or one next to it, or a new one after the form. */
  function okNode(form) {
    var o = form.querySelector('[data-ok]') || (form.parentNode && form.parentNode.querySelector('[data-ok]'));
    if (!o) {
      o = document.createElement('p');
      o.className = 'note';
      o.setAttribute('data-ok', '');
      o.setAttribute('role', 'status');
      form.insertAdjacentElement('afterend', o);
    }
    return o;
  }
  function say(form, text) { var o = okNode(form); o.textContent = text; o.hidden = false; }
  /* A hidden field people never see; bots that fill every input are refused by the server. */
  function honeypot(form) {
    if (form.querySelector('input[name=website]')) return;
    var i = document.createElement('input');
    i.type = 'text'; i.name = 'website'; i.tabIndex = -1; i.autocomplete = 'off'; i.setAttribute('aria-hidden', 'true');
    i.style.cssText = 'position:absolute;left:-9999px;width:1px;height:1px;opacity:0';
    form.appendChild(i);
  }
  function trap(form) { return (form.querySelector('input[name=website]') || {}).value || ''; }
  function emailIn(form) { var e = form.querySelector('input[type=email]'); return e ? e.value.trim() : ''; }
  function invalid(form) {
    if (form.checkValidity()) return false;
    form.reportValidity();
    return true;
  }

  /* ---------- Checkout ---------- */
  var FIELD = { name: 'k1', email: 'k2', address: 'k3', city: 'k4', province: 'k5', postal: 'k6', phone: 'k7', code: 'kcode', ref: 'krefx', use_credit: 'kcredit' };
  /* Link a Lab: a member's link is ryxalabs.com/?ref=CODE. Kept on this device until the first order uses it. */
  function refCode() { try { return localStorage.getItem('rx_ref') || ''; } catch (e) { return ''; } }
  function keepRef() {
    var r = (new URLSearchParams(location.search).get('ref') || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
    if (r.length >= 4 && r.length <= 20) { try { localStorage.setItem('rx_ref', r); } catch (e) {} }
  }
  function cart() { try { return JSON.parse(localStorage.getItem('rx_cart')) || {}; } catch (e) { return window.__c || {}; } }
  function requestId() {
    var k = 'rx_rid', id = null;
    try { id = sessionStorage.getItem(k); } catch (e) {}
    if (!id) {
      id = (window.crypto && crypto.randomUUID) ? crypto.randomUUID() : 'r' + Date.now().toString(36) + Math.random().toString(36).slice(2, 12);
      try { sessionStorage.setItem(k, id); } catch (e) {}
    }
    return id;
  }
  function forgetRequest() { try { sessionStorage.removeItem('rx_rid'); } catch (e) {} }

  function checkout(form) {
    var ce = $('ce');
    function err(t) { ce.hidden = false; ce.textContent = t; }
    var c = cart();
    var items = Object.keys(c).filter(function (s) { return c[s] > 0; }).map(function (s) { return { slug: s, qty: c[s] }; });
    if (!items.length) { err('Your cart is empty.'); return; }
    var bad = form.querySelector(':invalid');
    if (bad) {
      var label = bad.labels && bad.labels[0] ? bad.labels[0].firstChild.textContent.trim().toLowerCase() : 'this field';
      err(bad.type === 'checkbox' ? 'Tick the box to confirm you are 19 or older, in Canada, and buying for research.' : 'Check ' + label + '.' + (bad.title ? ' ' + bad.title + '.' : ''));
      bad.focus();
      return;
    }
    var pays = form.querySelectorAll('input[name=pay]');
    var tick = form.querySelector('input[type=checkbox][required]');
    var body = {
      request_id: requestId(),
      items: items,
      customer: { name: val('k1'), email: val('k2'), address: val('k3'), city: val('k4'), province: val('k5'), postal: val('k6'), phone: val('k7') },
      ship: form.elements.ship && form.elements.ship.value === 'e' ? 'express' : 'standard',
      pay: pays[1] && pays[1].checked ? 'btcpay' : 'etransfer',
      consent: !!(tick && tick.checked),
      website: trap(form)
    };
    if (val('kcode')) body.code = val('kcode');
    if (refCode() && $('krefw') && !$('krefw').hidden) body.ref = refCode();
    if ($('kcredit') && $('kcredit').checked && !$('kcw').hidden) body.use_credit = true;
    Object.keys(FIELD).forEach(function (k) { var e = $(FIELD[k]); if (e) e.removeAttribute('aria-invalid'); });
    ce.hidden = true;
    busy(form, true);
    call('/orders', { method: 'POST', body: body }).then(function (res) {
      if (res.ok && res.json.id) {
        forgetRequest();
        try { localStorage.setItem('rx_cart', '{}'); if (body.ref) localStorage.removeItem('rx_ref'); } catch (e) {}
        var url = res.json.pay && res.json.pay.url;
        location.href = url || '/order.html?id=' + encodeURIComponent(res.json.id) + '&key=' + encodeURIComponent(res.json.key);
        return;
      }
      busy(form, false);
      // The order may exist when the answer was lost or the server failed part-way: keep the request id,
      // so trying again returns that order instead of placing a second one. Forget it only when the
      // server refused the details (a 4xx other than "already in progress"), since the cart may change.
      var unsure = res.status === 0 || res.status >= 500 || res.ok;
      if (!unsure && res.status !== 409) forgetRequest();
      if (unsure) { err('We may already have your order. Check your email for an order confirmation before trying again, or call or text ' + PHONE + '.'); return; }
      var f = firstField(res);
      if (f) {
        var input = $(FIELD[f.key]);
        if (input) { input.setAttribute('aria-invalid', 'true'); input.focus(); }
        err(f.text);
        return;
      }
      err(msgOf(res, 'We could not place the order. Try again, or call or text ' + PHONE + '.'));
    });
  }

  /* Checkout: show the Link a Lab saving and the member's Bond Credit. */
  function checkoutBond() {
    var w = $('krefw');
    if (w && refCode()) {
      w.hidden = false;
      $('krefx').addEventListener('click', function () { try { localStorage.removeItem('rx_ref'); } catch (e) {} w.hidden = true; });
    }
    call('/members/me').then(function (res) {
      var m = res.json || {}, b = m.bond;
      if (!res.ok || !m.signed_in) return;
      if (m.email && !val('k2')) $('k2').value = m.email;
      if (m.name && !val('k1')) $('k1').value = m.name;
      if (b && !b.excluded && b.balance > 0 && $('kcw')) {
        $('kcb').textContent = '$' + b.balance.toFixed(2);
        $('kcw').hidden = false;
      }
    });
  }

  /* ---------- Order status page (/order.html?id=&key=) ---------- */
  function money(s) { return '$' + s; }
  function orderPage(box) {
    var q = new URLSearchParams(location.search);
    var id = q.get('id'), key = q.get('key');
    if (!id || !key) { box.innerHTML = '<p>Open this page from the link in your order email.</p>'; return; }
    call('/orders/' + encodeURIComponent(id) + '?key=' + encodeURIComponent(key)).then(function (res) {
      if (!res.ok) { box.innerHTML = '<p>' + esc(msgOf(res, 'We could not find that order.')) + ' Call or text ' + PHONE + '.</p>'; return; }
      var o = res.json, p = o.pay || {}, h = '';
      h += '<p class="st"><b>Order ' + esc(o.number) + '</b> <span>' + esc(o.label) + '</span></p>';
      if (p.method === 'etransfer' && p.email) {
        h += '<div class="pay-box"><h2>Send your Interac e-Transfer</h2><dl>' +
          '<div><dt>Send to</dt><dd class="mono">' + esc(p.email) + '</dd></div>' +
          '<div><dt>Amount</dt><dd>' + esc(money(p.amount)) + '</dd></div>' +
          '<div><dt>Message</dt><dd class="mono">' + esc(p.message) + '</dd></div></dl>' +
          '<p>Put the message in exactly as shown, so we match your payment to this order. We pack it once the payment lands.' +
          (p.cancel_hours ? ' Unpaid orders are cancelled after ' + esc(p.cancel_hours) + ' hours.' : '') + '</p></div>';
      }
      if (p.method === 'btcpay' && p.url) {
        h += '<p><a class="btn btn-ink" href="' + esc(p.url) + '">Pay in Bitcoin</a></p>';
      }
      if (o.tracking && o.tracking.url) {
        h += '<p>Shipped with ' + esc(o.tracking.carrier) + '. <a href="' + esc(o.tracking.url) + '" rel="noopener">Track parcel ' + esc(o.tracking.number) + '</a></p>';
      }
      h += '<dl class="lines">' + (o.items || []).map(function (i) {
        return '<div><dt>' + esc(i.name) + ' × ' + esc(i.qty) + '</dt><dd>' + esc(money(i.total)) + '</dd></div>';
      }).join('') +
        (o.savings || []).map(function (f) { return '<div><dt>' + esc(f.name) + '</dt><dd>−' + esc(money(String(f.total).replace('-', ''))) + '</dd></div>'; }).join('') +
        '<div><dt>Shipping</dt><dd>' + esc(Number(o.shipping) ? money(o.shipping) : 'Free') + '</dd></div>' +
        '<div class="tot"><dt>Total</dt><dd>' + esc(money(o.total)) + '</dd></div></dl>';
      h += '<p>Questions? Call or text ' + PHONE + '. A person answers.</p>';
      box.innerHTML = h;
    });
  }

  /* ---------- Lot lookup (lab-results.html) ---------- */
  function lot(form) {
    var i = $('lot'), m = $('msg'), r = $('rec');
    var v = i.value.trim().toUpperCase();
    if (!v) { m.textContent = 'Type the lot number from your label.'; return; }
    m.textContent = 'Looking up ' + v + '…';
    busy(form, true);
    call('/lots/' + encodeURIComponent(v)).then(function (res) {
      busy(form, false);
      if (!res.ok) {
        if (r) r.classList.add('off');
        m.textContent = res.status === 404 ? "We can't find lot " + v + '. Check the label, or call or text ' + PHONE + '.' : msgOf(res);
        return;
      }
      var d = res.json;
      if (r) {
        var img = r.querySelector('.hd img'), b = r.querySelector('.hd b'), s = r.querySelector('.hd span'), dd = r.querySelectorAll('dl dd');
        if (img && d.slug) img.src = 'v/' + d.slug + '.webp';
        if (b) b.textContent = d.product;
        if (s) s.textContent = 'Lot ' + d.lot;
        if (dd[0]) dd[0].textContent = d.product;
        if (dd[1]) dd[1].textContent = d.lot;
        if (dd[4] && d.reports) dd[4].textContent = d.reports.length > 1 ? 'Two: manufacturer and independent lab' : 'One on file so far';
        r.classList.remove('off');
      }
      m.textContent = 'Found. ' + d.product + '.';
    });
  }

  /* ---------- Members ---------- */
  function join(form) {
    if (invalid(form)) return;
    var tick = form.querySelector('input[type=checkbox]');
    busy(form, true);
    call('/members/apply', { method: 'POST', body: { email: emailIn(form), consent: tick ? tick.checked : undefined, website: trap(form) } }).then(function (res) {
      busy(form, false);
      say(form, res.ok ? (res.json.message || form.dataset.demo) : msgOf(res));
    });
  }
  function signinLink(form) {
    if (invalid(form)) return;
    busy(form, true);
    call('/members/link', { method: 'POST', body: { email: emailIn(form), website: trap(form) } }).then(function (res) {
      busy(form, false);
      say(form, res.ok ? (res.json.message || form.dataset.demo) : msgOf(res));
    });
  }
  /* The emailed link lands on members.html#signin=<user>.<token>. The token is spent only by this POST,
   * so mail scanners that open links cannot use it up, and it never reaches server logs. */
  function linkSignin(signinForm) {
    var m = /^#signin=(\d+)\.([a-f0-9]{64})$/.exec(location.hash);
    if (!m) return Promise.resolve(false);
    try { history.replaceState(null, '', location.pathname + location.search); } catch (e) {}
    return call('/members/signin', { method: 'POST', body: { u: Number(m[1]), t: m[2] } }).then(function (r) {
      if (!r.ok) say(signinForm, r.status === 0 || r.status >= 500 ? msgOf(r) : 'That sign-in link has expired or was already used. Enter your email for a new one.');
      return r.ok;
    });
  }
  function membersPage(signinForm) {
    var q = new URLSearchParams(location.search).get('signin');
    if (q === 'expired') say(signinForm, 'That sign-in link has expired or was already used. Enter your email for a new one.');
    linkSignin(signinForm).then(function (justIn) { if (justIn) q = 'ok'; return call('/members/me'); }).then(function (res) {
      if (!res.ok || !res.json.signed_in) return;
      call('/coas').then(function (c) {
        var failed = !c.ok || !Array.isArray(c.json);
        var rows = failed ? [] : c.json;
        var sec = document.createElement('section');
        sec.className = 'sec';
        sec.id = 'reports';
        sec.innerHTML = '<div class="head"><h2>Your lab reports.<span>Signed in' + (res.json.name ? ' as ' + esc(res.json.name) : '') + '.</span></h2></div>' +
          (rows.length ? '<div class="tbl"><table><thead><tr><th>Compound</th><th>Lot</th><th>Lab</th><th>Purity</th><th>Tested</th><th></th></tr></thead><tbody>' +
            rows.map(function (x) {
              return '<tr><td>' + esc(x.product) + '</td><td class="mono">' + esc(x.lot) + '</td><td>' + (x.lab === 'local' ? 'Independent lab' : 'Manufacturer') + '</td><td>' + esc(x.purity ? x.purity + '%' : '') + '</td><td>' + esc(x.tested) + '</td><td>' +
                (x.has_pdf ? '<a href="' + API + '/coas/' + encodeURIComponent(x.id) + '/file" target="_blank" rel="noopener">Open PDF</a>' : '') + '</td></tr>';
            }).join('') + '</tbody></table></div>' : failed ? '<p role="alert">' + esc(msgOf(c, 'We could not load your reports right now. Refresh the page, or call or text ' + PHONE + '.')) + '</p>'
            : '<p>No reports are posted yet. We email members when a lot lands.</p>') +
          '<p><button class="btn btn-ink" type="button" id="so">Sign out</button></p>';
        if (!$('rx-reports-css')) {
          var st = document.createElement('style');
          st.id = 'rx-reports-css';
          st.textContent = '#reports .tbl{overflow-x:auto;margin:8px 0 28px}#reports table{width:100%;border-collapse:collapse;font-size:15px}' +
            '#reports th{font:600 12px/1.2 Inter,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#6B6E75;text-align:left;padding:0 18px 12px 0;border-bottom:1px solid rgba(18,19,22,.18)}' +
            '#reports td{padding:16px 18px 16px 0;border-bottom:1px solid rgba(18,19,22,.1);vertical-align:middle;white-space:nowrap}' +
            '#reports td.mono{font-family:"IBM Plex Mono",monospace;font-size:14px}#reports td a{color:#121316;font-weight:600;text-decoration:underline;text-decoration-color:#233766;text-underline-offset:4px}';
          document.head.appendChild(st);
        }
        var main = document.querySelector('main') || document.body;
        main.insertBefore(sec, main.firstChild);
        if (res.json.bond) main.insertBefore(bondPanel(res.json.bond), sec);
        $('so').addEventListener('click', function () { call('/members/signout', { method: 'POST' }).then(function () { location.href = location.pathname; }); });
        if (q === 'ok') sec.scrollIntoView();
        supplierReports(sec);
      });
    });
  }

  /* Reports issued to our supplier for its own batches. Listed apart from RYXA lots. */
  function supplierReports(after) {
    call('/supplier-reports').then(function (c) {
      if (!c.ok || !Array.isArray(c.json) || !c.json.length) return;
      var sec = document.createElement('section');
      sec.className = 'sec';
      sec.id = 'supplier-reports';
      sec.innerHTML = '<div class="head"><h2>Supplier test reports.<span>In our supplier\u2019s name.</span></h2></div>' +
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

  /* The member's RYXA Bond: credit, tier progress, their Link a Lab link, history. */
  function bondPanel(b) {
    var sec = document.createElement('section');
    sec.className = 'sec';
    sec.id = 'bond';
    var d = function (iso) { return iso ? new Date(iso).toLocaleDateString('en-CA', { month: 'short', day: 'numeric', year: 'numeric' }) : ''; };
    var m = function (n) { return '$' + Number(n).toLocaleString('en-CA', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); };
    if (b.excluded) {
      sec.innerHTML = '<div class="head"><h2>RYXA Bond.<span>Not on this account.</span></h2></div><p>Your account has wholesale or Friends &amp; Family pricing, which takes the place of Bond Credit. Questions? Call or text ' + PHONE + '.</p>';
      return sec;
    }
    var pref = b.tier === 'Preferred', pct = Math.min(100, Math.round(b.spend_12m / b.preferred_at * 100));
    var soon = b.expiring && b.expiring[0];
    var h = '<div class="head"><h2>Your RYXA Bond.<span>' + esc(b.tier) + ', ' + b.rate + '% back on every order.</span></h2></div>';
    h += '<div class="bst"><div><small>Bond Credit</small><b>' + m(b.balance) + '</b><span>' + (soon ? esc(m(soon.amount)) + ' expires ' + esc(d(soon.expires)) : 'Earned when an order ships') + '</span></div>' +
      '<div><small>' + (pref ? 'Preferred' : 'Toward Preferred') + '</small><b>' + m(b.spend_12m) + '</b><span>' + (pref ? 'Free shipping on every order and 10% back' : 'of ' + m(b.preferred_at) + ' in 12 months') + '</span>' + (pref ? '' : '<i class="bar"><i style="width:' + pct + '%"></i></i>') + '</div>' +
      '<div><small>Shipping</small><b>' + (b.free_shipping ? 'Free' : 'Over $200') + '</b><span>' + (b.free_shipping ? (pref ? 'On every order' : 'On your first order') : 'Free over $200 on standard') + '</span></div></div>';
    if (b.code_ready) h += '<p class="bnote"><b class="mono">RYXA15</b> is ready: 15% off the products on your next order. Type it at checkout. It cannot be used with Bond Credit on the same order.</p>';
    if (b.ref_link) {
      h += '<div class="blink"><div><h3>Link a Lab</h3><p>Send this link yourself to a researcher you know. They save $25 on a first order of $150 or more, and you get $25 in credit 14 days after it ships. Please do not post it on coupon sites or public social media.</p></div>' +
        '<div class="bcopy"><input class="in mono" id="bref" readonly value="' + esc(b.ref_link) + '" aria-label="Your Link a Lab link"><button class="btn btn-ink" type="button" id="brefc">Copy link</button></div>' +
        (b.referrals.length ? '<p class="bsmall">' + b.referrals.map(function (r) { return esc(d(r.date)) + ': ' + esc(r.status); }).join(' · ') + '</p>' : '') + '</div>';
    }
    if (b.history.length) {
      h += '<div class="tbl"><table><thead><tr><th>Date</th><th>What</th><th>Order</th><th>Amount</th></tr></thead><tbody>' + b.history.map(function (x) {
        return '<tr><td>' + esc(d(x.date)) + '</td><td>' + esc(x.what) + '</td><td class="mono">' + esc(x.order) + '</td><td class="mono">' + (x.amount < 0 ? '−' : '+') + esc(m(Math.abs(x.amount))) + '</td></tr>';
      }).join('') + '</tbody></table></div>';
    }
    h += '<p class="bsmall"><a href="bond.html">How RYXA Bond works</a> · <a href="bond.html#terms">Program terms</a></p>';
    sec.innerHTML = h;
    if (!$('rx-bond-css')) {
      var st = document.createElement('style');
      st.id = 'rx-bond-css';
      st.textContent = '#bond .head h2 span{color:#8E9096}#bond .bst{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0;border-top:1px solid rgba(18,19,22,.18);margin:8px 0 24px}' +
        '#bond .bst>div{padding:18px 18px 18px 0;border-bottom:1px solid rgba(18,19,22,.18);display:grid;gap:6px}#bond .bst>div+div{padding-left:18px;border-left:1px solid rgba(18,19,22,.1)}' +
        '#bond small{font:600 12px/1.2 Inter,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#6B6E75}#bond .bst b{font:600 34px/1.05 Inter,sans-serif;letter-spacing:-.01em;font-variant-numeric:tabular-nums}' +
        '#bond .bst span{color:#4A4D54;font-size:15px}#bond .bar{display:block;height:4px;background:rgba(18,19,22,.12);margin-top:6px}#bond .bar i{display:block;height:4px;background:#233766}' +
        '#bond .bnote{border-left:3px solid #233766;padding:4px 0 4px 14px;margin:0 0 24px}#bond .blink{display:grid;grid-template-columns:1fr 1fr;gap:24px;align-items:center;margin:0 0 28px}' +
        '#bond .blink h3{margin:0 0 6px}#bond .blink p{margin:0}#bond .bcopy{display:flex;gap:8px}#bond .bcopy .in{flex:1;min-width:0}#bond .bsmall{font-size:14px;color:#4A4D54;margin:10px 0 0}' +
        '#bond .tbl{overflow-x:auto;margin:8px 0 18px}#bond table{width:100%;border-collapse:collapse;font-size:15px}#bond th{font:600 12px/1.2 Inter,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#6B6E75;text-align:left;padding:0 18px 12px 0;border-bottom:1px solid rgba(18,19,22,.18)}' +
        '#bond td{padding:12px 18px 12px 0;border-bottom:1px solid rgba(18,19,22,.1);white-space:nowrap}#bond td.mono{font-family:"IBM Plex Mono",monospace;font-size:14px}#bond a{color:#121316;text-decoration:underline;text-decoration-color:#233766;text-underline-offset:4px}' +
        '@media(max-width:760px){#bond .bst{grid-template-columns:1fr}#bond .bst>div+div{padding-left:0;border-left:0}#bond .blink{grid-template-columns:1fr}}';
      document.head.appendChild(st);
    }
    var c = sec.querySelector('#brefc');
    if (c) c.addEventListener('click', function () {
      var i = sec.querySelector('#bref');
      (navigator.clipboard ? navigator.clipboard.writeText(i.value) : Promise.reject()).then(function () { c.textContent = 'Copied'; }, function () { i.select(); });
    });
    return sec;
  }

  /* ---------- Contact and institutions ---------- */
  function contact(form, kind) {
    if (invalid(form)) return;
    var tick = form.querySelector('input[type=checkbox]');
    var body = kind === 'institution'
      ? { kind: kind, organisation: val('i1'), department: val('i2'), name: val('i3'), email: val('i4'), message: val('i5'), consent: !!(tick && tick.checked) }
      : { kind: kind, name: val('c1'), email: val('c2'), reference: val('c3'), message: val('c4') };
    body.website = trap(form);
    busy(form, true);
    call('/contact', { method: 'POST', body: body }).then(function (res) {
      busy(form, false);
      say(form, res.ok ? (res.json.message || form.dataset.demo) : (firstField(res) || {}).text || msgOf(res));
      if (res.ok) form.reset();
    });
  }

  /* ---------- Notify me (any form with data-notify="<product slug>") ---------- */
  function notify(form) {
    if (invalid(form)) return;
    busy(form, true);
    call('/notify', { method: 'POST', body: { email: emailIn(form), slug: form.dataset.notify } }).then(function (res) {
      busy(form, false);
      say(form, res.ok ? res.json.message : msgOf(res));
    });
  }

  function route(form) {
    if (form.id === 'co') return checkout;
    if (form.id === 'find') return lot;
    if (form.hasAttribute('data-notify')) return notify;
    if (!form.hasAttribute('data-demo')) return null;
    if (form.querySelector('#si')) return signinLink;
    if (form.querySelector('#c1')) return function (f) { contact(f, 'contact'); };
    if (form.querySelector('#i1')) return function (f) { contact(f, 'institution'); };
    if (form.querySelector('input[type=email]')) return join;
    return null;
  }

  document.addEventListener('submit', function (e) {
    var form = e.target, fn = form && form.tagName === 'FORM' ? route(form) : null;
    if (!fn) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    fn(form);
  }, true);

  function start() {
    keepRef();
    if ($('kcode')) checkoutBond();
    Array.prototype.forEach.call(document.forms, function (f) { if (route(f) && f.id !== 'find') honeypot(f); });
    var box = $('ord');
    if (box) orderPage(box);
    var si = $('si');
    if (si && si.form) membersPage(si.form);
    // lab-results.html?lot=…: the page's own script ran its demo lookup before this file loaded; run the real one.
    var find = $('find');
    if (find && new URLSearchParams(location.search).get('lot')) lot(find);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
