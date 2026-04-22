# 🚀 FlowMind AI - Quick Reference Card

## 📍 Project Location
```
/tmp/FlowMind-AI
```

## ⚡ 5-Minute Quick Start

```bash
# 1. Navigate to project
cd /tmp/FlowMind-AI

# 2. Configure API keys
./setup-env.sh
# Follow prompts to enter Anthropic or OpenAI API key

# 3. Setup dependencies
./setup.sh

# 4. Start development servers
./start-dev.sh

# 5. Open browser
open http://localhost:5173
```

## 🔗 Important URLs

| Service | URL | Purpose |
|---------|-----|---------|
| Frontend | http://localhost:5173 | Web UI |
| Backend API | http://localhost:8000 | REST API |
| Swagger Docs | http://localhost:8000/docs | API Documentation |
| ReDoc | http://localhost:8000/redoc | API Reference |

## 📚 Documentation Files

| File | Purpose | Readers |
|------|---------|---------|
| README.md | Project overview | Everyone |
| GETTING_STARTED.md | Quick start | New users |
| DEVELOPMENT.md | Architecture | Developers |
| DOCKER.md | Deployment | DevOps |
| PROJECT_STRUCTURE.md | File organization | Developers |
| DELIVERY_SUMMARY.md | This project | Project managers |

## 🔧 File Structure

```
Backend:  backend/app/
  ├── main.py         (FastAPI entry point)
  ├── config.py       (Settings)
  ├── models/         (Data models)
  ├── services/       (Business logic)
  └── api/            (REST endpoints)

Frontend: frontend/src/
  ├── App.tsx         (Root component)
  ├── components/     (UI components)
  ├── pages/          (Page components)
  └── services/       (API client)
```

## 📡 API Quick Reference

```bash
# Parse workflow
curl -X POST http://localhost:8000/api/workflows/parse \
  -H "Content-Type: application/json" \
  -d '{"description": "Your workflow description"}'

# List workflows
curl http://localhost:8000/api/workflows/workflows

# Execute workflow
curl -X POST http://localhost:8000/api/workflows/execute/{id} \
  -H "Content-Type: application/json" \
  -d '{"context": {}, "dry_run": false}'

# Health check
curl http://localhost:8000/api/workflows/health
```

## 🛠️ Configuration

### Environment Variables (.env)
```bash
LLM_PROVIDER=anthropic              # or openai
ANTHROPIC_API_KEY=sk-ant-...        # Your Anthropic key
OPENAI_API_KEY=sk-...               # Your OpenAI key
DEBUG=false
ENVIRONMENT=development
ALLOWED_ORIGINS=http://localhost:*
```

## 🚀 Common Commands

### Backend
```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
npm run build
```

### Docker
```bash
docker-compose build
docker-compose up
docker-compose down
```

## 🔍 Debugging

### Backend Logs
- Terminal running `uvicorn` shows all logs
- Check `DEBUG=true` in `.env` for verbose output
- API docs at http://localhost:8000/docs

### Frontend Logs
- Browser DevTools (F12)
- Console tab for errors
- Network tab for API calls

### LLM Issues
- Verify API key in `.env`
- Check account has credits
- Review LangChain DEBUG mode

## 🚨 Troubleshooting

| Issue | Solution |
|-------|----------|
| Port 8000 in use | Kill process or change port in uvicorn |
| Port 5173 in use | Change port in vite.config.ts |
| Module not found | Run `pip install -r requirements.txt` |
| API key error | Verify .env file exists and has correct keys |
| CORS error | Add frontend URL to ALLOWED_ORIGINS in .env |
| LLM timeout | Check internet, verify API key, increase timeout |

## 📊 Example Workflows

Try typing these in the UI:

1. "Send me an email digest every Monday at 9am"
2. "Post new blog articles to Twitter with hashtags"
3. "Save form submissions to a spreadsheet"
4. "Notify Slack when new email arrives"
5. "Create calendar event from email"

## 🎯 Key Components

### Backend Services
- **LLMService** - Claude/OpenAI integration via LangChain
- **WorkflowParser** - Converts natural language to Workflow
- **WorkflowExecutor** - Runs workflow steps asynchronously

### Frontend Components
- **WorkflowParser** - Input and parsing display
- **Dashboard** - Lists workflows
- **WorkflowCard** - Workflow display
- **ExecutionResult** - Execution status

## 🔌 Adding New Features

### Add Action Type
1. Edit `backend/app/models/workflow.py` → `ActionType` enum
2. Edit `backend/app/services/workflow_executor.py` → Add `_execute_xxx_step()`
3. Update LLM prompts in `llm_service.py`

### Add Frontend Component
1. Create in `frontend/src/components/`
2. Update types in `frontend/src/services/types.ts`
3. Import in `frontend/src/App.tsx`

## 📦 Dependencies

**Python**
- fastapi, uvicorn (API)
- langchain, anthropic, openai (LLM)
- pydantic (validation)
- aiohttp (async HTTP)

**JavaScript**
- react, react-dom (UI)
- typescript (types)
- tailwindcss (styling)
- axios (HTTP)
- vite (bundler)

## 🎓 Learning Path

1. **Understand**: Read README.md
2. **Setup**: Follow GETTING_STARTED.md
3. **Explore**: Try example workflows
4. **Customize**: Edit action types
5. **Deploy**: Follow DOCKER.md
6. **Architect**: Study DEVELOPMENT.md

## 🔐 Security Notes

- ✅ Keep API keys in .env (not in code)
- ✅ Use .gitignore to exclude .env
- ✅ Validate all user inputs
- ✅ Use HTTPS in production
- ✅ Implement authentication for multi-user

## 📞 Quick Help

**API not responding?**
```bash
curl http://localhost:8000/api/workflows/health
```

**Can't connect to backend from frontend?**
- Check ALLOWED_ORIGINS in .env
- Verify backend running on 8000
- Check browser console (F12) for CORS errors

**LLM not parsing correctly?**
- Try more detailed description
- Check API key and credits
- Review execution logs

## ✨ What's Included

✅ 29 production files  
✅ Backend (Python/FastAPI)  
✅ Frontend (React/TypeScript)  
✅ 8 API endpoints  
✅ 4 React components  
✅ LLM integration  
✅ Docker setup  
✅ 6 documentation files  
✅ Setup scripts  

## 🚀 You're Ready!

```bash
cd /tmp/FlowMind-AI
./setup-env.sh
./setup.sh
./start-dev.sh
# Open http://localhost:5173
```

**Happy coding! 🎉**
