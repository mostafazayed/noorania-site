// Someone who came from a share card (its QR code or link carries ?s=card): shows the app first,
// names the store links after the card, and counts the visit and the store button.
(function () {
  if (new URLSearchParams(location.search).get('s') !== 'card') return;
  var app = document.getElementById('app');
  if (!app) return;
  app.parentNode.insertBefore(app, app.parentNode.firstChild);
  function count(name, extra) { if (window.gtag) gtag('event', name, extra || {}); }
  count('card_visit');
  app.querySelectorAll('.store-btn').forEach(function (link) {
    link.href = link.href
      .replace(/([?&]ct=)[^&]+/, '$1share_card')
      .replace(/(utm_campaign%3D)[^%&]+/, '$1share_card')
      .replace(/utm_source%3D[^%&]+/, 'utm_source%3Dshare_card');
    link.addEventListener('click', function () {
      count('card_store_click', { store: link.classList.contains('apple') ? 'apple' : 'play' });
    });
  });
  // The same page in another language is still the same visit.
  document.querySelectorAll('.languages a').forEach(function (link) {
    link.search = '?s=card';
  });
})();
