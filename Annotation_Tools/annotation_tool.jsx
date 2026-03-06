import { useState, useEffect, useRef, useCallback } from "react";

const MAIN_CHARACTERS = ["Monica", "Ross", "Rachel", "Chandler", "Joey", "Phoebe"];
const ANNOTATION_TAGS = ["sarcasm/irony", "pun", "teasing/banter", "self-deprecating", "other", "none"];
const TAG_COLORS = {
  "sarcasm/irony": "#e74c3c",
  "pun": "#f39c12",
  "teasing/banter": "#3498db",
  "self-deprecating": "#9b59b6",
  "other": "#1abc9c",
  "none": "#95a5a6",
};

const SPEAKER_COLORS = {
  Monica: "#7c3aed",
  Ross: "#2563eb",
  Rachel: "#db2777",
  Chandler: "#ea580c",
  Joey: "#16a34a",
  Phoebe: "#eab308",
};

export default function FriendsAnnotator() {
  const [data, setData] = useState([]);
  const [filteredData, setFilteredData] = useState([]);
  const [seasonFilter, setSeasonFilter] = useState("all");
  const [episodeFilter, setEpisodeFilter] = useState("all");
  const [speakerFilter, setSpeakerFilter] = useState("all");
  const [tagFilter, setTagFilter] = useState("all");
  const [searchQuery, setSearchQuery] = useState("");
  const [editingCell, setEditingCell] = useState(null);
  const [editValue, setEditValue] = useState("");
  const [noteEditing, setNoteEditing] = useState(null);
  const [noteValue, setNoteValue] = useState("");
  const [stats, setStats] = useState({});
  const [showImport, setShowImport] = useState(true);
  const [sortCol, setSortCol] = useState(null);
  const [sortDir, setSortDir] = useState("asc");
  const [page, setPage] = useState(0);
  const PAGE_SIZE = 100;
  const fileInputRef = useRef(null);
  const tableRef = useRef(null);

  // Load from localStorage on mount
  useEffect(() => {
    try {
      const saved = localStorage.getItem("friends-corpus");
      if (saved) {
        const parsed = JSON.parse(saved);
        setData(parsed);
        setShowImport(false);
      }
    } catch (e) {
      // No saved data
    }
  }, []);

  // Filter + sort
  useEffect(() => {
    let result = [...data];
    if (seasonFilter !== "all") result = result.filter((d) => d.season === parseInt(seasonFilter));
    if (episodeFilter !== "all") result = result.filter((d) => d.episode === parseInt(episodeFilter));
    if (speakerFilter !== "all") result = result.filter((d) => d.speaker === speakerFilter);
    if (tagFilter === "untagged") result = result.filter((d) => !d.annotation_tag);
    else if (tagFilter === "humor") result = result.filter((d) => d.annotation_tag && d.annotation_tag !== "none");
    else if (tagFilter !== "all") result = result.filter((d) => d.annotation_tag === tagFilter);
    if (searchQuery) {
      const q = searchQuery.toLowerCase();
      result = result.filter((d) => d.line.toLowerCase().includes(q) || d.speaker.toLowerCase().includes(q) || (d.annotation_note || "").toLowerCase().includes(q));
    }
    if (sortCol) {
      result.sort((a, b) => {
        const va = a[sortCol] ?? "";
        const vb = b[sortCol] ?? "";
        if (typeof va === "number") return sortDir === "asc" ? va - vb : vb - va;
        return sortDir === "asc" ? String(va).localeCompare(String(vb)) : String(vb).localeCompare(String(va));
      });
    }
    setFilteredData(result);
  }, [data, seasonFilter, episodeFilter, speakerFilter, tagFilter, searchQuery, sortCol, sortDir]);

  // Only reset page when filters change, not when data changes
  useEffect(() => {
    setPage(0);
  }, [seasonFilter, episodeFilter, speakerFilter, tagFilter, searchQuery, sortCol, sortDir]);

  // Stats
  useEffect(() => {
    const annotated = data.filter((d) => d.annotation_tag || d.annotation_note);
    const tagCounts = {};
    data.forEach((d) => {
      if (d.annotation_tag) tagCounts[d.annotation_tag] = (tagCounts[d.annotation_tag] || 0) + 1;
    });
    const humorCount = data.filter((d) => d.annotation_tag && d.annotation_tag !== "none").length;
    setStats({ total: data.length, annotated: annotated.length, tagCounts: { ...tagCounts }, humorCount });
  }, [data]);

  const handleImport = (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (ev) => {
      try {
        const json = JSON.parse(ev.target.result);
        const s3 = json.map((d, i) => ({
          ...d,
          _id: i,
          line: d.line.replace(/\n/g, " "),
          annotation_tag: d.annotation_tag || null,
          annotation_note: d.annotation_note || null,
        }));
        setData(s3);
        setShowImport(false);
        saveToStorage(s3);
      } catch {
        alert("Invalid JSON file");
      }
    };
    reader.readAsText(file);
  };

  const saveToStorage = (d) => {
    try {
      localStorage.setItem("friends-corpus", JSON.stringify(d));
    } catch (e) { /* silent */ }
  };

  const updateRow = useCallback((id, field, value) => {
    setData((prev) => {
      const next = prev.map((r) => (r._id === id ? { ...r, [field]: value } : r));
      saveToStorage(next);
      return next;
    });
  }, []);

  const handleTagToggle = (id, tag) => {
    const row = data.find((r) => r._id === id);
    updateRow(id, "annotation_tag", row.annotation_tag === tag ? null : tag);
  };

  const handleSort = (col) => {
    if (sortCol === col) setSortDir((d) => (d === "asc" ? "desc" : "asc"));
    else { setSortCol(col); setSortDir("asc"); }
  };

  const exportJSON = () => {
    const exportData = data.map(({ _id, ...rest }) => rest);
    const blob = new Blob([JSON.stringify(exportData, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "friends_annotated.json";
    a.click();
    URL.revokeObjectURL(url);
  };

  const exportAnnotatedOnly = () => {
    const exportData = data.filter((d) => d.annotation_tag || d.annotation_note).map(({ _id, ...rest }) => rest);
    const blob = new Blob([JSON.stringify(exportData, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "friends_annotated_only.json";
    a.click();
    URL.revokeObjectURL(url);
  };

  const clearAll = () => {
    if (window.confirm("Clear all annotations? This cannot be undone.")) {
      const cleared = data.map((r) => ({ ...r, annotation_tag: null, annotation_note: null }));
      setData(cleared);
      saveToStorage(cleared);
    }
  };

  const resetData = () => {
    if (window.confirm("Remove all data and start fresh?")) {
      setData([]);
      setShowImport(true);
      try { localStorage.removeItem("friends-corpus"); } catch (e) {}
    }
  };

  const seasons = [...new Set(data.map((d) => d.season))].sort((a, b) => a - b);
  const episodes = [...new Set(
    (seasonFilter !== "all" ? data.filter((d) => d.season === parseInt(seasonFilter)) : data).map((d) => d.episode)
  )].sort((a, b) => a - b);
  const speakers = [...new Set(data.map((d) => d.speaker))].sort();
  const pagedData = filteredData.slice(page * PAGE_SIZE, (page + 1) * PAGE_SIZE);
  const totalPages = Math.ceil(filteredData.length / PAGE_SIZE);

  if (showImport) {
    return (
      <div style={{ minHeight: "100vh", background: "#0f0f13", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "'JetBrains Mono', 'SF Mono', 'Fira Code', monospace" }}>
        <div style={{ textAlign: "center", padding: 48 }}>
          <div style={{ fontSize: 48, marginBottom: 8 }}>📺</div>
          <h1 style={{ color: "#e2e8f0", fontSize: 28, fontWeight: 700, margin: "0 0 8px", letterSpacing: "-0.5px" }}>Friends Annotator</h1>
          <p style={{ color: "#64748b", fontSize: 14, marginBottom: 32 }}>Import your <code style={{ background: "#1e1e2e", padding: "2px 8px", borderRadius: 4, color: "#a78bfa" }}>friends_corpus.json</code> to begin</p>
          <label style={{ display: "inline-flex", alignItems: "center", gap: 8, padding: "12px 28px", background: "#7c3aed", color: "#fff", borderRadius: 8, cursor: "pointer", fontSize: 14, fontWeight: 600, transition: "all 0.2s" }}
            onMouseEnter={(e) => (e.target.style.background = "#6d28d9")}
            onMouseLeave={(e) => (e.target.style.background = "#7c3aed")}>
            ↑ Upload JSON
            <input ref={fileInputRef} type="file" accept=".json" onChange={handleImport} style={{ display: "none" }} />
          </label>
        </div>
      </div>
    );
  }

  return (
    <div style={{ minHeight: "100vh", background: "#0f0f13", color: "#e2e8f0", fontFamily: "'JetBrains Mono', 'SF Mono', 'Fira Code', monospace", fontSize: 12 }}>
      {/* Top bar */}
      <div style={{ position: "sticky", top: 0, zIndex: 50, background: "#0f0f13", borderBottom: "1px solid #1e1e2e", padding: "12px 20px" }}>
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 12 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <span style={{ fontSize: 20 }}>📺</span>
            <h1 style={{ fontSize: 16, fontWeight: 700, margin: 0, letterSpacing: "-0.5px" }}>Friends Annotator</h1>
            <span style={{ background: "#1e1e2e", padding: "2px 10px", borderRadius: 99, fontSize: 11, color: "#a78bfa" }}>
              {stats.annotated || 0}/{stats.total || 0} annotated
            </span>
          </div>
          <div style={{ display: "flex", gap: 8 }}>
            <button onClick={exportJSON} style={btnStyle("#7c3aed")}>↓ Export All JSON</button>
            <button onClick={exportAnnotatedOnly} style={btnStyle("#6d28d9")}>↓ Annotated Only</button>
            <button onClick={clearAll} style={btnStyle("#374151")}>Clear Tags</button>
            <button onClick={resetData} style={btnStyle("#991b1b")}>Reset</button>
          </div>
        </div>

        {/* Filters */}
        <div style={{ display: "flex", gap: 12, alignItems: "center", flexWrap: "wrap" }}>
          <FilterDropdown
            value={seasonFilter}
            onChange={(v) => { setSeasonFilter(v); setEpisodeFilter("all"); }}
            options={[{ value: "all", label: "All Seasons" }, ...seasons.map((s) => ({ value: String(s), label: `Season ${s}` }))]}
          />
          <FilterDropdown
            value={episodeFilter}
            onChange={setEpisodeFilter}
            options={[{ value: "all", label: "All Episodes" }, ...episodes.map((ep) => ({ value: String(ep), label: `Ep ${ep}` }))]}
          />
          <FilterDropdown
            value={speakerFilter}
            onChange={setSpeakerFilter}
            options={[{ value: "all", label: "All Speakers" }, ...speakers.map((s) => ({ value: s, label: s }))]}
          />
          <FilterDropdown
            value={tagFilter}
            onChange={setTagFilter}
            options={[
              { value: "all", label: "All Tags" },
              { value: "untagged", label: "Untagged" },
              { value: "humor", label: "Humor (excl. none)" },
              ...ANNOTATION_TAGS.map((t) => ({ value: t, label: t })),
            ]}
          />
          <input placeholder="Search lines, speakers, notes..." value={searchQuery} onChange={(e) => setSearchQuery(e.target.value)}
            style={{ ...selectStyle, borderRadius: 0, width: 280, flex: "none" }} />
          <span style={{ color: "#64748b", fontSize: 11 }}>{filteredData.length} rows</span>

          {/* Tag stats */}
          <div style={{ display: "flex", gap: 6, marginLeft: "auto", flexWrap: "wrap", alignItems: "center" }}>
            <span style={{ background: "#1a2a1a", color: "#4ade80", padding: "2px 10px", borderRadius: 0, fontSize: 10, border: "1px solid #166534", fontWeight: 700, letterSpacing: "0.5px" }}>
              humor total: {stats.humorCount || 0}
            </span>
            <span style={{ color: "#2a2a3e", fontSize: 10 }}>|</span>
            {Object.entries(stats.tagCounts || {}).map(([tag, count]) => (
              <span key={tag + count} style={{ background: "#2a2a3e", color: "#ffffff", padding: "2px 8px", borderRadius: 4, fontSize: 10, border: "1px solid #3a3a4e" }}>
                {tag}: {count}
              </span>
            ))}
          </div>
        </div>
      </div>

      {/* Table */}
      <div ref={tableRef} style={{ overflow: "auto", padding: "0 20px 20px" }}>
        <table style={{ width: "100%", borderCollapse: "collapse", marginTop: 4 }}>
          <thead>
            <tr>
              {[
                { key: "season", label: "S", w: 36 },
                { key: "episode", label: "Ep", w: 44 },
                { key: "title", label: "Title", w: 180 },
                { key: "speaker", label: "Speaker", w: 100 },
                { key: "line", label: "Line", w: undefined },
                { key: "prev_speaker", label: "Prev", w: 80 },
                { key: "next_speaker", label: "Next", w: 80 },
                { key: "annotation_tag", label: "Tag", w: 140 },
                { key: "annotation_note", label: "Note", w: 200 },
              ].map((col) => (
                <th key={col.key} onClick={() => handleSort(col.key)}
                  style={{ ...thStyle, width: col.w, cursor: "pointer", userSelect: "none" }}>
                  {col.label} {sortCol === col.key ? (sortDir === "asc" ? "↑" : "↓") : ""}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {pagedData.map((row) => {
              const isMain = MAIN_CHARACTERS.includes(row.speaker);
              const speakerColor = SPEAKER_COLORS[row.speaker] || "#64748b";
              return (
                <tr key={row._id} style={{ borderBottom: "1px solid #1a1a2e", transition: "background 0.1s" }}
                  onMouseEnter={(e) => (e.currentTarget.style.background = "#1a1a2e")}
                  onMouseLeave={(e) => (e.currentTarget.style.background = "transparent")}>
                  <td style={{ ...tdStyle, color: "#64748b" }}>{row.season}</td>
                  <td style={tdStyle}>{row.episode}</td>
                  <td style={{ ...tdStyle, color: "#94a3b8", fontSize: 11 }}>{row.title}</td>
                  <td style={tdStyle}>
                    <span style={{
                      color: speakerColor,
                      fontWeight: isMain ? 700 : 400,
                      background: isMain ? speakerColor + "15" : "none",
                      padding: isMain ? "1px 6px" : 0,
                      borderRadius: 3,
                    }}>
                      {row.speaker}
                    </span>
                  </td>
                  <td style={{ ...tdStyle, maxWidth: 500 }}>
                    {editingCell === row._id + "-line" ? (
                      <input autoFocus value={editValue}
                        onChange={(e) => setEditValue(e.target.value)}
                        onBlur={() => { updateRow(row._id, "line", editValue); setEditingCell(null); }}
                        onKeyDown={(e) => { if (e.key === "Enter") { updateRow(row._id, "line", editValue); setEditingCell(null); } if (e.key === "Escape") setEditingCell(null); }}
                        style={inputEditStyle} />
                    ) : (
                      <span onDoubleClick={() => { setEditingCell(row._id + "-line"); setEditValue(row.line); }}
                        style={{ cursor: "text" }} title="Double-click to edit">
                        {row.line}
                      </span>
                    )}
                  </td>
                  <td style={{ ...tdStyle, color: "#64748b", fontSize: 11 }}>{row.prev_speaker}</td>
                  <td style={{ ...tdStyle, color: "#64748b", fontSize: 11 }}>{row.next_speaker}</td>
                  <td style={tdStyle}>
                    <div style={{ position: "relative" }}>
                      <TagDropdown current={row.annotation_tag} onSelect={(tag) => handleTagToggle(row._id, tag)} />
                    </div>
                  </td>
                  <td style={tdStyle}>
                    {noteEditing === row._id ? (
                      <input autoFocus value={noteValue}
                        onChange={(e) => setNoteValue(e.target.value)}
                        onBlur={() => { updateRow(row._id, "annotation_note", noteValue || null); setNoteEditing(null); }}
                        onKeyDown={(e) => { if (e.key === "Enter") { updateRow(row._id, "annotation_note", noteValue || null); setNoteEditing(null); } if (e.key === "Escape") setNoteEditing(null); }}
                        style={inputEditStyle} />
                    ) : (
                      <span onDoubleClick={() => { setNoteEditing(row._id); setNoteValue(row.annotation_note || ""); }}
                        style={{ cursor: "text", color: row.annotation_note ? "#e2e8f0" : "#4a5568", fontStyle: row.annotation_note ? "normal" : "italic" }}
                        title="Double-click to add note">
                        {row.annotation_note || "add note..."}
                      </span>
                    )}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      {/* Pagination */}
      {totalPages > 1 && (
        <div style={{ position: "sticky", bottom: 0, background: "#0f0f13", borderTop: "1px solid #1e1e2e", padding: "10px 20px", display: "flex", justifyContent: "center", gap: 8, alignItems: "center" }}>
          <button onClick={() => setPage(0)} disabled={page === 0} style={pageBtnStyle}>«</button>
          <button onClick={() => setPage((p) => Math.max(0, p - 1))} disabled={page === 0} style={pageBtnStyle}>‹</button>
          <span style={{ color: "#94a3b8", fontSize: 12, padding: "0 12px" }}>
            Page {page + 1} of {totalPages}
          </span>
          <button onClick={() => setPage((p) => Math.min(totalPages - 1, p + 1))} disabled={page >= totalPages - 1} style={pageBtnStyle}>›</button>
          <button onClick={() => setPage(totalPages - 1)} disabled={page >= totalPages - 1} style={pageBtnStyle}>»</button>
        </div>
      )}
    </div>
  );
}

function FilterDropdown({ value, onChange, options }) {
  const [open, setOpen] = useState(false);
  const ref = useRef(null);
  const selected = options.find((o) => o.value === value) || options[0];

  useEffect(() => {
    const handler = (e) => { if (ref.current && !ref.current.contains(e.target)) setOpen(false); };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  return (
    <div ref={ref} style={{ position: "relative" }}>
      <button
        onClick={() => setOpen(!open)}
        style={{
          background: "#1e1e2e",
          border: "1px solid #2a2a3e",
          borderBottom: open ? "1px solid #7c3aed" : "1px solid #2a2a3e",
          color: value !== "all" ? "#a78bfa" : "#94a3b8",
          padding: "6px 28px 6px 12px",
          borderRadius: 0,
          cursor: "pointer",
          fontSize: 11,
          fontFamily: "inherit",
          outline: "none",
          position: "relative",
          letterSpacing: "0.3px",
          minWidth: 110,
          textAlign: "left",
          appearance: "none",
        }}
      >
        {selected.label}
        <span style={{
          position: "absolute", right: 10, top: "50%", transform: "translateY(-50%)",
          color: "#64748b", fontSize: 9, pointerEvents: "none",
        }}>
          {open ? "▲" : "▼"}
        </span>
      </button>
      {open && (
        <div style={{
          position: "absolute", top: "100%", left: 0, zIndex: 100,
          background: "#1a1a2e",
          border: "1px solid #2a2a3e",
          borderTop: "1px solid #7c3aed",
          borderRadius: 0,
          padding: "2px 0",
          marginTop: 0,
          boxShadow: "4px 4px 0px #000",
          minWidth: "100%",
          maxHeight: 240,
          overflowY: "auto",
        }}>
          {options.map((opt) => (
            <div
              key={opt.value}
              onClick={() => { onChange(opt.value); setOpen(false); }}
              style={{
                padding: "5px 12px",
                cursor: "pointer",
                fontSize: 11,
                fontFamily: "inherit",
                color: opt.value === value ? "#a78bfa" : "#94a3b8",
                background: opt.value === value ? "#2a2a3e" : "transparent",
                letterSpacing: "0.3px",
                borderLeft: opt.value === value ? "2px solid #7c3aed" : "2px solid transparent",
              }}
              onMouseEnter={(e) => { if (opt.value !== value) e.currentTarget.style.background = "#16162a"; e.currentTarget.style.color = "#e2e8f0"; }}
              onMouseLeave={(e) => { e.currentTarget.style.background = opt.value === value ? "#2a2a3e" : "transparent"; e.currentTarget.style.color = opt.value === value ? "#a78bfa" : "#94a3b8"; }}
            >
              {opt.label}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function TagDropdown({ current, onSelect }) {
  const [open, setOpen] = useState(false);
  const ref = useRef(null);

  useEffect(() => {
    const handler = (e) => { if (ref.current && !ref.current.contains(e.target)) setOpen(false); };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  return (
    <div ref={ref} style={{ position: "relative" }}>
      <button onClick={() => setOpen(!open)}
        style={{
          background: current ? TAG_COLORS[current] + "22" : "#1e1e2e",
          border: `1px solid ${current ? TAG_COLORS[current] + "66" : "#2a2a3e"}`,
          color: current ? "#ffffff" : "#64748b",
          padding: "3px 10px",
          borderRadius: 4,
          cursor: "pointer",
          fontSize: 11,
          fontFamily: "inherit",
          width: "100%",
          textAlign: "left",
        }}>
        {current || "—"}
      </button>
      {open && (
        <div style={{
          position: "absolute", top: "100%", left: 0, zIndex: 100,
          background: "#1a1a2e", border: "1px solid #2a2a3e",
          borderRadius: 6, padding: 4, marginTop: 2,
          boxShadow: "0 8px 24px rgba(0,0,0,0.5)",
          minWidth: 130,
        }}>
          {ANNOTATION_TAGS.map((tag) => (
            <div key={tag}
              onClick={() => { onSelect(tag); setOpen(false); }}
              style={{
                padding: "5px 10px", cursor: "pointer", borderRadius: 3, fontSize: 11,
                color: TAG_COLORS[tag], background: current === tag ? TAG_COLORS[tag] + "22" : "transparent",
                transition: "background 0.1s",
              }}
              onMouseEnter={(e) => (e.target.style.background = TAG_COLORS[tag] + "15")}
              onMouseLeave={(e) => (e.target.style.background = current === tag ? TAG_COLORS[tag] + "22" : "transparent")}>
              {tag} {current === tag ? "✓" : ""}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

const btnStyle = (bg) => ({
  background: bg,
  color: "#fff",
  border: "none",
  padding: "6px 14px",
  borderRadius: 6,
  cursor: "pointer",
  fontSize: 11,
  fontWeight: 600,
  fontFamily: "inherit",
});

const selectStyle = {
  background: "#1e1e2e",
  color: "#e2e8f0",
  border: "1px solid #2a2a3e",
  padding: "6px 12px",
  borderRadius: 6,
  fontSize: 11,
  fontFamily: "inherit",
  outline: "none",
};

const thStyle = {
  textAlign: "left",
  padding: "8px 10px",
  background: "#14141e",
  color: "#94a3b8",
  fontSize: 10,
  fontWeight: 600,
  textTransform: "uppercase",
  letterSpacing: "0.5px",
  position: "sticky",
  top: 0,
  borderBottom: "2px solid #7c3aed",
};

const tdStyle = {
  padding: "6px 10px",
  fontSize: 12,
  lineHeight: 1.5,
  verticalAlign: "top",
};

const inputEditStyle = {
  background: "#1e1e2e",
  color: "#e2e8f0",
  border: "1px solid #7c3aed",
  padding: "4px 8px",
  borderRadius: 4,
  fontSize: 12,
  fontFamily: "inherit",
  width: "100%",
  outline: "none",
};

const pageBtnStyle = {
  background: "#1e1e2e",
  color: "#e2e8f0",
  border: "1px solid #2a2a3e",
  padding: "4px 10px",
  borderRadius: 4,
  cursor: "pointer",
  fontSize: 12,
  fontFamily: "inherit",
};
