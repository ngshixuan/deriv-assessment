# QA Service

This project is a simple Question and Answering API built with [FastAPI](https://fastapi.tiangolo.com/). It allows users to ask questions and retrieves relevant snippets from a predefined set of static documents using basic text matching and overlap scoring.

The service responds with:

- An **answer** text derived from the documents.
- A list of **citations** (document IDs, titles, and snippets) where the answer was found.
- A **confidence** score based on word overlap.
- A **fallback** indicator (true if no relevant answer was found).

## Prerequisites

- Python 3.7 or higher

## Setup

1. **Install dependencies**
   Install the required Python packages (`fastapi`, `pydantic`, and `uvicorn` for the server):
    ```bash
    pip install fastapi pydantic uvicorn
    ```

## Running the API

Start the FastAPI application by running the following command:

```bash
uvicorn qaService:app --reload
```

The server will start locally at `http://127.0.0.1:8000`.
FastAPI automatically generates interactive API documentation. You can view and test the API by navigating to:

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

## API Endpoints

### `POST /answer`

**Request Body:**

```json
{
    "question": "What is the refund policy?"
}
```

**Response:**

```json
{
    "answer": "Customers can request a refund within 30 days of purchase.",
    "citations": [
        {
            "doc_id": "doc_1",
            "title": "Refund Policy",
            "snippet": "Customers can request a refund within 30 days of purchase"
        }
    ],
    "confidence": 0.6,
    "fallback": false
}
```

## Running the Local Test

The script also contains an embedded test snippet. You can run the script directly to see a quick local test of the QA logic:

```bash
python qaService.py
```
