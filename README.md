Elara

Elara is my AI assistant that speaks for me, Fenet Gizaw, on my portfolio. Visitors can ask her about my projects, skills, internships, hackathons and background, and she answers from a set of notes I wrote about my own work. She can also read my GitHub live, build a CV for a specific role, and compare a job description against my documented experience.

Live demo: https://elara-ai-ashy.vercel.app

Portfolio | GitHub | LinkedIn

Why I built her

My portfolio page shows a list of projects and leaves the visitor to work out the rest. I wanted a recruiter, a collaborator or a client to be able to simply ask: what has she built, which project was the hardest, does her experience fit this role. Elara is that conversation, and building her was also a way to show the full stack and AI work behind it. The frontend, the backend, the language model integration, the live GitHub tools and the CV generator are all mine.

What she can do
Talk about me. Education, internships, hackathons, projects, working style and goals, answered in plain conversational language by reading across all my notes together.
Show her sources. Under each answer she lists the notes she relied on, so a visitor can see where the information came from.
Guide the visit. After an answer she offers a few follow-up paths, and the panel on the right changes with the topic: project details, experience, AI work, or the general overview.
Compare and explain projects. Ask which project was the most challenging and she answers with a comparison table and the reasoning. Ask about one project and she walks through its overview, architecture, pipeline, technologies, decisions, challenges, results and limitations. Where my notes do not cover something, she says so instead of guessing.
Match a job description. Paste a job posting and she lists each requirement with a Match, Partial or Gap rating and the evidence from my notes. The coverage figure is a plain count, and the method is written under the table.
Generate tailored CVs. Frontend, backend, full stack, AI/ML or the complete journey. Each CV contains only the projects tagged for that area, my photo and contact details in the header, and a short explanation of why those projects were chosen.
Read GitHub live. She can tell you how many public repositories I have, list the latest ones with links, read a repository's README, and report recent pushes.
Listen and speak. In Chrome or Edge, visitors can talk to her with the microphone and have her read the answer aloud.
Switch personality. Professional mode is clear and recruiter-friendly. Fun mode adds emojis and humor, and its jokes only come from real facts about me.
Describe herself. Ask who she is and she explains what she does and every technology she is built with.
Try it

Some questions to start with:

Who are you?
What has she built?
How many repositories does she have?
Compare her projects and tell me which one was the most technically challenging
Explain the architecture of her credit card anomaly detection project
Can I get her CV?
Paste a job description and see how it lines up
How a message travels
The browser sends the message to the FastAPI backend and reads the reply as a stream, so the first words appear almost immediately.
A LangGraph graph reads the message and sends it to one step: choose a CV area, build a CV, share links, tell a fun fact, answer a GitHub question, describe Elara, match a job, go deep on a project, or give a general answer. Each visitor session keeps its own conversation memory.
For a general answer, a fast model reads a catalog of all my notes and picks the ones the question needs. Gemini then answers from those notes in its own words and names the notes it used.
For a GitHub question, Gemini is given four tool declarations and must choose one. The backend's MCP client starts Elara's own MCP server, which calls the GitHub API and returns JSON. Elara answers only from that live data and includes the repository links.
The interface shows the reply with its sources, the follow-up buttons, and a side panel that matches the topic.
Tech stack
Part	What I used
Frontend	React, TypeScript, Vite, Tailwind CSS, lucide-react icons
Voice	Browser speech recognition and speech synthesis
Backend	Python, FastAPI, streaming responses
Orchestration	LangGraph state graph with a memory checkpointer per session
Language model	Google Gemini through the google-genai SDK, with a model chain, a low thinking setting for fast starts, and streaming output
Tool calling	Gemini function calling with a forced tool choice
MCP	A Python MCP server over stdio with four tools, plus an MCP client in the backend
Knowledge	Markdown notes with front matter, selected per question by a routing step
Other search modes	Full-notes mode, and a hybrid mode with BM25 and ChromaDB vector search plus a cross-encoder reranker
CVs	ReportLab and Pillow
Hosting	Vercel for the frontend, Render for the backend
The MCP tools

Elara's MCP server lives in src/mcp_server/github_server.py and exposes:

Tool	What it returns
repo_count	The number of public repositories
list_repos	The most recently updated repositories with description, language, date and link
get_repo	One repository's description, languages, topics and a README excerpt
recent_activity	Recent public pushes and new repositories

