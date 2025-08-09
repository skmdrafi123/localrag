import chainlit as cl
import httpx
import os
import json
from dotenv import load_dotenv

load_dotenv()

BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:8000/api/v1")
# For local dev
# BACKEND_URL = "http://localhost:8000/api/v1"


@cl.on_chat_start
async def on_chat_start():
    # Set up a file uploader
    files = None
    while files is None:
        files = await cl.AskFileMessage(
            content="Welcome to your local RAG application! Please upload a document to get started.",
            accept=["text/plain", "application/pdf", "text/markdown"],
            max_size_mb=100,
            timeout=1800,  # 30 minutes
        ).send()

    await handle_file_upload(files)


@cl.on_message
async def on_message(message: cl.Message):
    await handle_query(message)


async def handle_file_upload(files):
    for file in files:
        # Send the file to the backend
        await cl.Message(content=f"Processing `{file.name}`...").send()
        try:
            async with httpx.AsyncClient(timeout=300.0) as client:
                response = await client.post(
                    f"{BACKEND_URL}/ingest",
                    files={"file": (file.name, file.content, file.mime)},
                )
                response.raise_for_status()
            await cl.Message(content=f"`{file.name}` has been successfully ingested. You can now ask questions about it.").send()
        except httpx.HTTPStatusError as e:
            await cl.Message(content=f"Error processing `{file.name}`: {e.response.text}").send()
        except httpx.RequestError as e:
            await cl.Message(content=f"Error connecting to backend: {e}").send()


async def handle_query(message: cl.Message):
    msg = cl.Message(content="")
    await msg.send()

    try:
        async with httpx.AsyncClient(timeout=300.0) as client:
            async with client.stream(
                "POST",
                f"{BACKEND_URL}/query/stream",
                json={"query": message.content, "top_k": 3},
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line.startswith("data:"):
                        data_str = line[len("data:"):].strip()
                        if not data_str:
                            continue
                        try:
                            data = json.loads(data_str)
                            if data["type"] == "token":
                                await msg.stream_token(data["data"])
                            elif data["type"] == "sources":
                                sources = data["data"]
                                if sources:
                                    source_elements = [
                                        cl.Text(
                                            name=f"Source: {source.get('source', 'Unknown')}",
                                            content=source.get('text', ''),
                                            display="inline"
                                        )
                                        for source in sources
                                    ]
                                    msg.elements = source_elements
                                    await msg.update()
                        except json.JSONDecodeError:
                            print(f"Failed to decode JSON line: {data_str}")
                            continue

    except httpx.HTTPStatusError as e:
        await msg.update(content=f"Error processing your query: {e.response.text}")
    except httpx.RequestError as e:
        await msg.update(content=f"Error connecting to backend: {e}")
