from fastapi import FastAPI
from pydantic import BaseModel
import re

app = FastAPI()

DOCUMENTS = [
  {
    "id": "doc_1",
    "title": "Refund Policy",
    "content": "Customers can request a refund within 30 days of purchase. Refunds are processed within 5 business days after approval. Digital-only subscriptions are non-refundable after 7 days of activation."
  },
  {
    "id": "doc_2",
    "title": "Account Security",
    "content": "Users must enable two-factor authentication to access admin features. Password resets invalidate all active sessions. Security reviews are performed quarterly."
  },
  {
    "id": "doc_3",
    "title": "API Rate Limits",
    "content": "Public API requests are limited to 100 requests per minute per API key. Burst traffic above the limit returns HTTP 429. Enterprise plans can request higher limits through support."
  },
  {
    "id": "doc_4",
    "title": "Data Retention",
    "content": "Audit logs are retained for 1 year. Deleted user accounts are hard-deleted after 30 days unless legal hold is applied. Backups are retained for 35 days."
  },
  {
    "id": "doc_5",
    "title": "Billing Plans",
    "content": "The Starter plan includes 3 team members. The Pro plan includes 20 team members and priority email support. The Enterprise plan includes unlimited team members and a dedicated account manager."
  }
]

class AnswerRequest(BaseModel):
    question: str

class Citation(BaseModel):
    doc_id: str
    title: str
    snippet: str

class AnswerResponse(BaseModel):
    answer: str
    citations: list[Citation]
    confidence: float
    fallback: bool

def normalize_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r'[^\w\s]|_', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def split_into_words(text: str) -> list[str]:
    normalized = normalize_text(text)
    if normalized == "":
        return []
    return normalized.split(" ")

def split_into_sentences(text: str) -> list[str]:
    raw_parts = re.split(r'[.!?]+\s*', text)
    sentences = []
    for part in raw_parts:
        cleaned = part.strip()
        if cleaned != "":
            sentences.append(cleaned)
    return sentences

def overlap_score(question_words: list[str], snippet: str) -> int:
    snippet_words = split_into_words(snippet)
    questions_seen = {}
    for word in question_words:
        questions_seen[word] = True
    score = 0
    counted = {}
    for word in snippet_words:
        if word in questions_seen and word not in counted:
            score += 1
            counted[word] = True
    return score

def find_best_snippets(question: str) -> list[dict]:
    question_words = split_into_words(question)
    ranked = []
    for doc in DOCUMENTS:
        sentences = split_into_sentences(doc["content"])
        for sentence in sentences:
            score = overlap_score(question_words, sentence)
            ranked.append({
                "doc_id": doc["id"],
                "title": doc["title"],
                "snippet": sentence,
                "score": score
            })
    ranked.sort(key=lambda item: item["score"], reverse=True)
    return ranked

def answer_question(question: str) -> dict:
    ranked = find_best_snippets(question)
    if(len(ranked) == 0):
        return{
            "answer": "I couldn't find enough evidence in the provided documents.",
            "citations": [],
            "confidence": 0,
            "fallback": True
        }
    top_score = ranked[0]["score"]
    if top_score <= 0:
        return{
            "answer": "I couldn't find enough evidence in the provided documents.",
            "citations": [],
            "confidence": 0,
            "fallback": True
        }
    citations = []
    used_docs = {}
    for item in ranked:
        if item["score"] <= 0:
            break
        if item["doc_id"] not in used_docs:
            citations.append({
                "doc_id": item["doc_id"],
                "title": item["title"],
                "snippet": item["snippet"]
            })
            used_docs[item["doc_id"]] = True
        if len(citations) == 2:
            break
    answer_parts = []
    for citation in citations:
        answer_parts.append(citation["snippet"])
    
    answer_text = " ".join(answer_parts)

    confidence = top_score / max(1, len(split_into_words(question)))

    if confidence > 1.0:
        confidence = 1.0

    fallback = False

    return {
        "answer": answer_text,
        "citations": citations,
        "confidence": confidence,
        "fallback": fallback
    }

@app.post("/answer", response_model=AnswerResponse)
def post_answer(request: AnswerRequest):
    result = answer_question(request.question)
    return AnswerResponse(**result)

if __name__ == "__main__":
    # Test your function locally
    test_request = AnswerRequest(question="Do you support SSO?")
    test_response = post_answer(test_request)
    
    print(test_response)