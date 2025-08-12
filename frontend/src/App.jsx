import React, { useState } from "react";

export default function App() {
  const [url, setUrl] = useState("");
  const [custom, setCustom] = useState("");
  const [res, setRes] = useState(null);
  const [loading, setLoading] = useState(false);
  const API = import.meta.env.VITE_API || "";

  async function submit(e) {
    e.preventDefault();
    setLoading(true);
    const fd = new FormData();
    fd.append("url", url);
    if (custom) fd.append("custom", custom);
    fd.append("source", "anime");
    try {
      const r = await fetch((API ? API : "") + "/api/shorten", {
        method: "POST",
        body: fd,
      });
      const j = await r.json();
      setRes(j);
    } catch (err) {
      alert("Error: " + err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ fontFamily: "Inter, system-ui, Arial", background: "#0b1220", minHeight: "100vh", color: "#e6eef8", padding: 24 }}>
      <div style={{ maxWidth: 880, margin: "40px auto", background: "#071032", padding: 24, borderRadius: 12 }}>
        <h1 style={{ margin: 0 }}>AnimeShort</h1>
        <p style={{ color: "#94a3b8" }}>Shorten anime channel/video links and monetize clicks.</p>

        <form onSubmit={submit} style={{ display: "grid", gap: 10 }}>
          <input value={url} onChange={(e) => setUrl(e.target.value)} placeholder="https://youtube.com/..." style={{ padding: 10, borderRadius: 8, border: "1px solid #123" }} />
          <input value={custom} onChange={(e) => setCustom(e.target.value)} placeholder="custom alias (optional)" style={{ padding: 10, borderRadius: 8, border: "1px solid #123" }} />
          <div style={{ display: "flex", gap: 8 }}>
            <button type="submit" disabled={loading} style={{ padding: "8px 12px", borderRadius: 8, background: "#1f6feb", color: "white", border: "none" }}>
              {loading ? "Working…" : "Shorten"}
            </button>
            <button type="button" onClick={() => setUrl("https://www.youtube.com/channel/YOUR_CHANNEL_ID")} style={{ padding: "8px 12px", borderRadius: 8, border: "1px solid #123", background: "transparent", color: "#e6eef8" }}>
              Example: Your Channel
            </button>
          </div>
        </form>

        {res && (
          <div style={{ marginTop: 14, padding: 12, background: "#081231", borderRadius: 8 }}>
            <div>Short URL: <a href={res.short_url} style={{ color: "#7dd3fc" }} target="_blank" rel="noreferrer">{res.short_url}</a></div>
            <div style={{ color: "#94a3b8", fontSize: 13 }}>Code: {res.code}</div>
          </div>
        )}
      </div>
    </div>
  );
}
