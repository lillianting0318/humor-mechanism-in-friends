let currentPage = 1;
const PAGE_SIZE = 20;
let lastTotal = 0;
let lastMode = "search";

const API_BASE = "http://127.0.0.1:8000/api";

const charColors = {
  Ross: 'var(--ross)',
  Rachel: 'var(--rachel)',
  Monica: 'var(--monica)',
  Chandler: 'var(--chandler)',
  Joey: 'var(--joey)',
  Phoebe: 'var(--phoebe)'
};

const charFullNames = {
  Ross: 'Ross Geller',
  Rachel: 'Rachel Green',
  Monica: 'Monica Geller',
  Chandler: 'Chandler Bing',
  Joey: 'Joey Tribbiani',
  Phoebe: 'Phoebe Buffay'
};

const charImages = {
  Ross: "img/ross-geller.jpg",
  Rachel: "img/rachel-green.jpg",
  Monica: "img/monica-geller.jpg",
  Chandler: "img/chandler-bing.jpg",
  Joey: "img/joey-tribbiani.jpg",
  Phoebe: "img/phoebe-buffay.jpg"
};

const defaultAvatarImage = "img/all_characters.png";

let currentChar = null;

let debounceTimer;
function filterResults() {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(() => {
    currentPage = 1;
    runSearch();
  }, 300); // Wait 300ms after last keystroke
}

