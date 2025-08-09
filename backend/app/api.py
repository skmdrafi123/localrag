import os
import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
from langchain.text_splitter import RecursiveCharacterTextSplitter
from PyPDF2 import PdfReader
from backend.app.models import IngestResponse, QueryRequest, QueryResponse, Source
from backend.core.vectorstore import vector_store
from backend.core.ollama_client import ollama_client
from backend.core.config import settings

router = APIRouter()


@router.get("/health")
async def health_check():
    return {"status": "ok"}


@router.post("/ingest", response_model=IngestResponse)
async def ingest_file(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded.")

    file_extension = os.path.splitext(file.filename)[1].lower()
    content = ""

    try:
        if file_extension == ".pdf":
            pdf_reader = PdfReader(file.file)
            for i, page in enumerate(pdf_reader.pages):
                content += f"\n\n--- Page {i+1} ---\n\n"
                content += page.extract_text() or ""
        elif file_extension in [".txt", ".md"]:
            content = (await file.read()).decode("utf-8")
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type.")

        if not content.strip():
            raise HTTPException(status_code=400, detail="File is empty or contains no text.")

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP
        )
        chunks = text_splitter.split_text(content)

        metadatas = [{"source": file.filename, "text": chunk} for chunk in chunks]
        ids = [str(uuid.uuid4()) for _ in chunks]

        vector_store.upsert(texts=chunks, metadatas=metadatas, ids=ids)

        return IngestResponse(message="File ingested successfully.", filename=file.filename)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to ingest file: {e}")


def format_prompt(prompt: str, context: list[dict]) -> str:
    context_str = "\n\n".join([f"Source [{i+1}]:\n{c['text']}" for i, c in enumerate(context)])
    return f"""
Use the following pieces of context to answer the question at the end.
If you don't know the answer, just say that you don't know, don't try to make up an answer.
Provide a concise answer and include citations for each sentence where applicable, like [1], [2].
The sources are numbered starting from 1, and are provided in the context below.

Context:
{context_str}

Question: {prompt}

Helpful Answer:
"""


@router.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    try:
        search_results = vector_store.search(query_text=request.query, top_k=request.top_k)

        context_payloads = [result.payload for result in search_results if result.payload]

        sources = [
            Source(
                source=payload.get("source", "Unknown"),
                text=payload.get("text", ""),
                score=result.score,
            )
            for result, payload in zip(search_results, context_payloads)
        ]

        if not context_payloads:
            return QueryResponse(answer="I couldn't find any relevant information in the documents.", sources=[])

        formatted_prompt = format_prompt(request.query, context_payloads)
        answer = await ollama_client.generate(prompt=formatted_prompt)

        return QueryResponse(answer=answer, sources=sources)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process query: {e}")


@router.post("/query/stream")
async def query_stream(request: QueryRequest):
    try:
        import json

        search_results = vector_store.search(query_text=request.query, top_k=request.top_k)

        context_payloads = [result.payload for result in search_results if result.payload]

        sources = [
            Source(
                source=payload.get("source", "Unknown"),
                text=payload.get("text", ""),
                score=result.score,
            )
            for result, payload in zip(search_results, context_payloads)
        ]

        if not context_payloads:
            async def empty_stream():
                yield "data: " + json.dumps({"type": "token", "data": "I couldn't find any relevant information in the documents."}) + "\n\n"
            return StreamingResponse(empty_stream(), media_type="text/event-stream")

        formatted_prompt = format_prompt(request.query, context_payloads)

        async def stream_generator():
            # First, stream the answer tokens
            async for chunk in ollama_client.stream(prompt=formatted_prompt):
                yield "data: " + json.dumps({"type": "token", "data": chunk}) + "\n\n"

            # Then, stream the sources
            sources_data = [s.model_dump() for s in sources]
            yield "data: " + json.dumps({"type": "sources", "data": sources_data}) + "\n\n"

        return StreamingResponse(stream_generator(), media_type="text/event-stream")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process query: {e}")
