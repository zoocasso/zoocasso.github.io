// click-to-enlarge for real screens; Esc or click closes. The viewer is added on the first click only,
// so pages carry no empty <img> until it is needed
(() => {
  let lb, li;
  const open = i => {
    if (!lb) {
      lb = document.createElement('div'); lb.id = 'lb';
      li = document.createElement('img'); lb.appendChild(li); document.body.appendChild(lb);
      lb.addEventListener('click', () => lb.classList.remove('on'));
    }
    li.src = i.dataset.full || i.src; li.alt = i.alt; lb.classList.add('on');
  };
  document.querySelectorAll('img[data-full]').forEach(i => i.addEventListener('click', () => open(i)));
  addEventListener('keydown', e => { if (e.key === 'Escape' && lb) lb.classList.remove('on'); });
})();

// the moving drawings run only while on screen; with reduced motion they hold one frame
(() => {
  const L = [...document.querySelectorAll('.wide[data-still]')]; if (!L.length) return;
  const small = matchMedia('(max-width: 820px)');   // phones: drawings with a stacked layout switch their frame
  const fit = () => L.forEach(s => { if (!s.dataset.phone) return; s.dataset.wide ??= s.getAttribute('viewBox'); s.classList.toggle('ph', small.matches); s.setAttribute('viewBox', small.matches ? s.dataset.phone : s.dataset.wide); });
  fit(); small.addEventListener('change', fit);
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  const set = (s, on) => { if (calm.matches) { s.setCurrentTime(+s.dataset.still); s.pauseAnimations(); } else if (on) s.unpauseAnimations(); else s.pauseAnimations(); };
  L.forEach(s => set(s, false));
  const io = new IntersectionObserver(es => es.forEach(e => set(e.target, e.isIntersecting)), { threshold: .15 });
  L.forEach(s => io.observe(s));
})();
