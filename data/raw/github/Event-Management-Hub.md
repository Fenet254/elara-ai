---
category: projects
status: active
tags:
- github
- TypeScript
- JavaScript
title: Event-Management-Hub
url: https://github.com/Fenet254/Event-Management-Hub
---

Repository: Event-Management-Hub
Link: https://github.com/Fenet254/Event-Management-Hub
Languages: TypeScript, JavaScript
Last pushed: 2026-04-04
---
# Event Management Hub

Attractive event management platform built with NestJS + Nuxt 3.

---
## Tech Stack
- **Backend**: NestJS, Prisma, PostgreSQL, JWT, Multer
- **Frontend**: Nuxt 3 (Vue 3), TailwindCSS, Vee-validate
- **DB**: PostgreSQL (Docker)

---
## Quick Start
1. `docker-compose up -d` (starts Postgres:5432, pgAdmin:5050)
2. Backend: `cd backend && npm i && npm run prisma:generate && npm run prisma:db-push && npm run start:dev`
3. Frontend: `cd frontend && npm i && npm run dev`

**Backend API**: http://localhost:3000  
**Frontend**: http://localhost:3001

---
## Env Setup
Copy `.env.example` to `.env` in backend/frontend.