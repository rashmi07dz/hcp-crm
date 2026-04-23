import os

base = r'C:\Users\KIIT0001\hcp-crm\frontend\src'

files = {}

files['App.jsx'] = '''import React, { useState } from "react";
import { Provider } from "react-redux";
import store from "./store";
import { useDispatch, useSelector } from "react-redux";
import { setMode } from "./store/interactionSlice";
import LogInteractionForm from "./components/LogInteractionForm";
import ChatInterface from "./components/ChatInterface";
import InteractionsList from "./components/InteractionsList";
import "./App.css";

function AppContent() {
  const dispatch = useDispatch();
  const { mode } = useSelector(s => s.interactions);
  const [activeTab, setActiveTab] = useState("log");
  return (
    <div className="app">
      <header className="app-header">
        <div className="header-left">
          <div className="logo">
            <span className="logo-icon">💊</span>
            <span className="logo-text">HCP <strong>CRM</strong></span>
          </div>
          <div className="header-subtitle">Healthcare Professional Interaction Manager</div>
        </div>
        <div className="header-right"><span className="ai-badge">🤖 LangGraph + Groq</span></div>
      </header>
      <nav className="tab-nav">
        <button className={activeTab === "log" ? "tab-btn active" : "tab-btn"} onClick={() => setActiveTab("log")}>📝 Log Interaction</button>
        <button className={activeTab === "history" ? "tab-btn active" : "tab-btn"} onClick={() => setActiveTab("history")}>📚 Interaction History</button>
      </nav>
      {activeTab === "log" && (
        <div className="log-section">
          <div className="mode-toggle">
            <button className={mode === "form" ? "mode-btn active" : "mode-btn"} onClick={() => dispatch(setMode("form"))}>📋 Structured Form</button>
            <button className={mode === "chat" ? "mode-btn active" : "mode-btn"} onClick={() => dispatch(setMode("chat"))}>💬 AI Chat Agent</button>
          </div>
          <div className="mode-description">
            {mode === "form" ? "Fill in the structured form to log an HCP interaction manually." : "Describe the interaction in natural language - the AI agent logs it automatically."}
          </div>
          {mode === "form" ? <LogInteractionForm /> : <ChatInterface />}
        </div>
      )}
      {activeTab === "history" && <InteractionsList />}
    </div>
  );
}

export default function App() {
  return <Provider store={store}><AppContent /></Provider>;
}
'''

files['index.js'] = '''import React from "react";
import ReactDOM from "react-dom/client";
import "./index.css";
import App from "./App";

const root = ReactDOM.createRoot(document.getElementById("root"));
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
'''

files['index.css'] = '''* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: "Inter", sans-serif; background: #f0f4f8; }
'''

files['store/index.js'] = '''import { configureStore } from "@reduxjs/toolkit";
import interactionReducer from "./interactionSlice";
export const store = configureStore({ reducer: { interactions: interactionReducer } });
export default store;
'''

