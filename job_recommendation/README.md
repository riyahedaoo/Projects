# Job Recommendation System

A full-stack job recommendation system with React frontend, FastAPI backend, and MCP server.

## Setup

### 1. Install Node.js (for frontend)

```bash
# Using Homebrew on macOS
brew install node
```

### 2. Install Python dependencies

```bash
pip3 install fastapi uvicorn python-multipart mcp
```

### 3. Start the Backend

```bash
cd backend
python3 main.py
```

Backend runs at: http://localhost:8000

### 4. Start the Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at: http://localhost:3000

## Project Structure

```
job_recommendation/
├── backend/
│   └── main.py          # FastAPI backend
├── frontend/
│   ├── src/
│   │   ├── App.jsx      # Main React component
│   │   ├── main.jsx     # Entry point
│   │   └── index.css    # Tailwind styles
│   ├── package.json
│   └── vite.config.js
├── workflow/
│   └── job_graph.py     # LangGraph workflow
├── job_search/
│   ├── job_retriever.py # FAISS retrieval
│   └── gap_analysis.py  # Skill gap analysis
└── llm/
    ├── skill_extraction.py
    └── preference_parser.py
```

## Features

- Resume parsing and skill extraction
- Semantic job search with FAISS
- Skill gap analysis
- Match scoring based on skills, seniority, and experience
- Modern React UI with Tailwind CSS
- MCP server for AI assistant integration

## MCP Server

The MCP server exposes job recommendation tools for AI assistants like Claude.

### Start the MCP Server

```bash
python3 mcp_server.py
```

### Available Tools

| Tool | Description |
|------|-------------|
| `find_matching_jobs` | Find jobs matching a resume with skill gap analysis |
| `extract_skills` | Extract skills from resume or job description text |
| `analyze_skill_gap` | Compare user skills against job requirements |
| `search_jobs_by_skill` | Search jobs by specific skills |
| `get_job_details` | Get details about a job by title or company |

### Available Resources

| Resource | Description |
|----------|-------------|
| `jobs://all` | List of all jobs in the database |
| `jobs://stats` | Statistics (count by seniority, location, top skills) |

### Claude Desktop Integration

Add to your Claude Desktop config (`~/Library/Application Support/Claude/claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "job-recommendation": {
      "command": "python3",
      "args": ["/path/to/job_recommendation/mcp_server.py"]
    }
  }
}
```
