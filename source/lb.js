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
