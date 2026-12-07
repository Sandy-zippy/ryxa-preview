/* One product card for home, shop and product-page cross-sells (7 Dec 2026).
   p = catalogue row [slug, name, strength, family, image, [price1, price5, price10]]; needs RX_IMG, RX_HREF, money. */
window.RX_CARD = function (p, i) {
  var e = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var pr = p[5], lazy = (i || 0) > 7 ? ' loading="lazy"' : '';
  return '<li class="sf-c" data-f="' + p[3] + '"><a href="' + RX_HREF(p) + '"><span class="im"><img src="' + RX_IMG(p[4]) + '" alt="RYXA Labs ' + e(p[1]) + ' ' + e(p[2]) + ' vial"' + lazy + ' width="800" height="1000"></span>' +
    '<span class="bd"><b>' + e(p[1]) + '</b><span class="mg">' + e(p[2]) + '</span><span class="pr"><strong>' + money(pr[0]) + '</strong><em>' + money(pr[1]) + ' at 5+ · ' + money(pr[2]) + ' at 10+</em></span></span></a>' +
    '<button class="btn btn-ink qa" type="button" data-qa="' + p[0] + '">Add to cart</button></li>';
};
