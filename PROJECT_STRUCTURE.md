# Project Structure - FlowMind AI

## Directory Layout

```
FlowMind-AI/
│
├── backend/                          # FastAPI Backend
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                   # FastAPI app entry point
│   │   ├── config.py                 # Configuration & settings
│   │   │
│   │   ├── models/                   # Data models
│   │   │   ├── __init__.py
│   │   │   └── workflow.py           # Workflow, Step, Result models
│   │   │
│   │   ├── services/                 # Business logic
│   │   │   ├── __init__.py
│   │   │   ├── llm_service.py        # LLM integration (Claude/OpenAI)
│   │   │   ├── workflow_parser.py    # Natural language → Workflow
│   │   │   └── workflow_executor.py  # Workflow execution engine
│   │   │
│   │   └── api/                      # API routes
│   │       ├── __init__.py
│   │       └── workflows.py          # Workflow endpoints
│   │
│   ├── requirements.txt              # Python dependencies
│   ├── .env.example                  # Environment template
│   ├── .gitignore
│   └── Dockerfile                    # Docker configuration
│
├── frontend/                         # React Frontend
│   ├── src/
│   │   ├── components/               # React components
│   │   │   ├── WorkflowParser.tsx    # Natural language input
│   │   │   ├── WorkflowCard.tsx      # Workflow display
│   │   │   └── ExecutionResult.tsx   # Execution results
│   │   │
│   │   ├── pages/                    # Page components
│   │   │   └── Dashboard.tsx         # Main dashboard
│   │   │
│   │   ├── services/                 # API & utilities
│   │   │   ├── api.ts                # Axios API client
│   │   │   └── types.ts              # TypeScript types
│   │   │
│   │   ├── App.tsx                   # Root component
│   │   ├── main.tsx                  # Entry point
│   │   └── index.css                 # Global styles
│   │
│   ├── index.html                    # HTML entry
│   ├── package.json                  # NPM dependencies
│   ├── tsconfig.json                 # TypeScript config
│   ├── vite.config.ts                # Vite config
│   ├── tailwind.config.js            # Tailwind CSS config
│   ├── postcss.config.js             # PostCSS config
│   ├── .gitignore
│   └── Dockerfile                    # Docker configuration
│
├── README.md                         # Main documentation
├── DEVELOPMENT.md                    # Development guide
├── DOCKER.md                         # Docker guide
├── docker-compose.yml                # Docker Compose config
├── setup.sh                          # Setup script
├── start-dev.sh                      # Development start script
├── examples.py                       # Example workflows
└── .gitignore                        # Root git ignore

```

## File Descriptions

### Backend Files

**app/main.py**
- FastAPI application initialization
- CORS and middleware setup
- Route registration
- Startup/shutdown event handlers

**app/config.py**
- Pydantic settings management
- Environment variable loading
- Configuration validation

**app/models/workflow.py**
- ActionType enum
- WorkflowStep model
- Workflow model
- Request/response models
- Execution models

**app/services/llm_service.py**
- LLM client initialization
- Workflow description parsing
- Code generation
- Workflow validation/enhancement

**app/services/workflow_parser.py**
- Orchestrates LLM parsing
- Builds Workflow objects
- Error handling
- Handles feedback loop

**app/services/workflow_executor.py**
- Asynchronous workflow execution
- Action implementations (email, slack, http, etc)
- Execution history tracking
- Error handling and reporting

**app/api/workflows.py**
- REST API endpoints
- Request/response handling
- Workflow CRUD operations
- Execution endpoints

### Frontend Files

**src/App.tsx**
- Main layout component
- Header with branding
- Two-column layout
- Footer

**src/components/WorkflowParser.tsx**
- Natural language textarea input
- Parse button
- Response display
- Suggestions and error handling

**src/components/WorkflowCard.tsx**
- Workflow display
- Execute, edit, delete buttons
- Workflow metadata (steps, executions)
- Status badge

**src/components/ExecutionResult.tsx**
- Execution status display
- Step completion counter
- Errors and results listing
- Loading state

**src/pages/Dashboard.tsx**
- Workflow list view
- Workflow loading
- Delete confirmation
- Edit navigation

**src/services/api.ts**
- Axios API client
- Workflow API methods
- Error handling

**src/services/types.ts**
- TypeScript interfaces
- Type definitions
- Shape of API responses

**src/index.css**
- Global Tailwind imports
- Custom CSS classes
- Button and card styles

## Key Design Decisions

### Architecture
- **Separation of concerns**: Models, services, and API routes
- **Async execution**: Non-blocking workflow execution
- **Stateless API**: Facilitates horizontal scaling

### Frontend
- **React functional components**: Modern React patterns
- **TypeScript**: Type safety and better DX
- **Tailwind CSS**: Utility-first styling
- **Vite**: Fast development and building

### LLM Integration
- **LangChain**: Abstracts LLM provider differences
- **Structured prompts**: Consistent output formats
- **Validation layer**: Ensures parsing quality

## Data Flow

### Workflow Creation
1. User enters description in frontend
2. Frontend → POST /api/workflows/parse
3. Backend LLMService parses with Claude/GPT-4
4. WorkflowParser orchestrates and validates
5. Workflow stored in memory (or DB)
6. Response with confidence score and suggestions

### Workflow Execution
1. User clicks Execute button
2. Frontend → POST /api/workflows/execute/{id}
3. WorkflowExecutor runs steps asynchronously
4. Step results aggregated
5. Execution result returned immediately
6. Execution history stored

## Component Interaction

```
User Input (WorkflowParser)
    ↓
WorkflowAPI.parse()
    ↓
Backend: /api/workflows/parse
    ↓
LLMService.parse_workflow_description()
    ↓
WorkflowParser.parse()
    ↓
Workflow Object Created
    ↓
Response with suggestions
    ↓
Dashboard loads workflows
    ↓
Display in WorkflowCard components
```

## Extension Points

### Add New Action Type
1. Add to ActionType enum in models/workflow.py
2. Implement _execute_xxx_step in workflow_executor.py
3. Update LLM prompts to recognize action
4. Test in UI

### Add New Frontend Component
1. Create in src/components/
2. Add types to services/types.ts
3. Import and use in App.tsx or other components

### Add Database
1. Install SQLAlchemy
2. Create database models
3. Replace in-memory storage in workflows.py
4. Add migrations
