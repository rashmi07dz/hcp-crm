# HCP CRM - AI-First Healthcare Professional Interaction Manager

## Overview
An AI-powered CRM system for pharmaceutical field reps to log and manage HCP interactions using natural language or structured forms.

## Tech Stack
- **Frontend:** React, Redux Toolkit
- **Backend:** Python, FastAPI
- **AI Agent:** LangGraph + Groq (llama-3.3-70b-versatile)
- **Database:** MySQL
- **Font:** Google Inter

## 5 LangGraph Tools
1. **log_interaction** - Logs new HCP interaction from natural language
2. **edit_interaction** - Updates existing interaction by ID
3. **get_hcp_history** - Retrieves all interactions for an HCP
4. **schedule_followup** - Creates follow-up task for an HCP
5. **analyze_hcp_sentiment** - Analyzes engagement score from interaction history

## How to Run

### Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm start
```

## Environment Variables
Create `backend/.env`:
```
GROQ_API_KEY=your_groq_key
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/crm_hcp
```