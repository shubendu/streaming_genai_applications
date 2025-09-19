# AI Streaming Chat Application

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation & Setup](#installation--setup)
- [API Documentation](#api-documentation)
- [Configuration](#configuration)
- [Deployment](#deployment)
- [Development](#development)
- [Troubleshooting](#troubleshooting)
- [Security](#security)
- [Contributing](#contributing)
- [License](#license)

## 🎯 Overview

The AI Streaming Chat Application is a FastAPI-based web service that provides three different methods for interacting with OpenAI's GPT models:

1. **HTTP REST API** - Standard request/response pattern
2. **HTTP Streaming** - Server-sent events for real-time response streaming
3. **WebSocket** - Full-duplex communication for real-time chat

### Business Value

- **Real-time Communication**: Enables instant AI responses through multiple protocols
- **Scalable Architecture**: FastAPI foundation supports high-performance concurrent requests
- **Flexible Integration**: Multiple API patterns support various client requirements
- **Cost Optimization**: Streaming reduces perceived latency and improves user experience

## 🏗️ Architecture

### System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   FastAPI       │    │   OpenAI API    │
│   (HTML/JS)     │◄──►│   Backend       │◄──►│   Service       │
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Technology Stack

- **Backend Framework**: FastAPI
- **AI Service**: OpenAI GPT-3.5-turbo
- **Frontend**: Vanilla HTML/CSS/JavaScript
- **Environment Management**: Python dotenv
- **Template Engine**: Jinja2
- **Async Programming**: Python asyncio

### Project Structure

```
STREAMING APP/
├── main.py                 # Main FastAPI application
├── .env                   # Environment variables (excluded from git)
├── static/
│   └── app.js            # Frontend JavaScript
├── templates/
│   └── index.html        # Web interface template
├── env/                  # Python virtual environment
└── __pycache__/          # Python bytecode cache
```

## ✨ Features

### Core Functionality

- **Multi-Protocol Support**: REST, Streaming, and WebSocket APIs
- **Real-time Responses**: Streaming capabilities for improved UX
- **Performance Metrics**: Execution time tracking for all requests
- **Error Handling**: Comprehensive error responses and logging
- **Usage Tracking**: Token usage monitoring for cost management

### API Endpoints

| Endpoint | Method | Type | Description |
|----------|--------|------|-------------|
| `/` | GET | HTTP | Serves the web interface |
| `/chat` | POST | HTTP | Standard chat completion |
| `/chat/stream` | POST | HTTP | Streaming chat completion |
| `/ws/chat` | WebSocket | WebSocket | Real-time chat via WebSocket |

## 🔧 Prerequisites

### System Requirements

- **Python**: 3.8+ (tested with 3.10)
- **Memory**: Minimum 512MB RAM
- **Storage**: 100MB free space
- **Network**: Internet connection for OpenAI API access

### Required Services

- **OpenAI API**: Valid API key with GPT access
- **Python Environment**: Virtual environment recommended

## 🚀 Installation & Setup

### 1. Environment Setup

```bash
# Clone or download the project
cd "STREAMING APP"

# Create virtual environment
python -m venv env

# Activate virtual environment
# On Linux/Mac:
source env/bin/activate
# On Windows:
# env\Scripts\activate
```

### 2. Install Dependencies

```bash
# Install required packages
pip install fastapi uvicorn python-dotenv openai jinja2 python-multipart
```

### 3. Configuration

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

⚠️ **Security Note**: Never commit the `.env` file to version control.

### 4. Run the Application

```bash
# Development server
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Production server
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 5. Access the Application

- **Web Interface**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/docs#/

## 📚 API Documentation

### REST API Endpoint

#### POST /chat

Standard synchronous chat completion.

**Request:**
```json
{
  "prompt": "Your question here"
}
```

**Response:**
```json
{
  "response": "AI response text",
  "model": "gpt-3.5-turbo",
  "execution_time": 2.45,
  "usage": {
    "prompt_tokens": 10,
    "completion_tokens": 25,
    "total_tokens": 35
  }
}
```

### Streaming API Endpoint

#### POST /chat/stream

Server-sent events streaming response.

**Request:**
```json
{
  "prompt": "Your question here"
}
```

**Response:** Text stream with chunks followed by metadata.

### WebSocket Endpoint

#### WebSocket /ws/chat

Real-time bidirectional communication.

**Client Message:** Plain text prompt

**Server Messages:**
- Text chunks (as received from OpenAI)
- JSON metadata:
```json
{
  "type": "meta",
  "execution_time": 3.21,
  "model": "gpt-3.5-turbo",
  "length": 150
}
```

## ⚙️ Configuration

### Environment Variables

| Variable | Required | Description | Default |
|----------|----------|-------------|---------|
| `OPENAI_API_KEY` | Yes | OpenAI API authentication key | None |

### Application Configuration

Key configuration options in `main.py`:

```python
MODEL_NAME = "gpt-3.5-turbo"  # OpenAI model to use
```

### Performance Tuning

For production environments:

```bash
# Multi-worker setup
uvicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker

# Custom timeout settings
uvicorn main:app --timeout-keep-alive 30
```

## 🌐 Deployment

### Local Development

```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

### Production Deployment

#### Docker Deployment (Recommended)

Create `Dockerfile`:
```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY . /app
RUN pip install fastapi uvicorn python-dotenv openai jinja2

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t ai-chat-app .
docker run -p 8000:8000 --env-file .env ai-chat-app
```

#### Cloud Deployment

**AWS/Azure/GCP:**
- Use container services (ECS, Container Instances, Cloud Run)
- Set environment variables through cloud provider UI
- Configure load balancer for multiple instances

### Environment-Specific Configurations

#### Development
```bash
uvicorn main:app --reload --log-level debug
```

#### Staging
```bash
uvicorn main:app --log-level info --access-log
```

#### Production
```bash
uvicorn main:app --log-level warning --workers 4
```

## 🛠️ Development

### Code Standards

- **Python Style**: Follow PEP 8 guidelines
- **Async/Await**: Use async patterns for I/O operations
- **Error Handling**: Always include try-catch blocks for external API calls
- **Logging**: Use structured logging for production debugging

### Development Workflow

1. **Feature Development**:
   ```bash
   # Create feature branch
   git checkout -b feature/new-endpoint

   # Make changes
   # Test locally
   uvicorn main:app --reload

   # Commit changes
   git commit -m "Add new endpoint for X"
   ```

2. **Testing**:
   ```bash
   # Manual testing via web interface
   # API testing via curl or Postman
   curl -X POST "http://localhost:8000/chat" \
        -H "Content-Type: application/json" \
        -d '{"prompt": "Hello"}'
   ```

### Adding New Features

#### Example: Adding a New Endpoint

```python
@app.post("/chat/analyze")
async def analyze_text(request: Request):
    data = await request.json()
    text = data.get("text", "")

    # Add analysis logic here
    return JSONResponse({"analysis": "results"})
```

## 🔧 Troubleshooting

### Common Issues

#### 1. "Module not found" Error
```bash
# Ensure virtual environment is activated
source env/bin/activate  # Linux/Mac
# or
env\Scripts\activate  # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

#### 2. OpenAI API Key Issues
```bash
# Verify .env file exists and contains valid key
cat .env

# Test API key manually
python -c "import openai; print('API key valid' if openai.api_key else 'No API key')"
```

#### 3. WebSocket Connection Failures
- Check firewall settings
- Verify WebSocket support in browser
- Ensure proper protocol (ws:// vs wss://)

#### 4. Performance Issues
```bash
# Monitor resource usage
htop  # or top on basic systems

# Check memory usage
python -c "import psutil; print(f'Memory: {psutil.virtual_memory().percent}%')"
```

### Debugging Tips

1. **Enable Detailed Logging**:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

2. **Monitor API Calls**:
```python
# Add debugging to OpenAI calls
print(f"Sending prompt: {prompt[:50]}...")
```

3. **Check Network Connectivity**:
```bash
curl -I https://api.openai.com/v1/models
```

### Log Analysis

```bash
# Monitor application logs
uvicorn main:app --log-level debug 2>&1 | tee app.log

# Search for errors
grep -i error app.log
```

## 🔒 Security

### API Key Management

- **Never commit API keys** to version control
- Use environment variables for sensitive data
- Rotate API keys regularly
- Monitor API usage for anomalies

### Input Validation

```python
# Example input sanitization
def sanitize_prompt(prompt: str) -> str:
    # Remove potential injection attempts
    return prompt.strip()[:1000]  # Limit length
```

### Rate Limiting

```python
# Implement rate limiting for production
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/chat")
@limiter.limit("5/minute")
async def chat(request: Request):
    # Existing implementation
```

### CORS Configuration

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Specify allowed origins
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```

## 🤝 Contributing

### Development Setup

1. Fork the repository
2. Create a feature branch
3. Make changes following coding standards
4. Test thoroughly
5. Submit pull request with detailed description

### Code Review Checklist

- [ ] Code follows PEP 8 style guidelines
- [ ] All functions have proper error handling
- [ ] API endpoints return consistent response formats
- [ ] Security best practices are followed
- [ ] Performance impact is minimal

## 📄 License

This project is licensed under the MIT License. See LICENSE file for details.

## 📞 Support

For technical support or questions:

1. Check the [Troubleshooting](#troubleshooting) section
2. Review [API Documentation](#api-documentation)
3. Create an issue in the project repository
4. Contact the development team

---

**Last Updated**: September 2025
**Version**: 1.0.0
**Maintainer**: Development Team