(() => {
  'use strict';
  const POINTS = {{POINTS_JSON}};
  const cards = [...document.querySelectorAll('.case-card')];
  const filterBtns = [...document.querySelectorAll('[data-filter]')];
  const pointBtns = [...document.querySelectorAll('[data-point]')];
  const searchDesktop = document.getElementById('search-desktop');
  const searchMobile = document.getElementById('search-mobile');
  const crumbHeading = document.getElementById('crumb-heading');
  const resultCount = document.getElementById('result-count');
  const methodLine = document.getElementById('method-line');
  const clearBtn = document.getElementById('clear-btn');
  const emptyEl = document.getElementById('empty');
  const mobileDrawer = document.getElementById('mobile-drawer');

  let category = 'all';
  let activePoint = '';
  let query = '';

  function render() {
    const words = query.trim().toLowerCase().split(/\s+/).filter(Boolean);
    let visible = 0;

    cards.forEach(card => {
      const pts = card.dataset.points ? card.dataset.points.split(' ') : [];
      const catOk = category === 'all' || card.dataset.category === category;
      const ptOk = !activePoint || pts.includes(activePoint);
      const qOk = words.every(w => card.dataset.search.toLowerCase().includes(w));
      const show = catOk && ptOk && qOk;
      card.hidden = !show;
      if (show) visible += 1;

      const practiceEl = card.querySelector('.card-practice');
      if (activePoint && show) {
        const map = JSON.parse(card.dataset.practices || '{}');
        practiceEl.textContent = map[activePoint] || '';
        practiceEl.hidden = !practiceEl.textContent;
      } else {
        practiceEl.textContent = '';
        practiceEl.hidden = true;
      }
    });

    const pt = activePoint ? POINTS[activePoint] : null;
    if (pt) {
      crumbHeading.textContent = pt.module ? `${pt.category} / ${pt.module} / ${pt.title}` : `${pt.category} / ${pt.title}`;
      methodLine.textContent = pt.method;
    } else if (category === '城市') {
      crumbHeading.textContent = '城市案例 · 产业';
      methodLine.textContent = '涵盖过渡性利用、产业升级、建筑功能转型、资源整合与混合开发 5 项借鉴点。';
    } else if (category === '乡村') {
      crumbHeading.textContent = '乡村案例';
      methodLine.textContent = '涵盖业态空间需求、乡村空间底色、空间利用思路与土地与建筑利用路径 4 项借鉴点。';
    } else {
      crumbHeading.textContent = '全部案例';
      methodLine.textContent = '按城乡分类或借鉴点切换，命中卡片将就地展示对应做法。';
    }

    resultCount.textContent = `${visible} 个项目`;
    clearBtn.hidden = category === 'all' && !activePoint && !query.trim();
    emptyEl.hidden = visible !== 0;

    filterBtns.forEach(b => b.setAttribute('aria-pressed', String(!activePoint && b.dataset.filter === category)));
    pointBtns.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.point === activePoint)));
  }

  filterBtns.forEach(btn => btn.addEventListener('click', () => {
    category = btn.dataset.filter;
    activePoint = '';
    render();
  }));

  pointBtns.forEach(btn => btn.addEventListener('click', () => {
    const id = btn.dataset.point;
    if (activePoint === id) {
      activePoint = '';
    } else {
      activePoint = id;
      category = btn.dataset.category;
      if (mobileDrawer && mobileDrawer.open) mobileDrawer.open = false;
    }
    render();
  }));

  function syncSearch(val) {
    query = val;
    if (searchDesktop.value !== val) searchDesktop.value = val;
    if (searchMobile.value !== val) searchMobile.value = val;
    render();
  }
  searchDesktop.addEventListener('input', e => syncSearch(e.target.value));
  searchMobile.addEventListener('input', e => syncSearch(e.target.value));

  function resetAll() {
    category = 'all';
    activePoint = '';
    syncSearch('');
  }
  clearBtn.addEventListener('click', resetAll);
  document.getElementById('reset-all').addEventListener('click', resetAll);
})();