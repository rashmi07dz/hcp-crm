import React, { useState, useRef, useEffect } from "react";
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
