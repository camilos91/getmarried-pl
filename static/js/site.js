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

