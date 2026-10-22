(() => {
  'use strict';
  const photos = [...document.querySelectorAll('.photo')];
  const dialog = document.querySelector('#viewer');
  const image = document.querySelector('#viewer-image');
  const caption = document.querySelector('#viewer-caption');
  const credit = document.querySelector('#viewer-credit');
  const counter = document.querySelector('#viewer-count');
  const stage = document.querySelector('.viewer-stage');
  let current = 0;
  let trigger = null;
  let previousOverflow = '';
  let touchStart = null;

  function show(index) {
    current = (index + photos.length) % photos.length;
    const photo = photos[current];
    const source = photo.querySelector('img');
    image.src = source.src;
    image.alt = source.alt;
    caption.textContent = source.alt;
    counter.textContent = `${String(current + 1).padStart(2, '0')} / ${String(photos.length).padStart(2, '0')}`;
    credit.replaceChildren(photo.querySelector('.photo-credit').content.cloneNode(true));
  }

  function close() {
    if (dialog.open) dialog.close();
  }

  photos.forEach((photo, index) => {
    photo.addEventListener('click', () => {
      trigger = photo;
      show(index);
      previousOverflow = document.body.style.overflow;
      dialog.showModal();
      document.body.style.overflow = 'hidden';
      document.querySelector('#close-viewer').focus();
    });
  });
  document.querySelector('#close-viewer').addEventListener('click', close);
  document.querySelector('#prev-photo').addEventListener('click', () => show(current - 1));
  document.querySelector('#next-photo').addEventListener('click', () => show(current + 1));
  dialog.addEventListener('close', () => {
    document.body.style.overflow = previousOverflow;
    touchStart = null;
    trigger?.focus({preventScroll: true});
  });
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const box = dialog.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) close();
  });
  dialog.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault();
      show(current + (event.key === 'ArrowLeft' ? -1 : 1));
    }
    // Native dialog supplies Esc, focus trapping and inert background content.
  });
  stage.addEventListener('touchstart', event => {
    touchStart = event.touches.length === 1
      ? {x: event.touches[0].clientX, y: event.touches[0].clientY}
      : null;
  }, {passive: true});
  stage.addEventListener('touchend', event => {
    if (!touchStart || event.changedTouches.length !== 1 || event.touches.length) return;
    const touch = event.changedTouches[0];
    const dx = touch.clientX - touchStart.x;
    const dy = touch.clientY - touchStart.y;
    if (Math.abs(dx) > 55 && Math.abs(dx) > Math.abs(dy) * 1.3) show(current + (dx < 0 ? 1 : -1));
    touchStart = null;
  }, {passive: true});
  stage.addEventListener('touchcancel', () => { touchStart = null; }, {passive: true});
  document.querySelectorAll('.tag').forEach(tag => {
    tag.addEventListener('click', () => {
      const target = document.getElementById(tag.hash.slice(1));
      if (target) target.focus({preventScroll: true});
    });
  });
})();
