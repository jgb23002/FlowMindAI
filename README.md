# FlowMind AI - Natural Language Workflow Automation

Transform your repetitive tasks into automated workflows using plain English. FlowMind AI uses generative AI to parse natural language descriptions and automatically generates executable automation pipelines.

## 🎯 Overview

**Problem**: Most automation tools (Zapier, Make) require complex manual configuration. Non-technical users are locked out, and even technical users waste hours on setup.

**Solution**: Describe your workflow in natural language, and FlowMind AI automatically:
- Parses your intent using LLM (Claude/GPT-4)
- Extracts structured workflow steps
- Maps steps to API actions
- Generates a production-ready automation script

## ✨ Features

- 🗣️ **Natural Language Input** - Describe workflows like you'd tell a friend
- 🤖 **AI-Powered Parsing** - Uses Claude/GPT-4 to understand intent
- ⚡ **Multi-Action Support** - Email, Slack, HTTP, Calendar, Database, Webhooks
- 🚀 **One-Click Deployment** - Execute workflows immediately
- 📊 **Execution History** - Track all workflow runs
- 🔄 **Schedule Support** - Cron-based scheduling
- ✅ **Validation & Suggestions** - Get feedback before deployment

## 🛠️ Tech Stack

### Backend
- **Python** with **FastAPI** - High-performance async API
- **LangChain** - LLM orchestration and prompt management
- **Claude API / OpenAI API** - Generative AI for intent parsing
- **Pydantic** - Data validation and settings management
- **Uvicorn** - ASGI server

### Frontend
- **React 18** - Modern UI framework
- **TypeScript** - Type-safe development
- **Tailwind CSS** - Utility-first styling
- **Vite** - Next-generation bundler
- **Lucide React** - Beautiful icons

## 📋 Project Structure

```
FlowMind-AI/
├── backend/                 # FastAPI application
│   ├── app/
│   │   ├── main.py         # FastAPI app entry point
│   │   ├── config.py       # Configuration & settings
│   │   ├── models/         # Data models (Workflow, Step, etc)
│   │   ├── services/       # Business logic
│   │   │   ├── llm_service.py       # LLM integration
│   │   │   ├── workflow_parser.py   # NL parsing
│   │   │   └── workflow_executor.py # Execution engine
│   │   └── api/            # API routes
│   │       └── workflows.py    # Workflow endpoints
│   ├── requirements.txt
│   ├── .env.example
│   └── .gitignore
├── frontend/                # React application
│   ├── src/
│   │   ├── App.tsx         # Main component
│   │   ├── main.tsx        # Entry point
│   │   ├── pages/          # Page components
│   │   ├── components/     # Reusable components
│   │   ├── services/       # API client & types
│   │   └── index.css       # Global styles
│   ├── index.html
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   └── tailwind.config.js
└── README.md
```

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 16+
- Anthropic API key (or OpenAI API key)

### Backend Setup

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Create Python virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

5. **Start backend server**
   ```bash
   python -m uvicorn app.main:app --reload --port 8000
   ```

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start development server**
   ```bash
   npm run dev
   ```

4. **Open browser**
   ```
   http://localhost:5173
   ```

## 📖 Usage Examples

### Example 1: Daily Email Digest

**Input:**
```
Every Monday at 9am, summarize my unread emails and send me a Slack digest
```

**Generated Workflow:**
```
1. [TRIGGER] Schedule: 0 9 * * 1
2. [EMAIL] Get unread emails
3. [HTTP] Summarize with Claude API
4. [SLACK] Send digest to #daily-digest
```

### Example 2: Social Media Publishing

**Input:**
```
When a new blog post is published, automatically post it to Twitter with 5 hashtags
```

**Generated Workflow:**
```
1. [TRIGGER] Webhook: /webhook/blog-post
2. [HTTP] GET blog post content
3. [HTTP] Generate tweet with Claude
4. [WEBHOOK] Post to Twitter API
```

### Example 3: Lead Management

**Input:**
```
Save all form submissions to a Google Sheet and notify the sales team on Slack with name and email
```

**Generated Workflow:**
```
1. [TRIGGER] Webhook: form submission
2. [DATABASE] Append to Google Sheet
3. [SLACK] Post notification with details
```

## 🔌 API Endpoints

### Parse Workflow
```bash
POST /api/workflows/parse
Content-Type: application/json

{
  "description": "Every Monday at 9am, summarize my unread emails"
}
```

Response:
```json
{
  "success": true,
  "workflow_id": "abc-123",
  "steps_count": 3,
  "confidence_score": "95%",
  "suggestions": ["Consider adding error handling"]
}
```

### Execute Workflow
```bash
POST /api/workflows/execute/{workflow_id}
Content-Type: application/json

{
  "context": {},
  "dry_run": false
}
```

### List Workflows
```bash
GET /api/workflows/workflows
```

### Get Workflow Details
```bash
GET /api/workflows/workflows/{workflow_id}
```

## 🤖 Understanding the LLM Flow

