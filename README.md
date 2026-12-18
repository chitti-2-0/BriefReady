# BriefReady

BriefReady turns messy client requests into verified, team-ready project briefs.

<p align="center">
  <img src="docs/images/briefready-poster.png" alt="BriefReady: client requests into verified, team-ready project briefs" width="700">
</p>

## Live Demo

- **App**: https://briefready-tau-three.vercel.app/
- The backend is on a free tier, so the first request after idle may take 30-60 seconds.

## The Problem & Solution

Agencies, freelancers, and product teams spend hours sorting through scattered client emails, PDFs, and meeting notes. Generic AI summaries often invent details or miss contradictions, forcing teams to guess what the client actually asked for. BriefReady extracts structured project briefs and verifies every supporting quote word for word against the original source. Gaps, vague wording, and conflicts are flagged automatically so your team can review and sign off with confidence.

## Features

- **Multi-source intake**: Paste client text or upload PDF and Word documents into a single brief.
- **Verified quotes only**: Every AI quote is checked word for word against the source, and unmatched quotes are dropped.
- **Gap and conflict detection**: Automatically highlights missing details, ambiguities, contradictions, and follow-up questions.
- **Team workspaces**: Collaborate with shared workspaces, comments, version history, and formal sign-off.
- **Human review before approval**: Keeps a human in the loop to confirm accuracy before a brief is marked approved.
- **Approved PDF export**: Generate a clean, client-ready PDF once the brief is approved.

## How It Works

1. **Upload**: Paste a client request or upload PDF and Word files.
2. **Verify**: Run AI analysis, review flagged gaps or conflicts, and confirm the extracted details.
3. **Align and Export**: Collaborate with your team, approve the brief, and export a client-ready PDF.

## Tech Stack

React, Vite, FastAPI, PostgreSQL, Google Gemini.

## Run Locally

### 1. Backend

1. Open a terminal in `backend/` and create a virtual environment:

   ```bash
   python -m venv .venv
   ```

2. Activate the virtual environment:

   ```bash
   # macOS / Linux
   source .venv/bin/activate
   ```

   ```powershell
   # Windows PowerShell
   .\.venv\Scripts\Activate.ps1
   ```

3. Install dependencies and create your `.env` file from the example template (see `backend/.env.example` for variable names, and add your own Gemini API key in `backend/.env`):

   ```bash
   pip install -r requirements.txt
   cp .env.example .env
   ```

4. Start the backend server:

   ```bash
   uvicorn main:app --reload
   ```

### 2. Frontend

1. Open a second terminal in `frontend/` and create your `.env` file from `frontend/.env.example`:

   ```bash
   cp .env.example .env
   ```

2. Install dependencies and start the development server:

   ```bash
   npm install
   npm run dev
   ```

## Deployment

Backend on Render, frontend on Vercel.
See [`render.yaml`](render.yaml) and [`vercel.json`](vercel.json).