function escapeHTML(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function getTagClass(tag) {
  const map = {
    "sarcasm/irony": "tag-sarcasm",
    "teasing/banter": "tag-irony",
    "self-deprecating": "tag-self-deprecating",
    "pun": "tag-wordplay",
    "other": "tag-absurd",
    "none": "tag-none",
    "sarcasm": "tag-sarcasm", // Backup for backend variations
    "irony": "tag-irony"
  };
  return map[tag] || "tag-none";
}

function highlightText(text, searchTerm) {
  if (!searchTerm) return escapeHTML(text);
  const escaped = searchTerm.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const regex = new RegExp(`(${escaped})`, "gi");
  return escapeHTML(text).replace(regex, '<span class="highlight">$1</span>');
}

function goHome() {
  window.location.href = "homepage.html";
}

function switchChar(name) {
  const params = new URLSearchParams(window.location.search);
  params.set("char", name);

  const q = document.getElementById("searchInput").value.trim();
  const season = document.getElementById("seasonFilter").value;
  const tag = document.getElementById("annotationFilter").value;

  if (q) params.set("q", q);
  else params.delete("q");

  if (season) params.set("season", season);
  else params.delete("season");

  if (tag) params.set("tag", tag);
  else params.delete("tag");

  window.location.href = `search.html?${params.toString()}`;
}

function updateCharacterUI(name) {
  currentChar = name;

  const avatar = document.getElementById("charAvatar");
  const avatarImg = document.getElementById("charAvatarImg");
  const charName = document.getElementById("charName");

  avatar.style.background = charColors[name];
  charName.textContent = charFullNames[name];

  if (avatarImg) {
    avatarImg.src = charImages[name] || defaultAvatarImage;
    avatarImg.alt = `${charFullNames[name]} avatar`;
  }

  document.querySelectorAll(".char-tab").forEach(tab => {
    tab.classList.toggle("active", tab.dataset.char === name);
  });
}

function getSpeakerColor(speaker) {
  return charColors[speaker] || "var(--gold)";
}

function setAllCharactersUI() {
  currentChar = null;

  const avatar = document.getElementById("charAvatar");
  const avatarImg = document.getElementById("charAvatarImg");
  const charName = document.getElementById("charName");

  avatar.style.background = "var(--gold-dim)";
  charName.textContent = "All Characters";

  if (avatarImg) {
    avatarImg.src = defaultAvatarImage;
    avatarImg.alt = "All Characters avatar";
  }

  document.querySelectorAll(".char-tab").forEach(tab => {
    tab.classList.remove("active");
  });
}

function renderCard(item, searchTerm = "") {
  const tag = item.annotation_tag || "none";
  const index = item.index;

  return `
    <div class="utterance-card" 
         onmouseenter="fetchContext(this, ${index})" 
         onmouseleave="cardHoverOut(this)">
      
      <div class="card-context prev-context"></div>

      <div class="card-main-area">
        <div class="card-top">
          <div class="card-dialogue-col">
            <div class="card-dialogue">${highlightText(item.line, searchTerm)}</div>
          </div>
          <div class="card-info-col">
            <div class="card-meta">
              <span class="card-scene">${escapeHTML(item.title)}</span>
              <span class="card-episode">S${String(item.season).padStart(2, "0")}E${String(item.episode).padStart(2, "0")}</span>
            </div>
            <div class="card-tags">
              <span class="tag ${getTagClass(tag)}">${escapeHTML(tag)}</span>
            </div>
          </div>
        </div>
        <div style="
          margin-top:12px;
          font-size:0.85rem;
          color:${getSpeakerColor(item.speaker)};
          font-weight:700;
          text-transform:uppercase;
          letter-spacing:1px;
        ">
          ${escapeHTML(item.speaker)}
        </div>
        ${item.annotation_note ? `<div style="margin-top:8px; font-size:0.82rem; color:var(--cream-dim); font-style:italic; border-top:1px solid var(--border); padding-top:8px;">Note: ${escapeHTML(item.annotation_note)}</div>` : ""}
      </div>

      <div class="card-context next-context"></div>
    </div>
  `;
}

async function fetchContext(cardElement, index) {
  // 1. Trigger the CSS hover states you built
  const container = document.getElementById("resultsContainer");
  if (container) container.classList.add("has-hover");
  cardElement.classList.add("is-hovered");

  const prevEl = cardElement.querySelector(".prev-context");
  const nextEl = cardElement.querySelector(".next-context");

  // 2. Only fetch from API if the containers are empty
  if (prevEl && nextEl && prevEl.innerHTML === "" && nextEl.innerHTML === "") {
    try {
      // Calls your endpoint: @router.get("/context/{index}")
      const response = await fetch(`${API_BASE}/context/${index}?window=1`);
      const data = await response.json();
      
      const context = data.context || [];
      // Use the 'index' from each context line to sort them relative to the target
      const prevLines = context.filter(c => c.index < index);
      const nextLines = context.filter(c => c.index > index);

      prevEl.innerHTML = prevLines.map(c => `
        <div class="context-line">
          <span class="ctx-speaker" style="color: ${getSpeakerColor(c.speaker)};">
            ${escapeHTML(c.speaker)}:
          </span>
          ${escapeHTML(c.line)}
        </div>
      `).join("");

      nextEl.innerHTML = nextLines.map(c => `
        <div class="context-line">
          <span class="ctx-speaker" style="color: ${getSpeakerColor(c.speaker)};">
            ${escapeHTML(c.speaker)}:
          </span>
          ${escapeHTML(c.line)}
        </div>
      `).join("");

    } catch (err) {
      console.error("Context fetch failed:", err);
    }
  }
}

function handleSearch(event) {
  event.preventDefault(); // This stops the browser from reloading the page
  resetAndSearch();
}

// Ensure it is exposed to the HTML
window.handleSearch = handleSearch;

function cardHoverIn(card) {
  const container = document.getElementById("resultsContainer");
  container.classList.add("has-hover");
  card.classList.add("is-hovered");
}

function cardHoverOut(card) {
  const container = document.getElementById("resultsContainer");
  container.classList.remove("has-hover");
  card.classList.remove("is-hovered");
}

function goToPage(page) {
  const totalPages = Math.max(1, Math.ceil(lastTotal / PAGE_SIZE));
  if (page < 1 || page > totalPages) return;

  currentPage = page;
  runSearch();
}

function renderPagination() {
  const pagination = document.getElementById("pagination");
  if (!pagination) return;

  const totalPages = Math.ceil(lastTotal / PAGE_SIZE);

  if (totalPages <= 1) {
    pagination.innerHTML = "";
    return;
  }

  let html = "";

  html += `<button class="page-btn" onclick="goToPage(${currentPage - 1})" ${currentPage === 1 ? "disabled" : ""}>&laquo;</button>`;

  const start = Math.max(1, currentPage - 2);
  const end = Math.min(totalPages, currentPage + 2);

  if (start > 1) {
    html += `<button class="page-btn" onclick="goToPage(1)">1</button>`;
    if (start > 2) {
      html += `<button class="page-btn" disabled>...</button>`;
    }
  }

  for (let i = start; i <= end; i++) {
    html += `<button class="page-btn ${i === currentPage ? "active" : ""}" onclick="goToPage(${i})">${i}</button>`;
  }

  if (end < totalPages) {
    if (end < totalPages - 1) {
      html += `<button class="page-btn" disabled>...</button>`;
    }
    html += `<button class="page-btn" onclick="goToPage(${totalPages})">${totalPages}</button>`;
  }

  html += `<button class="page-btn" onclick="goToPage(${currentPage + 1})" ${currentPage === totalPages ? "disabled" : ""}>&raquo;</button>`;

  pagination.innerHTML = html;
}

function resetAndSearch() {
  currentPage = 1;
  runSearch();
}

async function runSearch() {
  const q = document.getElementById("searchInput").value.trim();
  const season = document.getElementById("seasonFilter").value;
  const tag = document.getElementById("annotationFilter").value;

  const container = document.getElementById("resultsContainer");
  const countEl = document.getElementById("resultCount");

  countEl.textContent = "Loading...";
  container.innerHTML = "<p>Loading...</p>";

  try {
    const params = new URLSearchParams();
    params.set("limit", String(PAGE_SIZE));
    params.set("offset", String((currentPage - 1) * PAGE_SIZE));

    if (currentChar) params.set("speaker", currentChar);
    if (season) params.set("season", season);

    let url;

    if (q) {
      // keyword search uses /api/search
      params.set("q", q);

      if (tag === "unannotated") {
        params.set("annotation_status", "unannotated");
      } else if (tag) {
        // for normal tags, frontend will still filter after fetch if needed
        params.set("annotated_only", "true");
      }

      url = `${API_BASE}/search?${params.toString()}`;
    } else {
      // no keyword search
      // /api/annotations only works on annotated subset, so it cannot return unannotated lines
      if (tag === "unannotated") {
        container.innerHTML = "<p>Please enter a keyword to search unannotated lines.</p>";
        countEl.textContent = "Keyword required";
        lastTotal = 0;
        renderPagination();
        return;
      }

      if (tag) params.set("tag", tag);
      if (tag === "none") params.set("exclude_none", "false");

      url = `${API_BASE}/annotations?${params.toString()}`;
    }

    const response = await fetch(url);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);

    const data = await response.json();
    let results = data.results || [];

    // If keyword search is used with a normal annotation tag,
    // backend returns annotated results, and frontend filters the exact tag here.
    if (q && tag && tag !== "unannotated") {
      results = results.filter(item => (item.annotation_tag || "none") === tag);
    }

    lastTotal = data.total ?? data.total_found ?? results.length;

    if (results.length === 0) {
      container.innerHTML = "<p>No matching lines found.</p>";
      countEl.textContent = "No results";
      renderPagination();
      return;
    }

    // Render cards and update result text
    container.innerHTML = results.map(item => renderCard(item, q)).join("");
    
    const start = (currentPage - 1) * PAGE_SIZE + 1;
    const end = Math.min(currentPage * PAGE_SIZE, lastTotal);
    countEl.textContent = lastTotal > PAGE_SIZE 
      ? `Showing ${start}-${end} of ${lastTotal} result(s)` 
      : `Showing ${results.length} result(s)`;

    renderPagination();
  } catch (error) {
    console.error(error);
    container.innerHTML = "<p>Failed to load results. Check if the backend is running.</p>";
    countEl.textContent = "Error";
  }
}

function handleSearch(event) {
  event.preventDefault(); // Stops the page from reloading
  resetAndSearch();
}

document.addEventListener("DOMContentLoaded", () => {
  const params = new URLSearchParams(window.location.search);
  const char = params.get("char");
  const q = params.get("q") || "";
  const season = params.get("season") || "";
  const tag = params.get("tag") || "";

  // Set the Header and Tabs based on the URL
  if (char) {
    updateCharacterUI(char);
  } else {
    setAllCharactersUI();
  }

  // Fill the inputs so the user sees their active filters
  document.getElementById("searchInput").value = q;
  document.getElementById("seasonFilter").value = season;
  document.getElementById("annotationFilter").value = tag;

  runSearch();
});

// Expose these so the HTML can "see" them
window.goHome = goHome;
window.switchChar = switchChar;
window.filterResults = resetAndSearch;
window.handleSearch = handleSearch; 
window.goToPage = goToPage;
window.cardHoverIn = cardHoverIn;
window.cardHoverOut = cardHoverOut;
window.fetchContext = fetchContext;