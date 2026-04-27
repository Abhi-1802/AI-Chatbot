import { useState, useRef, useEffect } from "react";

const API_BASE = "http://localhost:8000"; // Change to your backend URL

// ─── ICONS ────────────────────────────────────────────────────────────────────
const Icon = ({ d, size = 20, ...props }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.8} strokeLinecap="round" strokeLinejoin="round" {...props}>
    <path d={d} />
  </svg>
);

const icons = {
  send: "M22 2L11 13M22 2L15 22l-4-9-9-4 20-7z",
  home: "M3 9l9-7 9 7v11a2 2 0 01-2 2H5a2 2 0 01-2-2zM9 22V12h6v10",
  bot: "M12 2a2 2 0 012 2v1h4a1 1 0 011 1v3a1 1 0 01-1 1h-1v8a2 2 0 01-2 2H9a2 2 0 01-2-2V10H6a1 1 0 01-1-1V6a1 1 0 011-1h4V4a2 2 0 012-2zM9 10v8h6v-8H9z",
  user: "M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2M12 11a4 4 0 100-8 4 4 0 000 8z",
  logout: "M9 21H5a2 2 0 01-2-2V5a2 2 0 012-2h4M16 17l5-5-5-5M21 12H9",
  location: "M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0zM12 13a3 3 0 100-6 3 3 0 000 6z",
  area: "M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z",
  rupee: "M6 3h12M6 8h12M6 13l8.5 8.5M6 13h3a4.5 4.5 0 000-9H6",
  bed: "M2 4v16M2 8h20M22 4v16M2 12h5a2 2 0 012 2v4H5a2 2 0 01-2-2v-4M17 12h5v6a2 2 0 01-2 2h-3v-8z",
  sparkle: "M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z",
  filter: "M22 3H2l8 9.46V19l4 2v-8.54L22 3z",
  check: "M20 6L9 17l-5-5",
  building: "M6 22V4a2 2 0 012-2h8a2 2 0 012 2v18M2 22h20M10 6h4M10 10h4M10 14h4",
};

// ─── FORMAT HELPERS ───────────────────────────────────────────────────────────
const formatPrice = (p) => {
  if (p >= 10000000) return `₹${(p / 10000000).toFixed(1)} Cr`;
  if (p >= 100000) return `₹${(p / 100000).toFixed(0)} L`;
  return `₹${p.toLocaleString("en-IN")}`;
};

const amenityEmoji = { gym: "🏋️", pool: "🏊", parking: "🚗", garden: "🌿", terrace: "🌇" };

