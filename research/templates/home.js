(() => {
  'use strict';
  const grid = document.querySelector('#case-grid');
  const cards = [...grid.querySelectorAll('.case-card')];
  const filters = [...document.querySelectorAll('[data-filter]')];
  const views = [...document.querySelectorAll('button[data-view]')];
  const input = document.querySelector('#search');
  let point = '';
  const points = [...document.querySelectorAll('[data-point]')];
  points.forEach(button => button.addEventListener('click', () => {
    point = point === button.dataset.point ? '' : button.dataset.point;
    category = button.dataset.category;
    applyFilter();
  }));
  let category = 'all';
  function applyFilter() {
    const words = input.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    let count = 0;
    cards.forEach(card => {
      const matches = (category === 'all' || card.dataset.category === category) && (!point || card.dataset.points.split(" ").includes(point)) && words.every(word => card.dataset.search.toLocaleLowerCase().includes(word));
      card.hidden = !matches;
      if (matches) count += 1;
    });
    const active = points.find(button => button.dataset.point === point);
    const description = document.querySelector('#point-description');
    description.hidden = !active;
    description.querySelector('h3').textContent = active ? active.dataset.title : '';
    description.querySelector('p').textContent = active ? active.dataset.method : '';
    const list = description.querySelector('ul');
    list.replaceChildren();
    for (const example of active ? JSON.parse(active.dataset.examples) : []) {
      const row = document.createElement('li');
      const link = document.createElement('a');
      link.href = 'cases/' + example.project + '.html';
      link.textContent = example.name;
      row.append(link, document.createTextNode('　' + example.heading));
      list.append(row);
    }
    document.querySelectorAll('[data-topic-category]').forEach(group => {
      group.hidden = category !== 'all' && group.dataset.topicCategory !== category;
    });
    grid.classList.toggle('is-filtered', count !== cards.length);
    document.querySelector('#result-count').textContent = count + ' 个项目';
    document.querySelector('#empty').hidden = count !== 0;
    points.forEach(button => button.setAttribute("aria-pressed", String(point === button.dataset.point)));
    filters.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.filter === category)));
  }
  filters.forEach(button => button.addEventListener('click', () => { category = button.dataset.filter; point = ''; applyFilter(); }));
  input.addEventListener('input', applyFilter);
  views.forEach(button => button.addEventListener('click', () => {
    grid.dataset.view = button.dataset.view;
    views.forEach(item => item.setAttribute('aria-pressed', String(item === button)));
  }));
  document.querySelector('#reset').addEventListener('click', () => { category = 'all'; point = ''; input.value = ''; applyFilter(); input.focus(); });
})();
