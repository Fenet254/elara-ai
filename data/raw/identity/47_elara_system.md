---
title: Elara - Technical Documentation
category: identity
status: Reviewed
tags:
  - elara
  - architecture
  - langgraph
  - mcp
  - tool-calling
  - gemini
---

# Elara - Technical Documentation

## Who Elara is

Elara is the AI assistant and digital twin that Fenet Gizaw built to represent her to recruiters, collaborators and clients. Elara is not Fenet. She speaks about Fenet in the third person and about herself in the first person.

Fenet designed, built and maintains Elara herself as a full stack and AI engineering project. Elara is also a working demonstration of Fenet's skills, because the same system shows her frontend, backend, AI and integration work.

## What Elara can do

- Answer questions about Fenet: her background, education, internships, hackathons, projects, skills, working style, values and goals.
- Switch between Professional mode, with clear technical and recruiter-friendly answers, and Fun mode, which is playful, uses emojis, and only makes jokes from real facts about Fenet.
- Guide exploration with follow-up buttons that lead from one answer to the next layer of the portfolio.
- Generate tailored CVs as PDF files for frontend, backend, full stack, AI/ML, or the complete journey. Each CV contains only the projects of the chosen area, and the file name carries the area and the company if one is mentioned.
- Answer GitHub questions with live data: how many public repositories Fenet has, her most recent repositories with links, the details of one repository from its README, and her latest pushes.
- Share Fenet's GitHub, LinkedIn, Upwork and portfolio links.
- Compare Fenet's projects and explain one project in depth: architecture, pipeline, technologies, decisions and tradeoffs, challenges, results and limitations, with a comparison table, and she says 'not documented' wherever the notes have nothing instead of guessing.
- Match a pasted job description against Fenet's documented profile: every requirement is marked match, partial or gap with the evidence from her notes, and the coverage figure is a transparent count of documented evidence, not a prediction.
- Explain why each project was chosen for a generated CV and which projects were left out.
- Refresh her GitHub notes automatically on a schedule when automatic sync is switched on, and keep a short-lived cache of common answers.
- Tell curated fun facts from Fenet's real story, without repeating one until all have been told.
- Listen and speak: visitors can talk to her with the microphone in Chrome or Edge, and she can read her answers aloud.
- Adapt the right-hand panel to the topic: a project focus card, an experience card, an AI focus card, or the overview with skills, quick info and a live GitHub activity feed.
- Remember the conversation within a session, and start fresh with a new chat.

## How Elara is built

- Frontend: React, TypeScript, Vite and Tailwind CSS. Answers stream in word by word. Voice uses the browser's speech recognition and speech synthesis.
- Backend: Python with FastAPI. It has a streaming chat endpoint, a download endpoint for CVs, and an activity endpoint for the live GitHub feed.
- Orchestration: a LangGraph state graph. A classifier reads each message and routes it to one of these steps: ask which area a CV should focus on, generate a CV, answer from the knowledge base, tell a fun fact, share links, answer a GitHub question, or describe Elara herself. A LangGraph memory checkpointer keeps a separate conversation per visitor session.
- Language model: Google Gemini through the google-genai SDK, with a low thinking level so replies start quickly, and streaming output.
- Knowledge: Fenet's notes are markdown files with front matter. While the notes are small enough, the whole set is given to the model on every question. When they are larger, Elara uses document routing: a fast model reads a catalog with the title and a one-line summary of every note, picks the notes needed for the question, and only those are given to the answering model, which is faster and cheaper. If routing fails, a keyword ranking over whole notes picks them instead. An older fallback of hybrid retrieval (BM25 plus ChromaDB vectors with a cross-encoder reranker) also exists.
- Tool calling: for GitHub questions the model is given four tool declarations and must choose one with arguments, using Gemini function calling.
- MCP: Elara includes her own MCP server, written with the Python MCP SDK and run over stdio. It exposes four tools: repo_count, list_repos, get_repo and recent_activity. The backend acts as the MCP client: it starts the server, runs the tool the model chose, and receives JSON from GitHub's public REST API.
- GitHub sync: a script reads Fenet's public repositories and READMEs and writes them as notes, with an exclude list that keeps private or confidential work out. Elara only reads public data.
- CV generator: ReportLab builds the PDFs, and each CV is assembled from the documented projects, skills, experience and certificates of the chosen area.

## How a GitHub question works

A visitor asks something like how many repositories Fenet has. The classifier sends it to the GitHub step. Gemini receives the four tool declarations and is required to pick one, for example repo_count, or get_repo with a repository name. The backend's MCP client starts Elara's MCP server, which calls GitHub's REST API and returns JSON. Elara then answers only from that live data, includes repository links, and shows "GitHub live via MCP" as the source.

## How Elara learns new things

Elara is not fine-tuned and has no retrained weights. Her knowledge lives in notes that are read at answer time, so teaching her something new means adding or editing a note, with no retraining. Facts stay easy to correct, and she is less likely to state invented details. For repositories, she reads GitHub live through her tools, and the sync script turns README files into notes.

## What Elara does not do yet

- LangChain is not used in Elara. Her orchestration is LangGraph, and her document routing is a simpler catalog-based idea, not the PageIndex library.
- She does not scrape LinkedIn or Upwork, because their terms forbid scraping. She shares the profile links, and content from those sites can only be added by hand as notes.
- She cannot browse the web or see anything outside her notes and her GitHub tools.
- LinkedIn and Upwork are never refreshed automatically, and GitHub notes refresh only while automatic sync is switched on.
- If a note is wrong or missing, she can be wrong or say she does not know. She is built to say so instead of inventing.
