const API_BASE = "http://localhost:8000/api";

function escapeHTML(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function selectCharacter(name) {
  window.location.href = `search.html?char=${encodeURIComponent(name)}`;
}

function goToSearchWithResult(speaker, q) {
  const params = new URLSearchParams();
  if (speaker) params.set("char", decodeURIComponent(speaker));
  if (q) params.set("q", decodeURIComponent(q));
  window.location.href = `search.html?${params.toString()}`;
}

function hideGlobalDropdown() {
  setTimeout(() => {
    const dropdown = document.getElementById("globalDropdown");
    if (dropdown) {
      dropdown.classList.remove("visible");
      dropdown.innerHTML = "";
    }
  }, 150);
}

function submitSearch(event) {
  if (event) event.preventDefault();

  const input = document.getElementById("globalSearchInput");
  const q = input ? input.value.trim() : "";
  if (!q) return;

  const params = new URLSearchParams();
  params.set("q", q);
  window.location.href = `search.html?${params.toString()}`;
}
async function globalSearch() {
  const input = document.getElementById("globalSearchInput");
  const dropdown = document.getElementById("globalDropdown");
  if (!input || !dropdown) return;

  const q = input.value.trim();
  if (!q) {
    dropdown.innerHTML = "";
    dropdown.classList.remove("visible");
    return;
  }

  dropdown.innerHTML = `<div class="global-no-results">Loading...</div>`;
  dropdown.classList.add("visible");

  try {
    const url = `${API_BASE}/search?q=${encodeURIComponent(q)}&limit=5`;
    const response = await fetch(url);
    const data = await response.json();
    const results = data.results || [];

    if (!results.length) {
      dropdown.innerHTML = `<div class="global-no-results">No results found.</div>`;
      return;
    }
    dropdown.innerHTML = results.map(item => renderDropdownItem(item, q)).join("");
  } catch (error) {
    dropdown.innerHTML = `<div class="global-no-results">Search failed.</div>`;
  }
}

function renderDropdownItem(item, q) {
  return `
    <div class="global-result-item" 
         onclick="goToSearchWithResult('${encodeURIComponent(item.speaker || "")}', '${encodeURIComponent(q)}')">
      <div class="gr-top">
        <span class="gr-char">${escapeHTML(item.speaker || "")}</span>
        <span class="gr-ep">S${String(item.season).padStart(2, "0")}E${String(item.episode).padStart(2, "0")}</span>
      </div>
      <div class="gr-text">${escapeHTML(item.line || "")}</div>
    </div>
  `;
}

// Attach listeners for robustness
document.addEventListener("DOMContentLoaded", () => {
  const input = document.getElementById("globalSearchInput");
  if (input) {
    input.addEventListener("keydown", (e) => {
      if (e.key === "Enter") submitSearch();
    });
  }
});

// CRITICAL: EXPORT TO WINDOW SO HTML ONCLICK CAN SEE THEM
window.selectCharacter = selectCharacter;
window.goToSearchWithResult = goToSearchWithResult;
window.hideGlobalDropdown = hideGlobalDropdown;
window.globalSearch = globalSearch;
window.submitSearch = submitSearch; // Added this missing line