### 1. Intent Parsing
The LLM analyzes the natural language description to extract:
- Workflow title
- Trigger type (manual, schedule, webhook)
- Sequence of actions
- Parameters for each action

### 2. Validation & Enhancement
The system validates the parsed structure and:
- Detects missing information
- Suggests workflow improvements
- Calculates confidence score

### 3. Code Generation
Generates production-ready Python code with:
- Error handling
- Rate limiting
- Retry logic
- Proper logging

## 🔐 Configuration

### Environment Variables

```bash
# LLM Configuration
LLM_PROVIDER=anthropic              # or openai
ANTHROPIC_API_KEY=sk-ant-...        # Your Anthropic key
OPENAI_API_KEY=sk-...               # Your OpenAI key (optional)
MODEL_NAME=claude-3-sonnet-20240229 # Model to use

# FastAPI Configuration
DEBUG=true
ENVIRONMENT=development
LOG_LEVEL=INFO

# CORS
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173

# Database (optional for persistence)
DATABASE_URL=sqlite:///./flowmind.db
```

## 🧪 Testing the System

### 1. Start Both Servers
```bash
# Terminal 1: Backend
cd backend
python -m uvicorn app.main:app --reload

# Terminal 2: Frontend
cd frontend
npm run dev
```

### 2. Test with Example Workflows

Try these descriptions in the UI:
- "Send me an email every day at 9am"
- "Post my tweets to a spreadsheet"
- "Notify Slack when form is submitted"
- "Update calendar when email arrives"

### 3. Monitor API Calls
- Backend logs: Terminal window running Uvicorn
- Browser console: Frontend React app
- API docs: http://localhost:8000/docs

## 🚀 Workflow Actions

### Supported Actions

| Action | Description | Config |
|--------|-------------|--------|
| `email` | Send email | to, subject, body |
| `slack` | Send Slack message | channel, message, webhook_url |
| `http` | HTTP request | method, url, headers, body |
| `calendar` | Create calendar event | title, start_time, end_time |
| `database` | Database operation | query, table, data |
| `conditional` | If/else logic | condition, then_steps, else_steps |
| `delay` | Wait/pause | seconds |
| `webhook` | Call webhook | url, method, payload |

## 📊 Workflow Execution

When a workflow executes:

1. **Validation** - Check all steps are valid
2. **Execution** - Run steps in order (respecting dependencies)
3. **Error Handling** - Catch and log errors
4. **Monitoring** - Track execution time and results
5. **History** - Store execution record

## 🛠️ Development

### Adding New Action Types

1. Define in `app/models/workflow.py` - Update `ActionType` enum
2. Implement executor in `app/services/workflow_executor.py`
3. Add endpoint if needed in `app/api/workflows.py`
4. Update LLM prompts in `app/services/llm_service.py`

### Extending Frontend

1. Create new React components in `src/components/`
2. Add new pages in `src/pages/`
3. Update API client in `src/services/api.ts`
4. Add types in `src/services/types.ts`

## 🐛 Troubleshooting

### Backend Won't Start
```bash
# Check Python version
python --version  # Should be 3.9+

# Verify dependencies
pip list

# Check port 8000 is available
lsof -i :8000
```

### API Key Issues
```bash
# Verify API keys are set
echo $ANTHROPIC_API_KEY
echo $OPENAI_API_KEY

# Update .env file
cat backend/.env
```

### Frontend Not Connecting
- Verify backend is running on port 8000
- Check CORS configuration in `app/main.py`
- Open browser console for errors (F12)

### LLM Not Responding
- Check API key validity
- Verify internet connection
- Review LangChain logs
- Check rate limits on your API account

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [LangChain Documentation](https://python.langchain.com/)
- [React Documentation](https://react.dev/)
- [Claude API Reference](https://docs.anthropic.com/)
- [OpenAI API Reference](https://platform.openai.com/docs/)

## 🤝 Contributing

Contributions welcome! Areas for enhancement:

- [ ] Database persistence (SQLAlchemy integration)
- [ ] User authentication (JWT)
- [ ] More action types (GitHub, Jira, etc)
- [ ] Real email/Slack integration
- [ ] Advanced scheduling (temporal)
- [ ] Workflow version history
- [ ] Workflow templates
- [ ] Performance optimizations
- [ ] Comprehensive error handling
- [ ] Production deployment guide

## 📝 Future Enhancements

- **Multi-step Chains** - Workflows that feed output to next step
- **Conditional Logic** - If/else branching based on step results
- **Error Handling** - Retry policies and fallbacks
- **Team Collaboration** - Share workflows across teams
- **Analytics** - Insights on workflow efficiency
- **Marketplace** - Community workflow templates
- **Mobile App** - iOS/Android support
- **Advanced Scheduling** - Complex cron patterns

## 📄 License

MIT License - See LICENSE file for details

## 👤 Author

Created by Jiya Gorasiya

---

**Start automating today!** 🚀

Visit http://localhost:5173 to get started with FlowMind AI.
