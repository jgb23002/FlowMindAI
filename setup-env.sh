#!/bin/bash

# FlowMind AI - Environment Setup Helper

echo "🔧 FlowMind AI - Environment Configuration"
echo "=========================================\n"

# Prompt for Anthropic API Key
read -p "Enter your Anthropic API Key (or leave blank to skip): " ANTHROPIC_KEY
read -p "Enter your OpenAI API Key (or leave blank to skip): " OPENAI_KEY

if [ -z "$ANTHROPIC_KEY" ] && [ -z "$OPENAI_KEY" ]; then
    echo "❌ You must provide at least one API key!"
    exit 1
fi

# Determine which provider to use
if [ -z "$ANTHROPIC_KEY" ]; then
    PROVIDER="openai"
    echo "✅ Using OpenAI as LLM provider"
else
    PROVIDER="anthropic"
    echo "✅ Using Anthropic as LLM provider"
fi

# Create .env file
ENV_FILE="backend/.env"

cat > "$ENV_FILE" << EOF
# FlowMind AI Configuration
# Generated on $(date)

# LLM Configuration
LLM_PROVIDER=$PROVIDER
ANTHROPIC_API_KEY=$ANTHROPIC_KEY
OPENAI_API_KEY=$OPENAI_KEY
MODEL_NAME=claude-3-sonnet-20240229

# FastAPI Configuration
DEBUG=false
ENVIRONMENT=development
LOG_LEVEL=INFO

# CORS Configuration
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173,http://localhost:8000

# Database Configuration (optional)
DATABASE_URL=sqlite:///./flowmind.db
EOF

echo "✅ .env file created at $ENV_FILE"
echo "⚠️  Make sure to keep your API keys confidential!"
echo "\nNext steps:"
echo "1. Run: ./setup.sh"
echo "2. Run: ./start-dev.sh"
echo "3. Open: http://localhost:5173"
