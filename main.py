import os
import time
import asyncio
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse, StreamingResponse
from dotenv import load_dotenv
from openai import AsyncOpenAI


from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates





# Load .env
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

client = AsyncOpenAI(api_key=OPENAI_API_KEY)

app = FastAPI()
MODEL_NAME = "gpt-3.5-turbo"


# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# HTML Page
@app.get("/")
async def get_index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# ----------------------------
# 1. /chat - HTTP (non-streaming)
# ----------------------------
@app.post("/chat")
async def chat(request: Request):
    data = await request.json()
    prompt = data.get("prompt", "")

    start_time = time.time()

    try:
        response = await client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            stream=False
        )

        execution_time = round(time.time() - start_time, 2)

        return JSONResponse({
            "response": response.choices[0].message.content,
            "model": response.model,
            "execution_time": execution_time,
            "usage": response.usage.dict() if response.usage else {}
        })

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

# ----------------------------
# 2. /chat/stream - HTTP Streaming
# ----------------------------
@app.post("/chat/stream")
async def chat_stream(request: Request):
    data = await request.json()
    prompt = data.get("prompt", "")
    start_time = time.time()

    async def generate():
        try:
            response = await client.chat.completions.create(
                model=MODEL_NAME,
                messages=[{"role": "user", "content": prompt}],
                stream=True
            )

            async for chunk in response:
                content = chunk.choices[0].delta.content
                if content:
                    yield content

            exec_time = round(time.time() - start_time, 2)
            yield f"\n\n---END---\nExecution time: {exec_time} seconds | Model: {MODEL_NAME}"

        except Exception as e:
            yield f"\n\n[ERROR]: {str(e)}"

    return StreamingResponse(generate(), media_type="text/plain")

# ----------------------------
# 3. /ws/chat - WebSocket Streaming
# ----------------------------
@app.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket):
    await websocket.accept()

    try:
        while True:
            prompt = await websocket.receive_text()
            start_time = time.time()

            response = await client.chat.completions.create(
                model=MODEL_NAME,
                messages=[{"role": "user", "content": prompt}],
                stream=True
            )

            full_text = ""
            async for chunk in response:
                content = chunk.choices[0].delta.content
                if content:
                    full_text += content
                    await websocket.send_text(content)

            exec_time = round(time.time() - start_time, 2)
            await websocket.send_json({
                "type": "meta",
                "execution_time": exec_time,
                "model": MODEL_NAME,
                "length": len(full_text)
            })

    except WebSocketDisconnect:
        print("WebSocket disconnected.")
    except Exception as e:
        await websocket.send_json({"error": str(e)})
