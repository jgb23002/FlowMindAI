# FlowMind AI Development Guide

## Project Overview

FlowMind AI is a full-stack web application with:

- **Backend**: Python FastAPI with LLM integration
- **Frontend**: React with TypeScript and Tailwind CSS

## Architecture

### Backend Architecture

```
Request → FastAPI Routes → Workflow Parser (LLM) → Workflow Executor → Response
                              ↓
                        LLMService (Claude/GPT-4)
```

### Frontend Architecture

```
User Input → React Components → API Client → FastAPI Backend → Workflow Execution
    ↓
State Management
    ↓
UI Components (WorkflowParser, Dashboard, Etc)
```

## Key Components

### Backend

#### `app/main.py`
- FastAPI application entry point
- Middleware configuration (CORS, logging)
- Route registration

#### `app/services/llm_service.py`
- Integrates with Claude API or OpenAI
- Parses natural language descriptions
- Validates and enhances workflows
- Generates execution code

#### `app/services/workflow_parser.py`
- Orchestrates the parsing pipeline
- Converts LLM output to structured Workflow objects
- Handles error cases and fallbacks

#### `app/services/workflow_executor.py`
- Executes workflows asynchronously
- Implements different action types (email, slack, http, etc)
- Tracks execution history

### Frontend

#### `src/App.tsx`
- Main application layout
- Overall component structure
- Header, footer, and routing

#### `src/components/WorkflowParser.tsx`
- Natural language input form
- Parsing status display
- Suggestions and feedback

#### `src/components/WorkflowCard.tsx`
- Workflow display component
- Execute, edit, delete actions
- Execution count and status

#### `src/services/api.ts`
- Axios client for API communication
- All workflow API methods
- Error handling

## Development Workflow

### Adding a New Action Type

1. **Data Model** (`app/models/workflow.py`)
   ```python
   class ActionType(str, Enum):
       # Add new action type
       MY_ACTION = "my_action"
   ```

2. **Executor** (`app/services/workflow_executor.py`)
   ```python
   async def _execute_my_action_step(self, step, context):
       # Implementation
       return {"step_id": step.id, "status": "success"}
   ```

3. **API Route** (optional) - Add endpoint if needed

4. **LLM Prompt** - Update parsing prompts to recognize the action

### Adding Frontend Features

1. Create component in `src/components/`
2. Add types in `src/services/types.ts`
3. Import and use in `src/App.tsx` or other components
4. Add API method in `src/services/api.ts` if needed

## Testing

### Backend Testing

```bash
cd backend
# Test API endpoints manually
curl -X POST http://localhost:8000/api/workflows/parse \
  -H "Content-Type: application/json" \
  -d '{"description": "Send me an email daily"}'
```

### Frontend Testing

View browser console (F12) for React errors and API responses.

### Manual Integration Testing

1. Start both servers
2. Enter a workflow description
3. Verify it parses correctly
4. Execute the workflow
5. Check execution results

## Debugging

### Backend Debugging

1. Enable debug mode: `DEBUG=true` in `.env`
2. Check logs in terminal running Uvicorn
3. Access API docs: http://localhost:8000/docs
4. Use Python debugger: `import pdb; pdb.set_trace()`

### Frontend Debugging

1. Open browser DevTools (F12)
2. Check Console tab for errors
3. Check Network tab for API calls
4. Use React DevTools extension

## Performance Considerations

### Backend
- Async/await for I/O operations
- LLM calls are the bottleneck (2-5 seconds typical)
- Cache LLM responses if possible
- Use connection pooling for databases

### Frontend
- Lazy load components with React.lazy()
- Code splitting with Vite
- API calls debounced/throttled
- Minimize re-renders with memoization

## Deployment

### Backend Deployment

```bash
# Production with Gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app

# Or with Docker
docker build -t flowmind-backend .
docker run -p 8000:8000 flowmind-backend
```

### Frontend Deployment

```bash
# Build for production
npm run build

# Deploy dist/ folder to your hosting
# Vercel, Netlify, GitHub Pages, etc
```

## Common Issues

### LLM Not Responding
- Check API key in .env
- Verify API account has remaining credits
- Check network connectivity
- Review LangChain logs

### CORS Errors
- Ensure frontend URL is in `ALLOWED_ORIGINS` in .env
- Verify CORS middleware is configured

### Workflow Parsing Failures
- Get better description (more specific)
- Check LLM output in logs
- Adjust temperature/model in llm_service.py

## Next Steps for Enhancement

1. **Database Integration**
   - Replace in-memory storage with SQLAlchemy
   - Add user authentication
   - Implement workflow history

2. **Real Integrations**
   - Implement actual email sending
   - Connect to Slack API
   - Add social media APIs

3. **Advanced Features**
   - Conditional branching
   - Error recovery/retries
   - Multi-step output chaining
   - Workflow templates

4. **Production Ready**
   - Error tracking (Sentry)
   - Performance monitoring
   - API rate limiting
   - Comprehensive testing
   - CI/CD pipeline

## Resources

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [LangChain Docs](https://python.langchain.com/)
- [React Docs](https://react.dev/)
- [Tailwind CSS](https://tailwindcss.com/)
- [TypeScript](https://www.typescriptlang.org/)