files['store/interactionSlice.js'] = '''import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import axios from "axios";

const API = "http://localhost:8000/api/interactions";

export const sendChatMessage = createAsyncThunk("interactions/sendChat", async ({ message, threadId }) => {
  const res = await axios.post(API + "/chat", { message, thread_id: threadId, hcp_id: 1 });
  return res.data;
});

export const submitForm = createAsyncThunk("interactions/submitForm", async (formData) => {
  const res = await axios.post(API + "/form", formData);
  return res.data;
});

export const fetchAllInteractions = createAsyncThunk("interactions/fetchAll", async () => {
  const res = await axios.get(API + "/");
  return res.data;
});

export const updateInteraction = createAsyncThunk("interactions/update", async ({ id, data }) => {
  const res = await axios.put(API + "/" + id, data);
  return res.data;
});

export const deleteInteraction = createAsyncThunk("interactions/delete", async (id) => {
  await axios.delete(API + "/" + id);
  return id;
});

const interactionSlice = createSlice({
  name: "interactions",
  initialState: { mode: "form", chatMessages: [], interactions: [], loading: false, error: null, successMessage: null, lastToolsUsed: [] },
  reducers: {
    setMode(state, action) { state.mode = action.payload; },
    addUserMessage(state, action) { state.chatMessages.push({ role: "user", content: action.payload }); },
    clearSuccess(state) { state.successMessage = null; },
    clearError(state) { state.error = null; }
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendChatMessage.pending, (state) => { state.loading = true; state.error = null; })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.loading = false;
        state.chatMessages.push({ role: "assistant", content: action.payload.reply, tools_used: action.payload.tools_used });
        state.lastToolsUsed = action.payload.tools_used || [];
      })
      .addCase(sendChatMessage.rejected, (state, action) => { state.loading = false; state.error = action.error.message; })
      .addCase(submitForm.pending, (state) => { state.loading = true; })
      .addCase(submitForm.fulfilled, (state, action) => {
        state.loading = false;
        state.interactions.unshift(action.payload);
        state.successMessage = "Interaction logged successfully!";
      })
      .addCase(submitForm.rejected, (state, action) => { state.loading = false; state.error = action.error.message; })
      .addCase(fetchAllInteractions.fulfilled, (state, action) => { state.interactions = action.payload; })
      .addCase(updateInteraction.fulfilled, (state, action) => {
        const idx = state.interactions.findIndex(i => i.id === action.payload.id);
        if (idx !== -1) state.interactions[idx] = action.payload;
        state.successMessage = "Interaction updated!";
      })
      .addCase(deleteInteraction.fulfilled, (state, action) => {
        state.interactions = state.interactions.filter(i => i.id !== action.payload);
      });
  }
});

export const { setMode, addUserMessage, clearSuccess, clearError } = interactionSlice.actions;
export default interactionSlice.reducer;
'''

files['components/LogInteractionForm.jsx'] = '''import React, { useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { submitForm, clearSuccess, clearError } from "../store/interactionSlice";

const TYPES = ["Visit", "Phone Call", "Email", "Conference", "Webinar"];
const OUTCOMES = ["Interested", "Requested Samples", "Needs Follow-up", "Not Interested", "Prescribed"];

export default function LogInteractionForm() {
  const dispatch = useDispatch();
  const { loading, successMessage, error } = useSelector(s => s.interactions);
  const today = new Date().toISOString().split("T")[0];
  const empty = { hcp_id: 1, hcp_name: "", rep_name: "", interaction_date: today, interaction_type: "Visit", drug_discussed: "", notes: "", outcome: "", follow_up_date: "", source: "form" };
  const [form, setForm] = useState(empty);
  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });
  const handleSubmit = (e) => {
    e.preventDefault();
    dispatch(submitForm(form)).then(() => { setForm(empty); setTimeout(() => dispatch(clearSuccess()), 3000); });
  };
  return (
    <div className="form-container">
      {successMessage && <div className="alert alert-success" onClick={() => dispatch(clearSuccess())}>✅ {successMessage}</div>}
      {error && <div className="alert alert-error" onClick={() => dispatch(clearError())}>❌ {error}</div>}
      <form onSubmit={handleSubmit} className="interaction-form">
        <div className="form-row">
          <div className="form-group"><label>HCP Name *</label><input name="hcp_name" value={form.hcp_name} onChange={handleChange} placeholder="Dr. Anjali Sharma" required /></div>
          <div className="form-group"><label>Rep Name</label><input name="rep_name" value={form.rep_name} onChange={handleChange} placeholder="Your name" /></div>
        </div>
        <div className="form-row">
          <div className="form-group"><label>Date</label><input type="date" name="interaction_date" value={form.interaction_date} onChange={handleChange} /></div>
          <div className="form-group"><label>Type</label><select name="interaction_type" value={form.interaction_type} onChange={handleChange}>{TYPES.map(t => <option key={t}>{t}</option>)}</select></div>
        </div>
        <div className="form-group"><label>Drug / Product</label><input name="drug_discussed" value={form.drug_discussed} onChange={handleChange} placeholder="e.g. Metformin 500mg" /></div>
        <div className="form-group"><label>Notes *</label><textarea name="notes" value={form.notes} onChange={handleChange} placeholder="Describe the interaction..." rows={4} required /></div>
        <div className="form-row">
          <div className="form-group"><label>Outcome</label><select name="outcome" value={form.outcome} onChange={handleChange}><option value="">-- Select --</option>{OUTCOMES.map(o => <option key={o}>{o}</option>)}</select></div>
          <div className="form-group"><label>Follow-up Date</label><input type="date" name="follow_up_date" value={form.follow_up_date} onChange={handleChange} /></div>
        </div>
        <button type="submit" className="btn-primary" disabled={loading}>{loading ? "⏳ Logging..." : "📋 Log Interaction"}</button>
      </form>
    </div>
  );
}
'''

