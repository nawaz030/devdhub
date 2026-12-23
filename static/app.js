const API_BASE = "";  // same-origin; FastAPI serves this file too

// --- Session id (Stage A favorites, no auth) ---
function getSessionId() {
  let id = localStorage.getItem("devops_hub_session_id");
  if (!id) {
    id = crypto.randomUUID();
    localStorage.setItem("devops_hub_session_id", id);
  }
  return id;
}
const SESSION_ID = getSessionId();

// --- State ---
let services = [];
let currentServiceSlug = null;
let currentCategorySlug = null;
let showingFavorites = false;

// --- DOM refs ---
const sidebar = document.getElementById("sidebar");
const content = document.getElementById("content");
const searchInput = document.getElementById("search-input");
const searchBtn = document.getElementById("search-btn");
const favoritesToggle = document.getElementById("favorites-toggle");

// --- Init ---
async function init() {
  try {
    const res = await fetch(`${API_BASE}/services`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    services = await res.json();
    renderSidebar();
  } catch (err) {
    sidebar.innerHTML = `<div class="error-state">Failed to load services: ${err.message}</div>`;
  }
}

function renderSidebar() {
  sidebar.innerHTML = "";
  services.forEach((service) => {
    const wrap = document.createElement("div");
    wrap.className = "service-item";

    const btn = document.createElement("button");
    btn.className = "service-btn" + (service.slug === currentServiceSlug ? " active" : "");
    btn.textContent = service.name;
    btn.onclick = () => selectService(service.slug);
    wrap.appendChild(btn);

    if (service.slug === currentServiceSlug) {
      const catList = document.createElement("div");
      catList.className = "category-list";
      catList.id = "category-list";
      catList.innerHTML = `<div class="loading">Loading categories...</div>`;
      wrap.appendChild(catList);
      loadCategories(service.slug, catList);
    }

    sidebar.appendChild(wrap);
  });
}

async function loadCategories(serviceSlug, container) {
  try {
    const res = await fetch(`${API_BASE}/services/${serviceSlug}/categories`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const categories = await res.json();
    container.innerHTML = "";
    categories.forEach((cat) => {
      const btn = document.createElement("button");
      btn.className = "category-btn" + (cat.slug === currentCategorySlug ? " active" : "");
      btn.textContent = cat.name;
      btn.onclick = () => selectCategory(serviceSlug, cat.slug);
      container.appendChild(btn);
    });
  } catch (err) {
    container.innerHTML = `<div class="error-state">Failed to load categories</div>`;
  }
}

async function selectService(slug) {
  currentServiceSlug = slug;
  currentCategorySlug = null;
  showingFavorites = false;
  favoritesToggle.classList.remove("active");
  renderSidebar();
  await loadCommands(slug, null);
}

async function selectCategory(serviceSlug, categorySlug) {
  currentCategorySlug = categorySlug;
  renderSidebar();
  await loadCommands(serviceSlug, categorySlug);
}

async function loadCommands(serviceSlug, categorySlug) {
  content.innerHTML = `<div class="loading">Loading commands...</div>`;
  try {
    const url = categorySlug
      ? `${API_BASE}/services/${serviceSlug}/commands?category=${categorySlug}`
      : `${API_BASE}/services/${serviceSlug}/commands`;
    const res = await fetch(url);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const commands = await res.json();
    renderCommands(commands, { showContext: false });
  } catch (err) {
    content.innerHTML = `<div class="error-state">Failed to load commands: ${err.message}</div>`;
  }
}

// --- Search ---
async function runSearch() {
  const q = searchInput.value.trim();
  if (!q) return;
  showingFavorites = false;
  favoritesToggle.classList.remove("active");
  content.innerHTML = `<div class="loading">Searching...</div>`;
  try {
    const res = await fetch(`${API_BASE}/search?q=${encodeURIComponent(q)}`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const results = await res.json();
    if (results.length === 0) {
      content.innerHTML = `<div class="empty-state">No commands matched "${escapeHtml(q)}".</div>`;
      return;
    }
    renderCommands(results, { showContext: true });
  } catch (err) {
    content.innerHTML = `<div class="error-state">Search failed: ${err.message}</div>`;
  }
}
searchBtn.onclick = runSearch;
searchInput.addEventListener("keydown", (e) => { if (e.key === "Enter") runSearch(); });

// --- Favorites ---
async function toggleFavoritesView() {
  showingFavorites = !showingFavorites;
  favoritesToggle.classList.toggle("active", showingFavorites);
  if (!showingFavorites) {
    content.innerHTML = `<div class="empty-state">Select a service from the sidebar, or search above.</div>`;
    return;
  }
  content.innerHTML = `<div class="loading">Loading favorites...</div>`;
  try {
    const res = await fetch(`${API_BASE}/favorites/${SESSION_ID}`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const favorites = await res.json();
    if (favorites.length === 0) {
      content.innerHTML = `<div class="empty-state">No favorites yet. Click the star on any command to save it.</div>`;
      return;
    }
    renderCommands(favorites.map((f) => f.command), { showContext: false });
  } catch (err) {
    content.innerHTML = `<div class="error-state">Failed to load favorites: ${err.message}</div>`;
  }
}
favoritesToggle.onclick = toggleFavoritesView;

async function addFavorite(commandId, btnEl) {
  try {
    const res = await fetch(`${API_BASE}/favorites`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: SESSION_ID, command_id: commandId }),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    btnEl.classList.add("favorited");
    btnEl.textContent = "★ Saved";
  } catch (err) {
    alert("Failed to save favorite: " + err.message);
  }
}

// --- Rendering ---
function renderCommands(commands, { showContext }) {
  content.innerHTML = "";
  commands.forEach((c) => {
    const card = document.createElement("div");
    card.className = "command-card";

    const contextHtml = showContext && c.service_name
      ? `<div class="context-tag">${escapeHtml(c.service_name)} → ${escapeHtml(c.category_name)}${c.rank ? ` <span class="rank-tag">match ${(c.rank * 100).toFixed(0)}%</span>` : ""}</div>`
      : "";

    card.innerHTML = `
      <div class="command-line">
        <code class="command-code">${escapeHtml(c.command)}</code>
        <div class="command-actions">
          <button class="icon-btn copy-btn">Copy</button>
          <button class="icon-btn fav-btn">☆ Save</button>
        </div>
      </div>
      ${contextHtml}
      <div class="short-desc">${escapeHtml(c.short_description)}</div>
      <div class="explanation">${escapeHtml(c.explanation)}</div>
      <div class="example">Example: <code>${escapeHtml(c.example)}</code></div>
    `;

    card.querySelector(".copy-btn").onclick = () => {
      navigator.clipboard.writeText(c.command);
      const btn = card.querySelector(".copy-btn");
      const original = btn.textContent;
      btn.textContent = "Copied!";
      setTimeout(() => (btn.textContent = original), 1200);
    };

    card.querySelector(".fav-btn").onclick = (e) => addFavorite(c.id, e.target);

    content.appendChild(card);
  });
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str ?? "";
  return div.innerHTML;
}

init();