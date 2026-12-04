/* WhatsApp chat button: opens a chat with the RYXA Labs WhatsApp (Rochelle's phone).
 * The link is the account's own share link from its QR code, so no phone number is published.
 * If the QR code is ever reset in WhatsApp, this link stops working: put the new one here.
 * Sits bottom right and rises above the site's own bottom bars (.bar on phones, .fsb when shown). */
(function () {
  'use strict';
  var LINK = 'https://wa.me/qr/U5OJQMDASQOVE1';
  if (document.getElementById('rx-wa')) return;

  var css = '#rx-wa{position:fixed;right:16px;bottom:16px;z-index:40;display:flex;align-items:center;gap:10px;' +
    'height:52px;padding:0 18px 0 14px;border-radius:26px;background:#121316;color:#F5F3EE;text-decoration:none;' +
    'border:1px solid rgba(245,243,238,.18);box-shadow:0 6px 20px rgba(18,19,22,.28);' +
    "font:500 15px/1 Inter,system-ui,sans-serif;letter-spacing:.005em;" +
    'transition:bottom .3s cubic-bezier(.2,.7,.2,1),transform .15s ease,border-color .15s ease}' +
    '#rx-wa:hover{border-color:rgba(245,243,238,.42);transform:translateY(-1px)}' +
    '#rx-wa:focus-visible{outline:2px solid #9AA8CF;outline-offset:3px}' +
    '#rx-wa svg{width:26px;height:26px;flex:none}' +
    '@media (max-width:720px){#rx-wa{width:52px;padding:0;justify-content:center;right:14px}#rx-wa span{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}}' +
    '@media print{#rx-wa{display:none}}';
  var icon = '<svg viewBox="0 0 32 32" aria-hidden="true"><path fill="#25D366" d="M16 3C8.8 3 3 8.7 3 15.8c0 2.3.6 4.5 1.8 6.5L3 29l6.9-1.8c1.9 1 4 1.6 6.1 1.6 7.2 0 13-5.7 13-12.8S23.2 3 16 3z"/>' +
    '<path fill="#fff" d="M12.1 9.6c-.3-.6-.6-.6-.9-.6h-.8c-.3 0-.7.1-1 .5-.4.4-1.4 1.3-1.4 3.2s1.4 3.7 1.6 4c.2.3 2.7 4.3 6.7 5.8 3.3 1.3 4 1 4.7 1 .7-.1 2.3-.9 2.7-1.8.3-.9.3-1.7.2-1.8-.1-.2-.4-.3-.8-.5s-2.3-1.1-2.6-1.2c-.4-.1-.6-.2-.9.2-.3.4-1 1.2-1.2 1.5-.2.3-.4.3-.8.1-.4-.2-1.6-.6-3.1-1.9-1.1-1-1.9-2.3-2.1-2.7-.2-.4 0-.6.2-.8l.6-.7c.2-.2.3-.4.4-.7.1-.3.1-.5 0-.7l-1.2-2.9z"/></svg>';

  function mount() {
    var st = document.createElement('style');
    st.textContent = css;
    document.head.appendChild(st);
    var a = document.createElement('a');
    a.id = 'rx-wa';
    a.href = LINK;
    a.target = '_blank';
    a.rel = 'noopener';
    a.setAttribute('aria-label', 'Chat with RYXA Labs on WhatsApp');
    a.innerHTML = icon + '<span>Chat on WhatsApp</span>';
    document.body.appendChild(a);

    /* Rise above any fixed bar that is on screen at the bottom. */
    var queued = false;
    function place() {
      queued = false;
      var lift = 0, vh = window.innerHeight, bars = document.querySelectorAll('.bar,.fsb');
      for (var i = 0; i < bars.length; i++) {
        var b = bars[i];
        if (getComputedStyle(b).position !== 'fixed') continue;
        var r = b.getBoundingClientRect();
        if (r.height && r.top < vh - 1) lift = Math.max(lift, vh - r.top);
      }
      a.style.bottom = (16 + lift) + 'px';
    }
    function later() { if (!queued) { queued = true; requestAnimationFrame(place); } }
    window.addEventListener('scroll', later, { passive: true });
    window.addEventListener('resize', later);
    /* Bars can be added later by page scripts and slide in with a transition. */
    document.addEventListener('transitionend', later, true);
    new MutationObserver(later).observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ['class'] });
    place();
  }
  if (document.body) mount(); else document.addEventListener('DOMContentLoaded', mount);
})();
