const API = '';   // same origin when served by FastAPI

// ── DOM refs ───────────────────────────────────────────────────
const input        = document.getElementById('searchInput');
const clearBtn     = document.getElementById('clearBtn');
const searchBtn    = document.getElementById('searchBtn');
const suggBox      = document.getElementById('suggestionsBox');
const suggList     = document.getElementById('suggestionsList');
const suggFooter   = document.getElementById('suggestionsFooter');
const cacheInfo    = document.getElementById('cacheInfo');
const resultEl     = document.getElementById('searchResult');
const resultText   = document.getElementById('resultText');
const trendingGrid = document.getElementById('trendingGrid');

const statHitRate       = document.getElementById('statHitRate');
const statP95           = document.getElementById('statP95');
const statWriteReduction= document.getElementById('statWriteReduction');
const statNode          = document.getElementById('statNode');

// debug panel
const debugInfo   = document.getElementById('debugInfo');
const dbgPrefix   = document.getElementById('dbgPrefix');
const dbgNode     = document.getElementById('dbgNode');
const dbgKey      = document.getElementById('dbgKey');
const dbgStatus   = document.getElementById('dbgStatus');
const dbgTtl      = document.getElementById('dbgTtl');

let debounceTimer = null;
let activeIndex   = -1;
let currentItems  = [];

// ── Input handling ─────────────────────────────────────────────
input.addEventListener('input', () => {
  const q = input.value.trim();
  clearBtn.classList.toggle('visible', q.length > 0);
  clearTimeout(debounceTimer);

  if (q.length < 3) { hideSuggestions(); return; }

  debounceTimer = setTimeout(() => {
    fetchSuggestions(q);
  }, 300);
});

// ── Keyboard nav ───────────────────────────────────────────────
input.addEventListener('keydown', e => {
  const items = suggList.querySelectorAll('li[data-idx]');

  if (e.key === 'ArrowDown') {
    e.preventDefault();
    activeIndex = Math.min(activeIndex + 1, items.length - 1);
    highlightActive(items);
  } else if (e.key === 'ArrowUp') {
    e.preventDefault();
    activeIndex = Math.max(activeIndex - 1, -1);
    highlightActive(items);
  } else if (e.key === 'Tab' && activeIndex >= 0 && currentItems[activeIndex]) {
    // Tab → copy suggestion to input box (class notes requirement)
    e.preventDefault();
    input.value = currentItems[activeIndex].query;
    clearBtn.classList.add('visible');
    hideSuggestions();
  } else if (e.key === 'Enter') {
    if (activeIndex >= 0 && currentItems[activeIndex]) {
      input.value = currentItems[activeIndex].query;
    }
    hideSuggestions();
    submitSearch(input.value.trim());
  } else if (e.key === 'Escape') {
    hideSuggestions();
  }
});

function highlightActive(items) {
  items.forEach((li, i) => li.classList.toggle('active', i === activeIndex));
  if (activeIndex >= 0 && items[activeIndex]) {
    items[activeIndex].scrollIntoView({ block: 'nearest' });
  }
}

// ── Fetch suggestions ──────────────────────────────────────────
async function fetchSuggestions(q) {
  try {
    const res  = await fetch(`${API}/suggest?q=${encodeURIComponent(q)}`);
    if (!res.ok) { hideSuggestions(); return; }
    const data = await res.json();

    currentItems = data.suggestions || [];
    renderSuggestions(q, currentItems, data);
    updateStatsFromSuggest(data);
    // Use hit/miss from the suggest response itself — accurate because it's
    // checked BEFORE the cache is populated on a miss.
    updateDebugPanel(data);
  } catch {
    hideSuggestions();
  }
}

function renderSuggestions(query, items, meta) {
  activeIndex = -1;
  suggList.innerHTML = '';

  if (!items.length) {
    suggList.innerHTML = '<li class="sugg-empty">No suggestions found</li>';
    suggBox.classList.remove('hidden');
    suggFooter.classList.add('hidden');
    return;
  }

  items.forEach((item, i) => {
    const li = document.createElement('li');
    li.setAttribute('data-idx', i);
    li.setAttribute('role', 'option');

    // highlight matched prefix
    const q = query.toLowerCase();
    const t = item.query;
    const mi = t.toLowerCase().indexOf(q);
    const hl = mi !== -1
      ? esc(t.slice(0, mi)) + `<mark>${esc(t.slice(mi, mi + q.length))}</mark>` + esc(t.slice(mi + q.length))
      : esc(t);

    li.innerHTML = `
      <span class="sugg-left">
        <span class="sugg-rank">${i + 1}</span>
        <span class="sugg-text">${hl}</span>
      </span>
      <span class="sugg-count">${fmt(item.count)}</span>
    `;

    li.addEventListener('mousedown', e => {
      e.preventDefault();
      input.value = item.query;
      clearBtn.classList.add('visible');
      hideSuggestions();
      submitSearch(item.query);
    });

    suggList.appendChild(li);
  });

  // footer: cache hit/miss + node
  if (meta && meta.cache_node !== undefined) {
    const hitStr = meta.cache_hit ? '✅ Cache HIT' : '⚡ Cache MISS (rebuilt)';
    cacheInfo.textContent = `${hitStr}  ·  Node: ${meta.cache_node}  ·  ${meta.latency_ms} ms`;
    suggFooter.classList.remove('hidden');
  } else {
    suggFooter.classList.add('hidden');
  }

  suggBox.classList.remove('hidden');
}

