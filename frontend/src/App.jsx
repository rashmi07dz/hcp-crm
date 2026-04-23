import React, { useState } from "react";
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
