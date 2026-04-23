import React, { useState } from "react";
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