// ─── COMPONENTS ──────────────────────────────────────────────────────────────
function PropertyCard({ listing }) {
  const [flipped, setFlipped] = useState(false);
  return (
    <div
      style={{
        background: "rgba(255,255,255,0.04)",
        border: "1px solid rgba(212,175,55,0.2)",
        borderRadius: 16,
        padding: "18px",
        cursor: "pointer",
        transition: "all 0.25s ease",
        position: "relative",
        overflow: "hidden",
      }}
      onMouseEnter={e => { e.currentTarget.style.transform = "translateY(-3px)"; e.currentTarget.style.borderColor = "rgba(212,175,55,0.6)"; e.currentTarget.style.boxShadow = "0 8px 32px rgba(212,175,55,0.15)"; }}
      onMouseLeave={e => { e.currentTarget.style.transform = "translateY(0)"; e.currentTarget.style.borderColor = "rgba(212,175,55,0.2)"; e.currentTarget.style.boxShadow = "none"; }}
    >
      {/* Type badge */}
      <div style={{ position: "absolute", top: 14, right: 14, background: listing.for_sale ? "rgba(212,175,55,0.15)" : "rgba(74,222,128,0.15)", color: listing.for_sale ? "#d4af37" : "#4ade80", fontSize: 11, fontWeight: 700, padding: "3px 10px", borderRadius: 20, border: `1px solid ${listing.for_sale ? "rgba(212,175,55,0.4)" : "rgba(74,222,128,0.4)"}`, letterSpacing: 1 }}>
        {listing.for_sale ? "FOR SALE" : "FOR RENT"}
      </div>

      {/* Price */}
      <div style={{ fontSize: 22, fontWeight: 800, color: "#d4af37", fontFamily: "'Cormorant Garamond', serif", marginBottom: 4 }}>
        {formatPrice(listing.price)}
      </div>

      {/* Title */}
      <div style={{ fontSize: 15, fontWeight: 600, color: "#f0ede8", marginBottom: 8 }}>{listing.title}</div>

      {/* Location */}
      <div style={{ display: "flex", alignItems: "center", gap: 5, color: "#9ca3af", fontSize: 13, marginBottom: 12 }}>
        <Icon d={icons.location} size={14} />
        {listing.location}
      </div>

      {/* Stats */}
      <div style={{ display: "flex", gap: 16, marginBottom: 12 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 5, color: "#d1d5db", fontSize: 13 }}>
          <Icon d={icons.bed} size={14} /> {listing.bhk} BHK
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 5, color: "#d1d5db", fontSize: 13 }}>
          <Icon d={icons.area} size={14} /> {listing.area} sq.ft
        </div>
        {listing.furnished && (
          <div style={{ color: "#4ade80", fontSize: 13, display: "flex", alignItems: "center", gap: 4 }}>
            <Icon d={icons.check} size={13} /> Furnished
          </div>
        )}
      </div>

      {/* Amenities */}
      {listing.amenities.length > 0 && (
        <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
          {listing.amenities.map(a => (
            <span key={a} style={{ fontSize: 11, background: "rgba(255,255,255,0.06)", border: "1px solid rgba(255,255,255,0.1)", borderRadius: 6, padding: "2px 8px", color: "#9ca3af" }}>
              {amenityEmoji[a] || "✦"} {a}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}

function ChatMessage({ msg }) {
  const isBot = msg.role === "assistant";
  return (
    <div style={{ display: "flex", gap: 12, alignItems: "flex-start", marginBottom: 20, flexDirection: isBot ? "row" : "row-reverse" }}>
      {/* Avatar */}
      <div style={{ width: 36, height: 36, borderRadius: "50%", background: isBot ? "linear-gradient(135deg, #d4af37, #f0c040)" : "linear-gradient(135deg, #6366f1, #8b5cf6)", display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0, boxShadow: isBot ? "0 2px 12px rgba(212,175,55,0.4)" : "0 2px 12px rgba(99,102,241,0.4)" }}>
        <Icon d={isBot ? icons.sparkle : icons.user} size={16} color={isBot ? "#1a1200" : "#fff"} />
      </div>

      <div style={{ maxWidth: "75%", flex: 1 }}>
        {/* Bubble */}
        <div style={{ background: isBot ? "rgba(212,175,55,0.08)" : "rgba(99,102,241,0.15)", border: `1px solid ${isBot ? "rgba(212,175,55,0.2)" : "rgba(99,102,241,0.3)"}`, borderRadius: isBot ? "4px 18px 18px 18px" : "18px 4px 18px 18px", padding: "12px 16px", color: "#f0ede8", fontSize: 14, lineHeight: 1.6 }}>
          {msg.text}
        </div>

        {/* Listings grid */}
        {msg.listings && msg.listings.length > 0 && (
          <div style={{ marginTop: 14 }}>
            <div style={{ color: "#d4af37", fontSize: 12, fontWeight: 700, letterSpacing: 1, marginBottom: 10, display: "flex", alignItems: "center", gap: 6 }}>
              <Icon d={icons.building} size={13} /> {msg.listings.length} PROPERTIES FOUND
            </div>
            <div style={{ display: "grid", gap: 10 }}>
              {msg.listings.map(l => <PropertyCard key={l.id} listing={l} />)}
            </div>
          </div>
        )}

        {msg.no_results && (
          <div style={{ marginTop: 12, padding: "14px 16px", background: "rgba(239,68,68,0.07)", border: "1px solid rgba(239,68,68,0.25)", borderRadius: 12 }}>
            <div style={{ color: "#f87171", fontWeight: 700, fontSize: 13, marginBottom: 6 }}>No Properties Available</div>
            <div style={{ color: "#fca5a5", fontSize: 13, lineHeight: 1.6 }}>
              No listings match your budget or filters. Try increasing your budget or changing the location / BHK.
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

function AuthForm({ onLogin }) {
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ email: "demo@estate.com", password: "demo123", name: "" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const submit = async () => {
    setLoading(true); setError("");
    try {
      const endpoint = mode === "login" ? "/auth/login" : "/auth/register";
      const body = mode === "login" ? { email: form.email, password: form.password } : form;
      const res = await fetch(API_BASE + endpoint, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Auth failed");
      onLogin(data.access_token, data.user_name);
    } catch (e) { setError(e.message); }
    setLoading(false);
  };

  const inputStyle = { width: "100%", background: "rgba(255,255,255,0.05)", border: "1px solid rgba(212,175,55,0.25)", borderRadius: 10, padding: "12px 16px", color: "#f0ede8", fontSize: 14, outline: "none", boxSizing: "border-box" };

  return (
    <div style={{ minHeight: "100vh", background: "#0d0d0d", backgroundImage: "radial-gradient(ellipse at 20% 50%, rgba(212,175,55,0.08) 0%, transparent 60%), radial-gradient(ellipse at 80% 20%, rgba(99,102,241,0.06) 0%, transparent 50%)", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "'DM Sans', sans-serif" }}>
      <div style={{ width: 420, padding: "48px 40px", background: "rgba(255,255,255,0.03)", border: "1px solid rgba(212,175,55,0.15)", borderRadius: 24, backdropFilter: "blur(20px)" }}>
        {/* Logo */}
        <div style={{ textAlign: "center", marginBottom: 36 }}>
          <div style={{ width: 60, height: 60, background: "linear-gradient(135deg, #d4af37, #f0c040)", borderRadius: 16, display: "flex", alignItems: "center", justifyContent: "center", margin: "0 auto 16px", boxShadow: "0 8px 32px rgba(212,175,55,0.3)" }}>
            <Icon d={icons.home} size={28} color="#1a1200" />
          </div>
          <h1 style={{ margin: 0, fontSize: 26, fontWeight: 800, fontFamily: "'Cormorant Garamond', serif", color: "#f0ede8", letterSpacing: -0.5 }}>EstateAI</h1>
          <p style={{ margin: "6px 0 0", color: "#6b7280", fontSize: 13 }}>Your intelligent property assistant</p>
        </div>

        {/* Tabs */}
        <div style={{ display: "flex", background: "rgba(255,255,255,0.04)", borderRadius: 10, padding: 4, marginBottom: 24, gap: 4 }}>
          {["login", "register"].map(m => (
            <button key={m} onClick={() => setMode(m)} style={{ flex: 1, padding: "9px", borderRadius: 8, border: "none", cursor: "pointer", fontWeight: 600, fontSize: 14, background: mode === m ? "rgba(212,175,55,0.15)" : "transparent", color: mode === m ? "#d4af37" : "#6b7280", transition: "all 0.2s" }}>
              {m === "login" ? "Sign In" : "Register"}
            </button>
          ))}
        </div>

        {/* Fields */}
        <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
          {mode === "register" && (
            <input style={inputStyle} placeholder="Full Name" value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} />
          )}
          <input style={inputStyle} placeholder="Email" type="email" value={form.email} onChange={e => setForm({ ...form, email: e.target.value })} />
          <input style={inputStyle} placeholder="Password" type="password" value={form.password} onChange={e => setForm({ ...form, password: e.target.value })} />
        </div>

        {error && <div style={{ marginTop: 12, color: "#f87171", fontSize: 13, textAlign: "center" }}>{error}</div>}

        <button onClick={submit} disabled={loading} style={{ width: "100%", marginTop: 20, padding: "13px", background: "linear-gradient(135deg, #d4af37, #f0c040)", border: "none", borderRadius: 12, color: "#1a1200", fontWeight: 800, fontSize: 15, cursor: "pointer", letterSpacing: 0.5, boxShadow: "0 4px 20px rgba(212,175,55,0.35)", opacity: loading ? 0.7 : 1 }}>
          {loading ? "Please wait..." : mode === "login" ? "Sign In →" : "Create Account →"}
        </button>

        <p style={{ textAlign: "center", color: "#6b7280", fontSize: 12, marginTop: 16 }}>
          Demo: demo@estate.com / demo123
        </p>
      </div>
    </div>
  );
}

// ─── MAIN APP ─────────────────────────────────────────────────────────────────
export default function App() {
  const [token, setToken] = useState(localStorage.getItem("estate_token") || "");
  const [userName, setUserName] = useState(localStorage.getItem("estate_user") || "");
  const [messages, setMessages] = useState([
    { role: "assistant", text: "👋 Welcome to EstateAI! I'm your intelligent property assistant. Tell me what you're looking for — budget, location, BHK, amenities — and I'll find the perfect property for you!\n\nTry: \"Show me 3BHK apartments under 1 crore in Bandra\"", listings: null }
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef(null);
  const inputRef = useRef(null);

  const suggestions = [
    "3BHK under ₹1 Cr",
    "Furnished apartments with pool",
    "Villas in Juhu",
    "Budget flats under ₹30L",
    "Show all properties",
  ];

  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: "smooth" }); }, [messages]);

  const handleLogin = (tok, name) => {
    setToken(tok); setUserName(name);
    localStorage.setItem("estate_token", tok);
    localStorage.setItem("estate_user", name);
  };

  const handleLogout = () => {
    setToken(""); setUserName("");
    localStorage.removeItem("estate_token");
    localStorage.removeItem("estate_user");
  };

  const sendMessage = async (text) => {
    const msg = text || input.trim();
    if (!msg || loading) return;
    setInput("");

    const history = messages.map(m => ({ role: m.role, content: m.text }));
    setMessages(prev => [...prev, { role: "user", text: msg }]);
    setLoading(true);

    try {
      const res = await fetch(API_BASE + "/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
        body: JSON.stringify({ message: msg, conversation_history: history }),
      });

      if (res.status === 401) { handleLogout(); return; }
      const data = await res.json();

      setMessages(prev => [...prev, {
        role: "assistant",
        text: data.message,
        listings: data.listings || null,
        show_listings: data.show_listings,
        no_results: data.no_results || false,
      }]);
    } catch (e) {
      setMessages(prev => [...prev, { role: "assistant", text: "⚠️ Connection error. Please ensure the backend is running at " + API_BASE }]);
    }
    setLoading(false);
  };

  if (!token) return <AuthForm onLogin={handleLogin} />;

  return (
    <div style={{ minHeight: "100vh", background: "#0d0d0d", backgroundImage: "radial-gradient(ellipse at 10% 50%, rgba(212,175,55,0.06) 0%, transparent 50%)", fontFamily: "'DM Sans', sans-serif", display: "flex", flexDirection: "column" }}>
      {/* Google Fonts */}
      <style>{`@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700;800&family=DM+Sans:wght@400;500;600;700;800&display=swap'); * { box-sizing: border-box; } ::-webkit-scrollbar { width: 4px; } ::-webkit-scrollbar-track { background: transparent; } ::-webkit-scrollbar-thumb { background: rgba(212,175,55,0.2); border-radius: 2px; } input::placeholder { color: #4b5563; }`}</style>

      {/* Header */}
      <div style={{ padding: "16px 24px", borderBottom: "1px solid rgba(212,175,55,0.1)", display: "flex", alignItems: "center", justifyContent: "space-between", backdropFilter: "blur(10px)", position: "sticky", top: 0, zIndex: 10, background: "rgba(13,13,13,0.85)" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <div style={{ width: 38, height: 38, background: "linear-gradient(135deg, #d4af37, #f0c040)", borderRadius: 10, display: "flex", alignItems: "center", justifyContent: "center" }}>
            <Icon d={icons.home} size={20} color="#1a1200" />
          </div>
          <div>
            <div style={{ fontFamily: "'Cormorant Garamond', serif", fontSize: 18, fontWeight: 800, color: "#f0ede8", letterSpacing: -0.3 }}>EstateAI</div>
            <div style={{ fontSize: 11, color: "#6b7280" }}>AI Property Assistant</div>
          </div>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <div style={{ fontSize: 13, color: "#9ca3af" }}>Hi, <span style={{ color: "#d4af37", fontWeight: 600 }}>{userName}</span></div>
          <button onClick={handleLogout} style={{ display: "flex", alignItems: "center", gap: 6, background: "rgba(255,255,255,0.05)", border: "1px solid rgba(255,255,255,0.08)", borderRadius: 8, padding: "7px 12px", color: "#9ca3af", cursor: "pointer", fontSize: 13 }}>
            <Icon d={icons.logout} size={14} /> Logout
          </button>
        </div>
      </div>

      {/* Chat area */}
      <div style={{ flex: 1, overflowY: "auto", padding: "24px 20px", maxWidth: 800, width: "100%", margin: "0 auto" }}>
        {messages.map((msg, i) => <ChatMessage key={i} msg={msg} />)}

        {loading && (
          <div style={{ display: "flex", gap: 12, alignItems: "flex-start", marginBottom: 20 }}>
            <div style={{ width: 36, height: 36, borderRadius: "50%", background: "linear-gradient(135deg, #d4af37, #f0c040)", display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
              <Icon d={icons.sparkle} size={16} color="#1a1200" />
            </div>
            <div style={{ background: "rgba(212,175,55,0.08)", border: "1px solid rgba(212,175,55,0.2)", borderRadius: "4px 18px 18px 18px", padding: "14px 18px" }}>
              <div style={{ display: "flex", gap: 6 }}>
                {[0, 1, 2].map(i => (
                  <div key={i} style={{ width: 8, height: 8, borderRadius: "50%", background: "#d4af37", animation: `bounce 1.2s infinite ${i * 0.2}s`, opacity: 0.7 }} />
                ))}
              </div>
              <style>{`@keyframes bounce { 0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)} }`}</style>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Suggestions */}
      <div style={{ padding: "8px 20px", maxWidth: 800, width: "100%", margin: "0 auto" }}>
        <div style={{ display: "flex", gap: 8, overflowX: "auto", paddingBottom: 4 }}>
          {suggestions.map(s => (
            <button key={s} onClick={() => sendMessage(s)} style={{ flexShrink: 0, background: "rgba(212,175,55,0.08)", border: "1px solid rgba(212,175,55,0.2)", borderRadius: 20, padding: "6px 14px", color: "#d4af37", fontSize: 12, cursor: "pointer", fontWeight: 500, whiteSpace: "nowrap", transition: "all 0.2s" }}
              onMouseEnter={e => { e.target.style.background = "rgba(212,175,55,0.15)"; }}
              onMouseLeave={e => { e.target.style.background = "rgba(212,175,55,0.08)"; }}>
              {s}
            </button>
          ))}
        </div>
      </div>

      {/* Input bar */}
      <div style={{ padding: "12px 20px 20px", maxWidth: 800, width: "100%", margin: "0 auto" }}>
        <div style={{ display: "flex", gap: 10, alignItems: "center", background: "rgba(255,255,255,0.04)", border: "1px solid rgba(212,175,55,0.2)", borderRadius: 16, padding: "8px 8px 8px 18px" }}>
          <input
            ref={inputRef}
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === "Enter" && !e.shiftKey && sendMessage()}
            placeholder="Ask about properties... e.g. '2BHK flat in Andheri under 50 lakhs'"
            style={{ flex: 1, background: "transparent", border: "none", color: "#f0ede8", fontSize: 14, outline: "none" }}
          />
          <button onClick={() => sendMessage()} disabled={!input.trim() || loading} style={{ width: 44, height: 44, background: input.trim() && !loading ? "linear-gradient(135deg, #d4af37, #f0c040)" : "rgba(255,255,255,0.08)", border: "none", borderRadius: 12, display: "flex", alignItems: "center", justifyContent: "center", cursor: input.trim() && !loading ? "pointer" : "not-allowed", transition: "all 0.2s", flexShrink: 0 }}>
            <Icon d={icons.send} size={18} color={input.trim() && !loading ? "#1a1200" : "#4b5563"} />
          </button>
        </div>
        <div style={{ textAlign: "center", marginTop: 8, color: "#374151", fontSize: 11 }}>
          Powered by Google Gemini AI • EstateAI © 2025
        </div>
      </div>
    </div>
  );
}
