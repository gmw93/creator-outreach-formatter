# Creator & Sponsor Outreach Formatter

A lightweight, zero-dependency Python web application that turns raw creator `.csv` roster exports and customizable agency templates into ready-to-send brand outreach emails—with optional AI-generated opening hooks powered by Gemini.

## Why I Built This
In creator partnerships and talent management, teams spend hours manually cleaning exported creator spreadsheets (`@` handles, view counts, niches) and rewriting pitch templates for different creator tiers and corporate sponsors. This tool automates the formatting pipeline while keeping templates editable by non-technical team members.

## Key Features
- **Zero Third-Party Dependencies:** Built entirely with Python's standard library (`http.server`, `csv`, `io`, `json`, `urllib.request`, `re`) and semantic vanilla HTML/JavaScript.
- **Dynamic Agency Templates (`templates.csv`):** Loads outreach tones dynamically via `GET /templates`, allowing managers to add or edit creator pitches and corporate sponsor templates without modifying Python code.
- **Automated Roster Cleanup:** Normalizes inconsistent social handles (e.g., `jordanvancefit` → `@jordanvancefit`), formats raw view counts with commas, and collapses extra whitespace automatically.
- **Context-Aware AI Hooks (Optional):** Uses `gemini-3.5-flash-lite` to generate a tailored 2-sentence opening hook informed by the full template body and creator context—without altering the core offer or sign-off.
- **Inbox-Ready Copy Actions:** Dedicated one-click copy buttons for **To (`Email`)**, **Subject**, **Body**, and **Full Draft** designed for pasting directly into Gmail or Outlook.

## Project Structure
```text
├── server.py              # Standard-library HTTP server, CSV parser, & Gemini API integration
├── index.html             # Frontend UI for CSV upload, tone selection, & field-level copying
├── templates.csv          # Editable outreach templates (creator pitches & brand sponsor pitches)
└── sample_creators.csv    # Sample roster dataset for immediate testing
```

## Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com<your-username>/<your-repo-name>.git
cd <your-repo-name>
```

### 2. (Optional) Set Your Gemini API Key
The app works out of the box without an API key for standard template formatting. To enable the **AI Hook** toggle:

**Windows (PowerShell):**
```powershell
\$env:GEMINI_API_KEY="your-gemini-api-key"
```

**macOS / Linux:**
```bash
export GEMINI_API_KEY="your-gemini-api-key"
```

### 3. Run the Server
```bash
python server.py
```
Open **`http://localhost:8000`** in your browser, upload `sample_creators.csv`, choose an outreach tone, and click **Generate Drafts**.
