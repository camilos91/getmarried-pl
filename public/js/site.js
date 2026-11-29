// GetMarried — menu mobilne i lekkie osadzanie wideo (YouTube/Vimeo ładowane dopiero po kliknięciu)
(function () {
  var hdr = document.querySelector('.hdr');
  var burger = document.querySelector('.burger');
  if (hdr && burger) {
    burger.addEventListener('click', function () {
      var open = hdr.classList.toggle('open');
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }
  document.querySelectorAll('.yt').forEach(function (el) {
    var btn = el.querySelector('button');
    if (!btn) return;
    btn.addEventListener('click', function () {
      var id = el.getAttribute('data-id');
      var src = el.getAttribute('data-src') === 'vimeo'
        ? 'https://player.vimeo.com/video/' + id + '?autoplay=1'
        : 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&rel=0';
      var f = document.createElement('iframe');
      f.src = src;
      f.title = el.getAttribute('data-title') || 'Film';
      f.allow = 'autoplay; fullscreen; picture-in-picture';
      f.allowFullscreen = true;
      el.innerHTML = '';
      el.appendChild(f);
    });
  });
})();

// Zgoda na cookies (Consent Mode v2) + zdarzenia GA4
(function () {
  var KEY = 'gm_consent';
  var box = document.getElementById('cc');
  function get() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function set(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }
  function send(name, params) { if (typeof gtag === 'function') gtag('event', name, params || {}); }

  if (box) {
    if (!get()) box.hidden = false;
    box.addEventListener('click', function (ev) {
      var b = ev.target.closest('[data-cc]');
      if (!b) return;
      var v = b.getAttribute('data-cc');
      set(v);
      if (typeof gtag === 'function') {
        gtag('consent', 'update', { analytics_storage: v === 'granted' ? 'granted' : 'denied' });
      }
      box.hidden = true;
    });
  }
  document.querySelectorAll('.cc-open').forEach(function (b) {
    b.addEventListener('click', function () { if (box) { box.hidden = false; box.querySelector('button').focus(); } });
  });

  document.addEventListener('click', function (ev) {
    var a = ev.target.closest('a[href^="tel:"], a[href^="mailto:"]');
    if (!a) return;
    var href = a.getAttribute('href');
    if (href.indexOf('tel:') === 0) send('click_phone', { link_url: href, page_path: location.pathname, transport_type: 'beacon' });
    else send('click_email', { link_url: href, page_path: location.pathname, transport_type: 'beacon' });
  });

  document.querySelectorAll('form[name="kontakt"]').forEach(function (f) {
    f.addEventListener('submit', function () {
      var pk = f.querySelector('[name="pakiet"]');
      send('generate_lead', { form_name: 'kontakt', package: pk ? pk.value : '', page_path: location.pathname, transport_type: 'beacon' });
    });
  });
})();
