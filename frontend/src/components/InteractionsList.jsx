import React, { useEffect, useState } from "react";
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
