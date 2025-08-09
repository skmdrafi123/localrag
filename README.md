# Fully Local RAG Application

This project provides a ready-to-run, fully local Retrieval-Augmented Generation (RAG) application. It allows you to chat with your documents using a local large language model (LLM), ensuring your data remains private. The entire stack is containerized with Docker and orchestrated with Docker Compose for easy setup.

## Features

- **100% Local & Private**: No cloud services or external API keys required. All components run on your machine.
- **Web UI**: A polished and user-friendly chat interface powered by [Chainlit](https://docs.chainlit.io/).
- **Document Upload**: Supports PDF, TXT, and Markdown files.
- **Local LLM**: Integrated with [Ollama](https://ollama.ai/) to run powerful LLMs like Llama 3 locally.
- **Vector Storage**: Uses [Qdrant](https://qdrant.tech/) for efficient and persistent vector search.
- **Streaming & Provenance**: Streams answers in real-time and provides source citations from your documents.
- **Easy Setup**: Get up and running with a single `docker-compose` command.

## Architecture

The application consists of three main services orchestrated by Docker Compose:

```
+-----------------+      +-----------------+      +----------------+
|   Chainlit UI   |----->|  Backend (API)  |<---->|     Qdrant     |
| (localhost:8080)|      | (localhost:8000)|      | (Vector DB)    |
+-----------------+      +-----------------+      +----------------+
        ^                        |
        |                        |
        +------------------------+
        |
+-----------------+
| Ollama Server   |
| (http://host.docker.internal:11434) |
+-----------------+
```

- **Chainlit UI**: The frontend application that the user interacts with.
- **Backend (FastAPI)**: The core service that handles document ingestion, RAG pipeline orchestration, and communication with other services.
- **Qdrant**: The vector database that stores document embeddings for fast retrieval.
- **Ollama**: Runs outside the Docker Compose stack on your host machine, serving the LLM.

## System Requirements

1.  **Docker & Docker Compose**: Make sure you have Docker and Docker Compose installed on your system.
    - [Install Docker](https://docs.docker.com/get-docker/)
    - [Install Docker Compose](https://docs.docker.com/compose/install/)
2.  **Ollama**: You need to have Ollama installed and running on your host machine.
    - [Install Ollama](https://ollama.ai/)
    - Pull a model, for example Llama 3:
      ```bash
      ollama pull llama3
      ```

## How to Run

1.  **Clone the repository**:
    ```bash
    git clone <repository-url>
    cd <repository-name>
    ```

2.  **Create an environment file**:
    Copy the example environment file to create your own configuration.
    ```bash
    cp infra/.env.example .env
    ```
    The default settings in `.env` should work for most local setups where Ollama is running on the standard port.

3.  **Build and start the services**:
    ```bash
    docker-compose up --build
    ```
    This command will build the Docker images for the backend and Chainlit UI, and start all the services.

4.  **Access the application**:
    Open your web browser and navigate to `http://localhost:8080`.

## How to Use

1.  **Upload a Document**: When you first open the application, you will be prompted to upload a document. Select a PDF, TXT, or MD file from your local machine.
2.  **Wait for Processing**: The application will process the document, which may take a few moments depending on its size. You will see a confirmation message when it's done.
3.  **Ask Questions**: Once the document is ingested, you can start asking questions in the chat input.
4.  **Get Answers**: The LLM will generate an answer based on the content of your document. The answer will be streamed to the UI, and the relevant source passages will be displayed below the answer.

## Running Tests

The repository includes a simple set of integration tests to verify that the backend services are running correctly.

To run the tests, first ensure the application is running (`docker-compose up`). Then, open another terminal and run the following command to execute the tests inside the backend container:

```bash
docker-compose exec backend pytest
```

## Configuration

You can customize the application by editing the `.env` file:

- `OLLAMA_HOST`: The URL of your running Ollama instance. The default `http://host.docker.internal:11434` allows the Docker containers to communicate with the Ollama service running on your host machine.
- `OLLAMA_MODEL`: The Ollama model to use (e.g., `llama3:latest`, `mistral:latest`).
- `QDRANT_COLLECTION_NAME`: The name of the collection to use in Qdrant.
- `EMBEDDING_MODEL_NAME`: The sentence-transformer model to use for embeddings.
- `CHUNK_SIZE` / `CHUNK_OVERLAP`: Parameters for text chunking.
- `BACKEND_PORT`: The port for the backend service.
