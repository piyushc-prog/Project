# Chat with RAG API

A FastAPI application for multi-provider LLM chat with PDF upload, retrieval-augmented generation, and advanced RAG strategies.

## Key features

- User registration limited to `@intimetec.com` email addresses
- Multi-provider support: OpenRouter, HuggingFace, Azure OpenAI, Ollama
- Conversation creation and continuation with chat history
- PDF upload and retrieval using Chroma vector store
- Advanced RAG strategies:
  - hybrid chunking for PDF splitting
  - query rewriting for better retrieval queries
  - result reranking for improved relevance
  - metadata filtering for targeted document retrieval
- Message updates that regenerate assistant replies when user text changes

## Requirements

- Python 3.11+ (project uses a virtual environment)
- A database accessible via `DATABASE_URL`
- One or more LLM provider credentials/configuration
- `pip install -r requirements.txt`

## Environment variables

Create a `.env` file in the project root with at least:

```env
DATABASE_URL=sqlite:///./database.db
OPENROUTER_API_KEY=your_openrouter_api_key
# or
HUGGINGFACE_API_KEY=your_huggingface_api_key
HF_MODEL=your_hf_model
# or
AZURE_OPENAI_API_KEY=your_azure_api_key
AZURE_OPENAI_ENDPOINT=https://<your-azure-endpoint>.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT=<deployment-name>
# or
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3
```

## Installation

```bash
cd "c:\Users\piyush.c\Downloads\Project"
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Run the app

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

## API endpoints

### Users

- `POST /users`
  - Register a new user
  - Email must end with `@intimetec.com`
  - Body example:

```json
{
  "username": "john_doe",
  "email": "john@intimetec.com",
  "password": "secret123"
}
```

- `GET /users`
  - List all users

- `DELETE /users/{user_id}`
  - Delete a user by ID

### Conversations

- `POST /conversations`
  - Start a conversation and send the first message
  - Body example:

```json
{
  "user_id": 1,
  "first_message": "Hello! Can you help me summarize a document?",
  "provider": "openrouter",
  "metadata_filters": {
    "source": "uploads/15/mydoc.pdf"
  }
}
```

- `PUT /conversations/{conversation_id}/messages`
  - Continue an existing conversation
  - Body example:

```json
{
  "user_id": 1,
  "provider": "openrouter",
  "message": "Can you explain that in simpler terms?",
  "metadata_filters": {
    "source": "uploads/15/mydoc.pdf"
  }
}
```

- `GET /conversations?user_id=1`
  - List all conversations for a user

- `GET /conversations/{conversation_id}`
  - Retrieve conversation details and message history

### Documents

- `POST /documents/upload`
  - Upload a PDF for a conversation
  - Required query parameters: `user_id`, `conversation_id`
  - PDF is stored under `uploads/{conversation_id}` and indexed in `chroma_Db/{conversation_id}`

- `POST /documents/chat`
  - Ask questions about the uploaded PDF
  - Body example:

```json
{
  "user_id": 1,
  "conversation_id": 3,
  "provider": "openrouter",
  "message": "What are the key points in this document?",
  "metadata_filters": {
    "source": "uploads/3/important.pdf"
  }
}
```

### Messages

- `PUT /messages/{message_id}`
  - Update a user message and regenerate the next assistant reply

## RAG behavior

- PDF uploads use hybrid chunking to preserve context and reduce missing data
- Retrieval uses vector similarity plus reranking
- Query rewriting improves follow-up question retrieval
- `metadata_filters` allows narrow filtering by document metadata such as `source`

## Notes

- The app initializes the database tables automatically on startup
- The default vector store path is `chroma_Db/{conversation_id}`
- Only `@intimetec.com` emails may register successfully

## Troubleshooting

- If the server fails to start due to missing `langchain` imports, ensure you installed dependencies in the project `venv`
- Make sure your `.env` values match the provider you want to use
- For Ollama, ensure the local Ollama server is running and reachable
