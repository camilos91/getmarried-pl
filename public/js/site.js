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


// Formularz kontaktowy: wysyłka przez fetch na /api/kontakt (bez JS działa zwykły POST z przekierowaniem)
(function () {
  document.querySelectorAll('form[name="kontakt"]').forEach(function (f) {
    var msg = f.querySelector('.form-msg');
    var btn = f.querySelector('button[type="submit"]');
    f.addEventListener('submit', function (ev) {
      if (!window.fetch || !window.FormData) return;
      ev.preventDefault();
      if (msg) { msg.textContent = 'Wysyłanie…'; msg.className = 'wide form-msg'; }
      if (btn) btn.disabled = true;
      fetch(f.action, { method: 'POST', body: new FormData(f), headers: { Accept: 'application/json' } })
        .then(function (r) { return r.json().catch(function () { return { ok: false, message: 'Nie udało się wysłać wiadomości.' }; }); })
        .then(function (d) {
          if (msg) { msg.textContent = d.message; msg.className = 'wide form-msg ' + (d.ok ? 'ok' : 'err'); }
          if (d.ok) f.reset();
        })
        .catch(function () { if (msg) { msg.textContent = 'Brak połączenia. Spróbujcie ponownie lub zadzwońcie: 794 789 949.'; msg.className = 'wide form-msg err'; } })
        .finally(function () {
          if (btn) btn.disabled = false;
          if (window.turnstile) { try { window.turnstile.reset(); } catch (e) {} }
        });
    });
  });
})();