files['components/ChatInterface.jsx'] = '''import React, { useState, useRef, useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import { sendChatMessage, addUserMessage } from "../store/interactionSlice";

const EXAMPLES = [
  "I visited Dr. Priya Mehta today at Apollo Hospital. We discussed Metformin 500mg. She was very interested.",
  "Log a call with Dr. Rajesh Kumar about Insulin Glargine on 2025-08-15. Follow up next week.",
  "Get the interaction history for HCP ID 1",
  "Analyze the sentiment and engagement for HCP ID 1",
  "Edit interaction ID 1 - change the outcome to Prescribed",
  "Schedule a follow-up for Dr. Priya Mehta on 2025-09-01 for interaction ID 1"
];

export default function ChatInterface() {
  const dispatch = useDispatch();
  const { chatMessages, loading } = useSelector(s => s.interactions);
  const [input, setInput] = useState("");
  const [threadId] = useState(() => "thread_" + Date.now());
  const bottomRef = useRef(null);
  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: "smooth" }); }, [chatMessages, loading]);
  const handleSend = () => {
    if (!input.trim() || loading) return;
    dispatch(addUserMessage(input));
    dispatch(sendChatMessage({ message: input, threadId }));
    setInput("");
  };
  const handleKey = (e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); handleSend(); } };
  return (
    <div className="chat-container">
      {chatMessages.length === 0 && (
        <div className="chat-welcome">
          <div className="chat-welcome-icon">🤖</div>
          <h3>AI Agent Ready</h3>
          <p>Describe an HCP interaction in plain English. The LangGraph agent will log it automatically.</p>
          <div className="example-prompts">
            <p className="example-label">Try an example:</p>
            {EXAMPLES.map((p, i) => <button key={i} className="example-chip" onClick={() => setInput(p)}>{p.length > 72 ? p.slice(0, 72) + "..." : p}</button>)}
          </div>
        </div>
      )}
      <div className="chat-messages">
        {chatMessages.map((msg, i) => (
          <div key={i} className={"chat-bubble " + msg.role}>
            <div className="bubble-header">{msg.role === "user" ? "👤 You" : "🤖 Agent"}</div>
            <div className="bubble-content">{msg.content}</div>
            {msg.tools_used && msg.tools_used.length > 0 && (
              <div className="tools-used">🔧 Tools: {msg.tools_used.map(t => <span key={t} className="tool-tag">{t}</span>)}</div>
            )}
          </div>
        ))}
        {loading && <div className="chat-bubble assistant"><div className="bubble-header">🤖 Agent</div><div className="typing-indicator"><span/><span/><span/></div></div>}
        <div ref={bottomRef} />
      </div>
      <div className="chat-input-area">
        <textarea value={input} onChange={e => setInput(e.target.value)} onKeyDown={handleKey} placeholder="Type your interaction... (Enter to send)" rows={3} disabled={loading} />
        <button className="btn-send" onClick={handleSend} disabled={loading || !input.trim()}>{loading ? "⏳" : "➤"}</button>
      </div>
    </div>
  );
}
'''