The tools read public GitHub data only. An exclude list keeps repositories and notes I do not want public out of her answers. Responses are cached on disk and requests are retried, so a slow moment on the network does not stall a visitor.

Fast and fair
Model chain. Gemini models are tried in order. A model that is busy or out of quota is set aside for a while and the next one answers. A separate group of models handles the small background steps, such as picking notes and choosing a tool.
Answer cache. Common questions, including every button in the interface, are answered from a pre-filled cache that ships with the code.
Per-visitor limit. A daily question limit per visitor keeps usage fair for everyone.
Project layout
elara-ai/
  frontend/                 React app (chat, sidebars, avatar, panels, voice)
  src/
    api/main.py             FastAPI app, streaming chat, CV downloads, activity feed
    generation/
      flow.py               LangGraph graph and routing
      chat.py               Gemini calls, model chain, source naming
      brain.py              Loads the notes, builds the catalog
      router.py             Picks the notes needed for a question
      extras.py             Chat, links, GitHub and self-description steps
      intel.py              Project intelligence, job match, CV explanation, caching
      github_tools.py       Tool declarations and forced tool choice
      mcp_client.py         MCP client used by the backend
      cv_data.py            Structured CV content and area tags
      cv_generator.py       PDF generation
      cache.py              Answer cache and pre-filled seed
      warm.py               Fills the cache with common questions
    mcp_server/
      github_server.py      Elara's MCP server
    ingestion/              GitHub sync and the vector index builder
    retrieval/              Hybrid retriever for the vector search mode
  tools/
    note.py                 Add a note from the command line
    gaps.py                 Ask recruiter-style questions and report what the notes cannot answer
    seed.py                 Build the pre-filled answer seed
  data/raw/                 The notes: identity, knowledge, memory, projects, github
  assets/photo.jpg          Photo used in the CV header
  render.yaml               Render service definition
Run it locally

You need Python 3.11, Node.js, and a Gemini API key.

bash
git clone https://github.com/Fenet254/elara-ai.git
cd elara-ai

python -m venv venv
# Windows: venv\Scripts\activate    macOS or Linux: source venv/bin/activate
pip install -r requirements-deploy.txt

cp .env.example .env
# open .env and set GEMINI_API_KEY

uvicorn src.api.main:app --reload --port 8000

In a second terminal:

bash
cd frontend
npm install
npm run dev

Open http://localhost:5173. The hybrid vector-search mode is optional and additionally needs chromadb and sentence-transformers.

Configuration

Backend settings live in .env. The names are listed in .env.example.

Variable	Purpose
GEMINI_API_KEY	Key for the Gemini API
GEMINI_MODELS	Models for answers, tried in order
SIDE_MODELS	Models for picking notes and choosing a tool
KNOWLEDGE_MODE	full, routed or retrieve. The default picks full or routed by the size of the notes
ANSWER_CACHE	1 turns on the answer cache
DAILY_QUESTION_LIMIT	Questions per visitor per day
GITHUB_USER	GitHub account Elara reads
GITHUB_TOKEN	Optional, raises the GitHub request limit
AUTO_SYNC	1 refreshes the GitHub notes in the background
ALLOWED_ORIGINS	Frontend addresses allowed to call the API, comma separated

The frontend reads VITE_API_URL, the address of the backend. It defaults to http://localhost:8000.

Adding to her knowledge

Elara learns from plain notes, so teaching her something new means writing a note, with no retraining.

bash
python -m tools.note "Availability" "Full sentences with the facts you want her to know."
python -m tools.gaps
python -m src.generation.warm
python -m tools.seed

tools.note writes the note with the right front matter. tools.gaps asks a set of recruiter-style questions and writes a report of the ones the notes cannot answer yet. warm and seed rebuild the pre-filled answers for the common questions after the notes change.

Deployment

The frontend is a Vite app deployed on Vercel from the frontend folder, with VITE_API_URL pointing at the backend. The backend is deployed on Render from render.yaml, with GEMINI_API_KEY and ALLOWED_ORIGINS set in the service environment. The backend runs on a free Render instance, so the first message after a quiet period can take a little longer while it wakes up.

About me

I am Fenet Gizaw, a fifth-year Software Engineering student at Jimma University working across full stack development and AI. Elara brings both together in one project.

Live demo: https://elara-ai-ashy.vercel.app
Portfolio: https://portfolio-gnab.vercel.app
GitHub: https://github.com/Fenet254
LinkedIn: https://www.linkedin.com/in/fenet-gizaw-b47003341
License

See the LICENSE file.
