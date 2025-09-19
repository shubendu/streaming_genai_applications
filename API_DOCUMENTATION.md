# API Documentation

## 📋 Table of Contents

- [Overview](#overview)
- [Authentication](#authentication)
- [Base URL](#base-url)
- [Response Formats](#response-formats)
- [Endpoints](#endpoints)
- [WebSocket API](#websocket-api)
- [Error Handling](#error-handling)
- [Rate Limiting](#rate-limiting)
- [Examples](#examples)
- [SDKs and Client Libraries](#sdks-and-client-libraries)

## 🎯 Overview

The AI Streaming Chat Application provides three distinct communication patterns:

1. **REST API** - Traditional request/response
2. **Streaming API** - Server-sent events for real-time streaming
3. **WebSocket API** - Full-duplex real-time communication

All APIs use the same underlying AI model (GPT-3.5-turbo) but provide different interaction patterns for various use cases.

## 🔐 Authentication

Currently, the API does not require client authentication. The OpenAI API key is configured server-side.

**Future Enhancement**: Implement API key authentication for production use.

## 🌐 Base URL

```
Development: http://localhost:8000
Production: https://your-domain.com
```

## 📊 Response Formats

### Standard JSON Response

```json
{
  "response": "AI generated response text",
  "model": "gpt-3.5-turbo",
  "execution_time": 2.45,
  "usage": {
    "prompt_tokens": 15,
    "completion_tokens": 30,
    "total_tokens": 45
  }
}
```

### Error Response

```json
{
  "error": "Error description",
  "detail": "Detailed error information (optional)",
  "status_code": 500
}
```

## 🔗 Endpoints

### GET /

**Description**: Serves the web interface for testing APIs.

**Response**: HTML page with interactive testing interface.

**Example**:
```bash
curl http://localhost:8000/
```

---

### POST /chat

**Description**: Standard synchronous chat completion.

**Content-Type**: `application/json`

**Request Body**:
```json
{
  "prompt": "string (required) - The user's input prompt"
}
```

**Response**: JSON object with AI response and metadata.

**Status Codes**:
- `200`: Success
- `400`: Bad request (missing prompt)
- `500`: Internal server error

**Example**:
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is artificial intelligence?"}'
```

**Response**:
```json
{
  "response": "Artificial intelligence (AI) refers to the simulation of human intelligence processes by machines, especially computer systems...",
  "model": "gpt-3.5-turbo",
  "execution_time": 2.34,
  "usage": {
    "prompt_tokens": 8,
    "completion_tokens": 95,
    "total_tokens": 103
  }
}
```

---

### POST /chat/stream

**Description**: Streaming chat completion using Server-Sent Events.

**Content-Type**: `application/json`

**Request Body**:
```json
{
  "prompt": "string (required) - The user's input prompt"
}
```

**Response**:
- **Content-Type**: `text/plain`
- **Body**: Streaming text chunks followed by execution metadata

**Status Codes**:
- `200`: Success (streaming response)
- `400`: Bad request (missing prompt)
- `500`: Internal server error

**Example**:
```bash
curl -X POST http://localhost:8000/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Explain machine learning"}' \
  --no-buffer
```

**Response Stream**:
```
Machine learning is a subset of artificial intelligence...
[continues streaming]

---END---
Execution time: 3.21 seconds | Model: gpt-3.5-turbo
```

---

## 🔌 WebSocket API

### WebSocket /ws/chat

**Description**: Real-time bidirectional communication for chat.

**Protocol**: WebSocket

**Connection**:
```javascript
const socket = new WebSocket('ws://localhost:8000/ws/chat');
```

**Message Format**:

**Client → Server**: Plain text prompt
```
"What is the weather like today?"
```

**Server → Client**: Two types of messages:

1. **Text Chunks** (string):
```
"The weather today is"
" sunny and warm with"
" temperatures around 75°F."
```

2. **Metadata** (JSON):
```json
{
  "type": "meta",
  "execution_time": 1.89,
  "model": "gpt-3.5-turbo",
  "length": 45
}
```

**Connection States**:
- `onopen`: Connection established
- `onmessage`: Receiving response chunks or metadata
- `onerror`: Connection error
- `onclose`: Connection closed

**Example Implementation**:
```javascript
const socket = new WebSocket('ws://localhost:8000/ws/chat');

socket.onopen = function() {
    socket.send("Tell me a joke");
};

socket.onmessage = function(event) {
    try {
        const data = JSON.parse(event.data);
        if (data.type === 'meta') {
            console.log('Metadata:', data);
        }
    } catch (e) {
        // Text chunk
        console.log('Response chunk:', event.data);
    }
};

socket.onerror = function(error) {
    console.error('WebSocket error:', error);
};
```

## ⚠️ Error Handling

### Common Error Scenarios

#### 400 Bad Request
```json
{
  "error": "Missing required field: prompt"
}
```

#### 500 Internal Server Error
```json
{
  "error": "OpenAI API request failed",
  "detail": "API key is invalid or expired"
}
```

#### WebSocket Errors
```json
{
  "error": "Connection timeout"
}
```

### Error Response Codes

| Code | Description | Possible Causes |
|------|-------------|-----------------|
| 400 | Bad Request | Missing prompt, invalid JSON |
| 401 | Unauthorized | Invalid API key (future) |
| 429 | Rate Limited | Too many requests |
| 500 | Server Error | OpenAI API issues, server problems |
| 503 | Service Unavailable | Server maintenance, overload |

## 🚦 Rate Limiting

**Current**: No rate limiting implemented.

**Recommended for Production**:
- 60 requests per minute per IP
- 1000 requests per hour per API key
- Burst allowance: 10 requests per 10 seconds

**Headers** (future implementation):
```
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 45
X-RateLimit-Reset: 1634567890
```

## 📝 Examples

### JavaScript (Frontend)

#### Standard HTTP Request
```javascript
async function sendChat(prompt) {
    const response = await fetch('/chat', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ prompt })
    });

    const data = await response.json();
    return data.response;
}
```

#### Streaming Request
```javascript
async function sendStreamingChat(prompt) {
    const response = await fetch('/chat/stream', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ prompt })
    });

    const reader = response.body.getReader();
    const decoder = new TextDecoder();

    while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value);
        console.log(chunk);
    }
}
```

#### WebSocket Connection
```javascript
function connectWebSocket(prompt) {
    const socket = new WebSocket('ws://localhost:8000/ws/chat');

    socket.onopen = () => {
        socket.send(prompt);
    };

    socket.onmessage = (event) => {
        try {
            const meta = JSON.parse(event.data);
            console.log('Execution time:', meta.execution_time);
        } catch {
            console.log('Response:', event.data);
        }
    };
}
```

### Python Client

#### Using requests library
```python
import requests

def send_chat(prompt):
    response = requests.post(
        'http://localhost:8000/chat',
        json={'prompt': prompt}
    )
    return response.json()

# Usage
result = send_chat("What is Python?")
print(result['response'])
```

#### Using asyncio and aiohttp
```python
import asyncio
import aiohttp

async def send_streaming_chat(prompt):
    async with aiohttp.ClientSession() as session:
        async with session.post(
            'http://localhost:8000/chat/stream',
            json={'prompt': prompt}
        ) as response:
            async for chunk in response.content.iter_any():
                print(chunk.decode('utf-8'), end='')

# Usage
asyncio.run(send_streaming_chat("Explain async programming"))
```

### cURL Examples

#### Standard Chat
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Hello, how are you?"}'
```

#### Streaming Chat
```bash
curl -X POST http://localhost:8000/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Tell me a story"}' \
  --no-buffer
```

#### Health Check
```bash
curl -I http://localhost:8000/
```

## 🛠️ SDKs and Client Libraries

### Official SDK (Future)

```python
# Future Python SDK
from ai_chat_client import ChatClient

client = ChatClient(base_url="http://localhost:8000")

# Standard chat
response = client.chat("Hello world")

# Streaming chat
for chunk in client.stream("Tell me about AI"):
    print(chunk, end='')

# WebSocket chat
with client.websocket() as ws:
    ws.send("What's the weather?")
    for message in ws:
        print(message)
```

### Community Libraries

**JavaScript/TypeScript**:
```javascript
// Using fetch API (built-in)
import { ChatAPI } from './chat-api-client';

const client = new ChatAPI('http://localhost:8000');
const response = await client.send('Hello');
```

**Python**:
```python
# Using requests + websockets
import websockets
import requests

class ChatClient:
    def __init__(self, base_url):
        self.base_url = base_url

    def chat(self, prompt):
        response = requests.post(
            f"{self.base_url}/chat",
            json={"prompt": prompt}
        )
        return response.json()
```

## 🔧 Testing and Debugging

### API Testing Tools

**Postman Collection**:
```json
{
  "info": {
    "name": "AI Chat API",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/"
  },
  "item": [
    {
      "name": "Standard Chat",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\"prompt\": \"Hello AI\"}"
        },
        "url": {
          "raw": "{{base_url}}/chat",
          "host": ["{{base_url}}"],
          "path": ["chat"]
        }
      }
    }
  ]
}
```

**WebSocket Testing**:
```bash
# Using wscat
npm install -g wscat
wscat -c ws://localhost:8000/ws/chat
```

### Performance Testing

```bash
# Load testing with Apache Bench
ab -n 100 -c 10 -T application/json -p prompt.json http://localhost:8000/chat

# prompt.json content:
echo '{"prompt": "Test message"}' > prompt.json
```

---

**Last Updated**: September 2025
**API Version**: 1.0.0
**Documentation Version**: 1.0.0