function updateStatsFromSuggest(data) {
  if (data.cache_node) statNode.textContent = data.cache_node + (data.cache_hit ? ' ✓' : ' ✗');
  if (data.latency_ms !== undefined) statP95.textContent = data.latency_ms + ' ms';
  fetchStats();
}

// ── Submit search ──────────────────────────────────────────────
searchBtn.addEventListener('click', () => submitSearch(input.value.trim()));

async function submitSearch(query) {
  if (!query) return;
  hideSuggestions();
  try {
    const res  = await fetch(`${API}/search`, {
      method : 'POST',
      headers: { 'Content-Type': 'application/json' },
      body   : JSON.stringify({ query }),
    });
    const data = await res.json();
    resultText.innerHTML = `<strong>${esc(data.query)}</strong> — ${esc(data.message)}`;
    resultEl.classList.remove('hidden');
  } catch {
    resultText.textContent = 'Search request failed';
    resultEl.classList.remove('hidden');
  }
  fetchStats();
  setTimeout(fetchTrending, 600);
}

// ── Clear ──────────────────────────────────────────────────────
clearBtn.addEventListener('click', () => {
  input.value = '';
  clearBtn.classList.remove('visible');
  hideSuggestions();
  resultEl.classList.add('hidden');
  resetDebug();
  input.focus();
});

document.addEventListener('click', e => {
  if (!e.target.closest('#searchContainer')) hideSuggestions();
});

function hideSuggestions() {
  suggBox.classList.add('hidden');
  suggList.innerHTML = '';
  activeIndex = -1;
}

// ── Cache debug ────────────────────────────────────────────────
// Populated directly from /suggest response — accurate because hit/miss is
// captured before the cache is written on a miss (no separate API call needed).
function updateDebugPanel(data) {
  if (!data.cache_node) return;
  dbgPrefix.textContent = data.query;
  dbgNode.textContent   = data.cache_node;
  dbgKey.textContent    = data.cache_key  || '—';
  const ttl = data.ttl_seconds;
  dbgTtl.textContent    = (ttl != null && ttl >= 0) ? `${ttl}s` : 'expired';
  dbgStatus.innerHTML   = data.cache_hit
    ? '<span class="badge-hit">HIT</span>'
    : '<span class="badge-miss">MISS</span>';
  debugInfo.classList.remove('hidden');
  const hint = document.querySelector('.debug-hint');
  if (hint) hint.style.display = 'none';
}

function resetDebug() {
  debugInfo.classList.add('hidden');
  const hint = document.querySelector('.debug-hint');
  if (hint) hint.style.display = '';
}

// ── Trending ───────────────────────────────────────────────────
async function fetchTrending() {
  try {
    const res  = await fetch(`${API}/trending`);
    if (!res.ok) throw new Error();
    const data = await res.json();
    renderTrending(data.trending || []);
  } catch {
    trendingGrid.innerHTML = '<p style="padding:20px;color:var(--text3);font-size:13px;text-align:center">Start Docker to see trending data.</p>';
  }
}

function renderTrending(items) {
  if (!items.length) {
    trendingGrid.innerHTML = '<p style="padding:20px;color:var(--text3);font-size:13px;text-align:center">No data yet.</p>';
    return;
  }
  const rankClass = i => i === 0 ? 'gold' : i === 1 ? 'silver' : i === 2 ? 'bronze' : '';
  trendingGrid.innerHTML = items.map((item, i) => `
    <div class="trend-item" onclick="fillSearch(${JSON.stringify(item.query)})">
      <span class="trend-rank ${rankClass(i)}">${i + 1}</span>
      <span class="trend-query">${esc(item.query)}</span>
      <span class="trend-count">${fmt(item.count)}</span>
    </div>
  `).join('');
}

function fillSearch(query) {
  input.value = query;
  clearBtn.classList.add('visible');
  hideSuggestions();
  fetchSuggestions(query);
  input.focus();
}

// ── Global stats ───────────────────────────────────────────────
async function fetchStats() {
  try {
    const res  = await fetch(`${API}/metrics`);
    if (!res.ok) return;
    const d = await res.json();
    if (d.cache_hit_rate)   statHitRate.textContent       = d.cache_hit_rate;
    if (d.p95_latency_ms != null) statP95.textContent     = d.p95_latency_ms + ' ms';
    if (d.batch?.write_reduction) statWriteReduction.textContent = d.batch.write_reduction;
  } catch { /* backend offline */ }
}

// ── Helpers ────────────────────────────────────────────────────
function esc(s) {
  return String(s)
    .replace(/&/g,'&amp;').replace(/</g,'&lt;')
    .replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}
function fmt(n) {
  if (n >= 1_000_000) return (n/1_000_000).toFixed(1) + 'M';
  if (n >= 1_000)     return (n/1_000).toFixed(1) + 'K';
  return String(n);
}

// ── Init ───────────────────────────────────────────────────────
fetchTrending();
fetchStats();
setInterval(fetchTrending, 30_000);
setInterval(fetchStats, 10_000);
