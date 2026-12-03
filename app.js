// 吉他谱库：读 guitar.json，搜索 + 类型筛选，PDF 在新标签打开，图片就地预览
const grid = document.getElementById('grid');
const q = document.getElementById('q');
const kind = document.getElementById('kind');
const countEl = document.getElementById('count');
const emptyEl = document.getElementById('empty');

let items = [];

function encodePath(p) {
  return p.split('/').map(encodeURIComponent).join('/');
}

function render(list) {
  grid.innerHTML = '';
  const frag = document.createDocumentFragment();
  for (const it of list) {
    const url = encodePath(it.file);
    const card = document.createElement(it.kind === 'pdf' ? 'a' : 'div');
    card.className = 'card';
    if (it.kind === 'pdf') {
      card.href = url;
      card.target = '_blank';
      card.rel = 'noopener';
    }
    const preview = it.kind === 'pdf'
      ? '<div class="thumb pdf">PDF</div>'
      : `<img class="thumb" src="${url}" alt="${it.title}" loading="lazy">`;
    card.innerHTML = `
      ${preview}
      <div class="title">${it.title || it.name}</div>
      <div class="meta">${[it.artist, it.key].filter(Boolean).join(' · ') || it.kind.toUpperCase()}</div>`;
    frag.appendChild(card);
  }
  grid.appendChild(frag);
  emptyEl.hidden = list.length > 0;
  countEl.textContent = `${list.length} / ${items.length}`;
}

function apply() {
  const kw = q.value.trim().toLowerCase();
  const k = kind.value;
  render(items.filter((it) => {
    if (k && it.kind !== k) return false;
    if (!kw) return true;
    return it.tags.some((t) => t.toLowerCase().includes(kw));
  }));
}

fetch('guitar.json')
  .then((r) => r.json())
  .then((d) => { items = d.items || []; apply(); })
  .catch(() => { emptyEl.hidden = false; emptyEl.textContent = 'guitar.json 加载失败'; });

q.addEventListener('input', apply);
kind.addEventListener('change', apply);