files['components/InteractionsList.jsx'] = '''import React, { useEffect, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { fetchAllInteractions, updateInteraction, deleteInteraction } from "../store/interactionSlice";

export default function InteractionsList() {
  const dispatch = useDispatch();
  const { interactions } = useSelector(s => s.interactions);
  const [editingId, setEditingId] = useState(null);
  const [editData, setEditData] = useState({});
  useEffect(() => { dispatch(fetchAllInteractions()); }, [dispatch]);
  const startEdit = (item) => { setEditingId(item.id); setEditData({ notes: item.notes || "", drug_discussed: item.drug_discussed || "", outcome: item.outcome || "", follow_up_date: item.follow_up_date || "" }); };
  const saveEdit = (id) => { dispatch(updateInteraction({ id, data: editData })); setEditingId(null); };
  const sc = (s) => ({ positive: "#22c55e", negative: "#ef4444", neutral: "#f59e0b" }[s] || "#f59e0b");
  return (
    <div className="list-container">
      <div className="list-header">
        <h3>All Interactions <span className="count-badge">{interactions.length}</span></h3>
        <button className="btn-refresh" onClick={() => dispatch(fetchAllInteractions())}>↻ Refresh</button>
      </div>
      {interactions.length === 0 && <div className="empty-state">No interactions yet. Use Form or Chat tab.</div>}
      <div className="interactions-grid">
        {interactions.map(item => (
          <div key={item.id} className="interaction-card">
            {editingId === item.id ? (
              <div className="edit-form">
                <input value={editData.drug_discussed} onChange={e => setEditData({...editData, drug_discussed: e.target.value})} placeholder="Drug discussed" />
                <textarea value={editData.notes} onChange={e => setEditData({...editData, notes: e.target.value})} placeholder="Notes" rows={3} />
                <input value={editData.outcome} onChange={e => setEditData({...editData, outcome: e.target.value})} placeholder="Outcome" />
                <input type="date" value={editData.follow_up_date} onChange={e => setEditData({...editData, follow_up_date: e.target.value})} />
                <div className="edit-actions">
                  <button className="btn-save" onClick={() => saveEdit(item.id)}>✅ Save</button>
                  <button className="btn-cancel" onClick={() => setEditingId(null)}>✖ Cancel</button>
                </div>
              </div>
            ) : (
              <React.Fragment>
                <div className="card-top"><div className="card-hcp">{item.hcp_name}</div><span className="sentiment-badge" style={{background: sc(item.sentiment)}}>{item.sentiment || "neutral"}</span></div>
                <div className="card-meta"><span>📅 {item.interaction_date || "No date"}</span><span>🔬 {item.drug_discussed || "N/A"}</span><span>📞 {item.interaction_type || "Visit"}</span><span className={"source-tag " + item.source}>{item.source === "chat" ? "🤖 Chat" : "📋 Form"}</span></div>
                {item.notes && <div className="card-notes">{item.notes}</div>}
                {item.outcome && <div className="card-outcome">✅ {item.outcome}</div>}
                {item.follow_up_date && <div className="card-followup">🔔 Follow-up: {item.follow_up_date}</div>}
                <div className="card-actions">
                  <button className="btn-edit" onClick={() => startEdit(item)}>✏️ Edit</button>
                  <button className="btn-delete" onClick={() => { if(window.confirm("Delete?")) dispatch(deleteInteraction(item.id)); }}>🗑️ Delete</button>
                </div>
              </React.Fragment>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
'''

