(function () {
  // Pasek zdjęć: przyciski przewijania
  var track = document.querySelector('.strip__track');
  document.querySelectorAll('[data-strip]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var dir = btn.getAttribute('data-strip') === 'next' ? 1 : -1;
      track.scrollBy({ left: dir * track.clientWidth * 0.8, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    });
  });

  // Menu na telefonie
  var menuBtn = document.querySelector('.menu-btn');
  var menu = document.getElementById('menu');
  if (menuBtn && menu) {
    var setMenu = function (open) {
      menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
      document.body.classList.toggle('menu-open', open);
    };
    var isOpen = function () { return menuBtn.getAttribute('aria-expanded') === 'true'; };
    menuBtn.addEventListener('click', function () { setMenu(!isOpen()); });
    menu.addEventListener('click', function (e) { if (e.target.closest('a')) setMenu(false); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && isOpen()) { setMenu(false); menuBtn.focus(); }
    });
    document.addEventListener('click', function (e) {
      if (isOpen() && !e.target.closest('.top')) setMenu(false);
    });
    matchMedia('(min-width: 901px)').addEventListener('change', function (m) { if (m.matches) setMenu(false); });
  }

  // Adres e-mail: kopiuj do schowka przy kliknięciu (na komputerze bez programu pocztowego mailto nic nie otwiera)
  document.querySelectorAll('a[href^="mailto:"]').forEach(function (a) {
    a.addEventListener('click', function () {
      var addr = a.getAttribute('href').slice(7).split('?')[0];
      if (!navigator.clipboard) return;
      navigator.clipboard.writeText(addr).then(function () {
        a.setAttribute('data-copied', '');
        clearTimeout(a._copied);
        a._copied = setTimeout(function () { a.removeAttribute('data-copied'); }, 2500);
      }, function () {});
    });
  });

  // Podgląd zdjęć
  var box = document.querySelector('.lightbox');
  if (!box || typeof box.showModal !== 'function') return;
  var img = box.querySelector('.lightbox__stage img');
  var cap = box.querySelector('.lightbox__caption');
  var count = box.querySelector('.lightbox__count');
  var items = [];
  var index = 0;
  var opener = null;

  function show(i) {
    index = (i + items.length) % items.length;
    var b = items[index];
    var t = b.querySelector('img');
    img.src = b.getAttribute('data-full');
    img.alt = t.alt;
    cap.textContent = t.alt;
    count.textContent = (index + 1) + ' / ' + items.length;
  }

  document.querySelectorAll('.gallery').forEach(function (g) {
    var list = Array.prototype.slice.call(g.querySelectorAll('button'));
    list.forEach(function (b, i) {
      b.addEventListener('click', function () {
        items = list; opener = b; show(i); box.showModal();
      });
    });
  });

  box.querySelector('.lightbox__prev').addEventListener('click', function () { show(index - 1); });
  box.querySelector('.lightbox__next').addEventListener('click', function () { show(index + 1); });
  box.querySelector('.lightbox__close').addEventListener('click', function () { box.close(); });
  box.addEventListener('close', function () { img.removeAttribute('src'); if (opener) opener.focus(); });
  box.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowLeft') show(index - 1);
    if (e.key === 'ArrowRight') show(index + 1);
  });

  var x0 = null;
  box.addEventListener('pointerdown', function (e) { x0 = e.clientX; });
  box.addEventListener('pointerup', function (e) {
    if (x0 === null) return;
    var dx = e.clientX - x0; x0 = null;
    if (Math.abs(dx) > 50) show(index + (dx < 0 ? 1 : -1));
  });
})();
