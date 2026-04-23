import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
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