files['App.css'] = '''@import url("https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap");
:root { --primary: #0f4c81; --primary-light: #1a6db5; --bg: #f0f4f8; --surface: #ffffff; --surface2: #f8fafc; --border: #e2e8f0; --text: #1e293b; --text-muted: #64748b; --shadow: 0 2px 12px rgba(15,76,129,0.08); --radius: 12px; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: "Inter", sans-serif; background: var(--bg); color: var(--text); min-height: 100vh; }
.app { max-width: 960px; margin: 0 auto; padding: 0 0 40px; }
.app-header { background: linear-gradient(135deg, var(--primary) 0%, var(--primary-light) 100%); color: white; padding: 20px 32px; display: flex; align-items: center; justify-content: space-between; box-shadow: 0 4px 20px rgba(15,76,129,0.25); }
.logo { display: flex; align-items: center; gap: 12px; }
.logo-icon { font-size: 28px; }
.logo-text { font-size: 22px; font-weight: 300; }
.logo-text strong { font-weight: 700; }
.header-subtitle { font-size: 12px; opacity: 0.75; margin-top: 2px; }
.ai-badge { background: rgba(255,255,255,0.15); border: 1px solid rgba(255,255,255,0.3); padding: 6px 14px; border-radius: 20px; font-size: 12px; }
.tab-nav { background: var(--surface); border-bottom: 2px solid var(--border); display: flex; padding: 0 24px; }
.tab-btn { background: none; border: none; padding: 16px 20px; font-family: "Inter", sans-serif; font-size: 14px; font-weight: 500; color: var(--text-muted); cursor: pointer; border-bottom: 2px solid transparent; margin-bottom: -2px; transition: all 0.2s; }
.tab-btn.active { color: var(--primary); border-bottom-color: var(--primary); }
.log-section { padding: 24px; }
.mode-toggle { display: flex; background: var(--surface); border-radius: var(--radius); padding: 4px; border: 1px solid var(--border); width: fit-content; gap: 4px; margin-bottom: 12px; }
.mode-btn { background: none; border: none; padding: 10px 20px; border-radius: 8px; font-family: "Inter", sans-serif; font-size: 14px; font-weight: 500; color: var(--text-muted); cursor: pointer; transition: all 0.2s; }
.mode-btn.active { background: var(--primary); color: white; box-shadow: 0 2px 8px rgba(15,76,129,0.3); }
.mode-description { font-size: 13px; color: var(--text-muted); margin-bottom: 20px; }
.form-container { background: var(--surface); border-radius: var(--radius); padding: 24px; box-shadow: var(--shadow); }
.interaction-form { display: flex; flex-direction: column; gap: 16px; }
.form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.form-group { display: flex; flex-direction: column; gap: 6px; }
.form-group label { font-size: 13px; font-weight: 600; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.5px; }
.form-group input, .form-group select, .form-group textarea { padding: 10px 14px; border: 1.5px solid var(--border); border-radius: 8px; font-family: "Inter", sans-serif; font-size: 14px; color: var(--text); background: var(--surface2); transition: border-color 0.2s; resize: vertical; }
.form-group input:focus, .form-group select:focus, .form-group textarea:focus { outline: none; border-color: var(--primary-light); background: white; }
.btn-primary { background: linear-gradient(135deg, var(--primary), var(--primary-light)); color: white; border: none; padding: 12px 28px; border-radius: 8px; font-family: "Inter", sans-serif; font-size: 15px; font-weight: 600; cursor: pointer; align-self: flex-start; }
.btn-primary:disabled { opacity: 0.5; cursor: not-allowed; }
.alert { padding: 12px 16px; border-radius: 8px; font-size: 14px; font-weight: 500; cursor: pointer; margin-bottom: 16px; }
.alert-success { background: #dcfce7; color: #166534; border: 1px solid #bbf7d0; }
.alert-error { background: #fee2e2; color: #991b1b; border: 1px solid #fecaca; }
.chat-container { background: var(--surface); border-radius: var(--radius); box-shadow: var(--shadow); display: flex; flex-direction: column; min-height: 520px; }
.chat-welcome { text-align: center; padding: 40px 24px 24px; color: var(--text-muted); }
.chat-welcome-icon { font-size: 48px; margin-bottom: 12px; }
.chat-welcome h3 { font-size: 18px; color: var(--text); margin-bottom: 8px; }
.example-prompts { margin-top: 20px; text-align: left; }
.example-label { font-size: 12px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 8px; }
.example-chip { display: block; width: 100%; text-align: left; background: var(--surface2); border: 1px solid var(--border); border-radius: 8px; padding: 10px 14px; font-family: "Inter", sans-serif; font-size: 13px; color: var(--text-muted); cursor: pointer; margin-bottom: 6px; transition: all 0.15s; }
.example-chip:hover { border-color: var(--primary-light); color: var(--primary); background: white; }
.chat-messages { flex: 1; padding: 16px 20px; display: flex; flex-direction: column; gap: 12px; overflow-y: auto; max-height: 380px; }
.chat-bubble { max-width: 85%; padding: 12px 16px; border-radius: 12px; }
.chat-bubble.user { background: var(--primary); color: white; align-self: flex-end; border-bottom-right-radius: 4px; }
.chat-bubble.assistant { background: var(--surface2); border: 1px solid var(--border); align-self: flex-start; border-bottom-left-radius: 4px; }
.bubble-header { font-size: 11px; font-weight: 600; opacity: 0.7; margin-bottom: 4px; text-transform: uppercase; }
.bubble-content { font-size: 14px; line-height: 1.5; white-space: pre-wrap; }
.tools-used { margin-top: 8px; font-size: 12px; color: var(--text-muted); display: flex; flex-wrap: wrap; gap: 4px; align-items: center; }
.tool-tag { background: var(--primary); color: white; padding: 2px 8px; border-radius: 20px; font-size: 11px; font-weight: 500; }
.typing-indicator { display: flex; gap: 4px; align-items: center; padding: 4px 0; }
.typing-indicator span { width: 7px; height: 7px; border-radius: 50%; background: var(--primary-light); animation: bounce 1.2s infinite; }
.typing-indicator span:nth-child(2) { animation-delay: 0.2s; }
.typing-indicator span:nth-child(3) { animation-delay: 0.4s; }
@keyframes bounce { 0%, 60%, 100% { transform: translateY(0); } 30% { transform: translateY(-6px); } }
.chat-input-area { border-top: 1px solid var(--border); padding: 16px; display: flex; gap: 10px; align-items: flex-end; }
.chat-input-area textarea { flex: 1; padding: 10px 14px; border: 1.5px solid var(--border); border-radius: 8px; font-family: "Inter", sans-serif; font-size: 14px; resize: none; background: var(--surface2); }
.chat-input-area textarea:focus { outline: none; border-color: var(--primary-light); background: white; }
.btn-send { background: var(--primary); color: white; border: none; width: 44px; height: 44px; border-radius: 8px; font-size: 18px; cursor: pointer; flex-shrink: 0; }
.btn-send:disabled { opacity: 0.4; cursor: not-allowed; }
.list-container { padding: 24px; }
.list-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px; }
.list-header h3 { font-size: 18px; font-weight: 600; }
.count-badge { background: var(--primary); color: white; font-size: 12px; padding: 2px 8px; border-radius: 20px; margin-left: 8px; }
.btn-refresh { background: none; border: 1px solid var(--border); padding: 6px 14px; border-radius: 6px; font-family: "Inter", sans-serif; font-size: 13px; cursor: pointer; color: var(--text-muted); }
.empty-state { text-align: center; padding: 60px 20px; color: var(--text-muted); font-size: 15px; }
.interactions-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.interaction-card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); padding: 16px; box-shadow: var(--shadow); }
.card-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
.card-hcp { font-weight: 600; font-size: 15px; }
.sentiment-badge { font-size: 11px; color: white; padding: 2px 8px; border-radius: 20px; font-weight: 600; text-transform: capitalize; }
.card-meta { display: flex; flex-wrap: wrap; gap: 8px; font-size: 12px; color: var(--text-muted); margin-bottom: 8px; }
.source-tag { padding: 1px 8px; border-radius: 10px; font-weight: 500; }
.source-tag.chat { background: #ede9fe; color: #6d28d9; }
.source-tag.form { background: #e0f2fe; color: #0369a1; }
.card-notes { font-size: 13px; color: var(--text); line-height: 1.4; margin-bottom: 6px; }
.card-outcome { font-size: 12px; color: #166534; background: #dcfce7; padding: 4px 8px; border-radius: 6px; display: inline-block; margin-bottom: 4px; }
.card-followup { font-size: 12px; color: #92400e; background: #fef3c7; padding: 4px 8px; border-radius: 6px; }
.card-actions { display: flex; gap: 8px; margin-top: 12px; }
.btn-edit, .btn-delete, .btn-save, .btn-cancel { border: none; padding: 6px 12px; border-radius: 6px; font-family: "Inter", sans-serif; font-size: 12px; font-weight: 500; cursor: pointer; }
.btn-edit { background: #e0f2fe; color: #0369a1; }
.btn-delete { background: #fee2e2; color: #991b1b; }
.btn-save { background: #dcfce7; color: #166534; }
.btn-cancel { background: #f1f5f9; color: #64748b; }
.edit-form { display: flex; flex-direction: column; gap: 8px; }
.edit-form input, .edit-form textarea { padding: 8px 10px; border: 1.5px solid var(--border); border-radius: 6px; font-family: "Inter", sans-serif; font-size: 13px; resize: vertical; }
.edit-actions { display: flex; gap: 8px; }
@media (max-width: 640px) { .form-row { grid-template-columns: 1fr; } .interactions-grid { grid-template-columns: 1fr; } .app-header { flex-direction: column; gap: 12px; } }
'''

for filepath, content in files.items():
    full_path = os.path.join(base, filepath.replace('/', os.sep))
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print('Written: ' + full_path)

print('\nALL FILES WRITTEN SUCCESSFULLY')
print('Now run: cd C:\\Users\\KIIT0001\\hcp-crm\\frontend && npm start')