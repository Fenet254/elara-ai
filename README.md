# Elara — My AI-Powered Digital Representative

![Eelara AI Assistant](screenshots/elara-preview.jpg) 

Elara is an AI-powered portfolio assistant I built to make my portfolio more interactive and accessible. It allows visitors to explore my background, skills, projects, and experience through natural conversations.

Instead of navigating through a traditional portfolio, visitors can simply ask questions and receive personalized answers about my work.

<p align="center">
  <a href="https://elara-ai-ashy.vercel.app">Live Demo</a> ·
  <a href="https://portfolio-gnab.vercel.app">My Portfolio</a> ·
  <a href="https://github.com/Fenet254">GitHub</a> ·
  <a href="https://www.linkedin.com/in/fenet-gizaw-b47003341">LinkedIn</a>
</p>

---

## ✨ Features

- Personal AI Assistant — Represents me by answering questions about my background, skills, and experience.
- Project Discovery — Explains my projects, technologies, and implementation details.
- Knowledge-Based Responses — Uses structured portfolio information to provide relevant answers.
- Job Matching — Helps identify opportunities that align with my skills and experience.
- Tailored CV Generation — Generates CV content adapted to specific job opportunities.
- GitHub Integration — Retrieves live repository information through GitHub MCP.
- Voice Interaction — Supports voice-based conversations.
- Personality Modes — Offers different conversational styles.

## 💬 What Visitors Can Ask

Visitors can ask Elara questions such as:

- Who am I?
- What technologies do I work with?
- Can you show my projects?
- What is my experience with React and Next.js?
- What projects have I recently worked on?
- How can someone contact me?

## 🏗️ Architecture

I built Elara using a React frontend, FastAPI backend, LangGraph orchestration, Google Gemini, and external integrations.

flowchart TD
    A[Visitor] --> B[React Frontend]
    B --> C[FastAPI Backend]
    C --> D[LangGraph AI Assistant]
    D --> E[Google Gemini]
    D --> F[Portfolio Knowledge]
    D --> G[GitHub MCP]
    E --> H[Contextual Response]
    F --> H
    G --> H
    H --> B


## 🛠️ Technology Stack

| Area | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite, Tailwind CSS, Lucide React |
| Backend | Python, FastAPI |
| AI Orchestration | LangGraph |
| AI Model | Google Gemini (google-genai) |
| Tool Integration | Python MCP server and client |
| Knowledge Base | Markdown |
| Retrieval | BM25, ChromaDB, Cross-Encoder (optional) |
| Document Generation | ReportLab, Pillow |
| Frontend Hosting | Vercel |
| Backend Hosting | Render |

## 🔗 GitHub MCP Integration

I integrated a custom Python MCP server to allow Elara to retrieve information directly from my GitHub account.

Available tools include:

| Tool | Purpose |
|---|---|
| repo_count | Retrieves my total repository count. |
| list_repos | Lists my repositories. |
| get_repo | Retrieves details about a specific repository. |
| recent_activity | Retrieves my recent GitHub activity. |

GitHub responses are disk-cached to reduce repeated requests and improve performance.

## ⚡ Performance & Reliability

I implemented several mechanisms to improve Elara's reliability and efficiency:

- Answer caching to reduce repeated AI processing.
- Knowledge routing and retrieval to provide relevant context.
- Fallback handling when external services are unavailable.
- Daily visitor limits to manage usage.
- Automatic GitHub synchronization to keep repository information updated.

## 🚀 Getting Started

### Prerequisites

- Python 3.11
- Node.js and npm
- Google Gemini API key
- Git

### 1. Clone the repository

git clone https://github.com/Fenet254/elara-ai.git
cd elara-ai


### 2. Set up the backend

Create and activate a virtual environment:

python -m venv .venv


Install dependencies:

pip install -r requirements-deploy.txt


Create a .env file in the backend project root and configure the required environment variables.

Start the backend:

uvicorn src.api.main:app --reload --port 8000


The API will be available at http://localhost:8000.

### 3. Set up the frontend

Open another terminal:

cd frontend
npm install
npm run dev

The frontend will be available at the local development URL displayed by Vite.

## ⚙️ Environment Variables

### Backend

| Variable | Description |
|---|---|
| GEMINI_API_KEY | Google Gemini API key. |
| GEMINI_MODELS | Ordered list of models used for answering. |
| SIDE_MODELS | Models used for note and tool selection. |
| KNOWLEDGE_MODE | Knowledge strategy: full, routed, or retrieve. |
| ANSWER_CACHE | Enables answer caching (1 to enable). |
| DAILY_QUESTION_LIMIT | Daily question limit per visitor. |
| GITHUB_USER | My GitHub username. |
| GITHUB_TOKEN | Optional GitHub token for API rate limits. |
| AUTO_SYNC | Enables automatic synchronization (1 to enable). |
| ALLOWED_ORIGINS | Comma-separated list of allowed frontend origins. |

### Frontend

| Variable | Description |
|---|---|
| VITE_API_URL | Backend API URL. Defaults to http://localhost:8000. |

Never commit API keys, tokens, or other secrets to the repository.

## 🧠 Managing Portfolio Knowledge

Elara uses structured Markdown files to understand my background, skills, projects, and experience.

Whenever I update my portfolio information, I can maintain the knowledge base using these commands.

Add or update a knowledge note:

python -m tools.note "Availability" "Full sentences with the facts you want her to know."


Identify knowledge gaps:

python -m tools.gaps


Warm the response-generation cache:

python -m src.generation.warm


Seed the knowledge base:

python -m tools.seed


## 🌐 Deployment

I use:

- Vercel for frontend hosting.
- Render for backend hosting.

For production deployment:

1. Deploy the backend to Render.
2. Configure the backend environment variables.
3. Deploy the frontend to Vercel.
4. Set VITE_API_URL to the deployed backend API URL.
5. Configure ALLOWED_ORIGINS with the deployed frontend origin.
6. Verify the AI assistant and GitHub integration.

## 👩‍💻 About Me

I'm a developer interested in building practical software solutions and exploring the possibilities of artificial intelligence.

I built Elara as an exploration of how AI can transform a traditional portfolio into an interactive, conversational experience.

You can learn more about me through my Portfolio (https://portfolio-gnab.vercel.app/), GitHub (https://github.com/Fenet254), and LinkedIn (https://www.linkedin.com/in/fenet-gizaw-b47003341).

## 📄 License

This project is licensed under the terms specified in the [LICENSE](LICENSE) file.