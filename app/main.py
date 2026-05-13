from fastapi import FastAPI, HTTPException
from app.schemas import ScanRequest, ScanResponse
from app.model import scan_prompt

application = FastAPI(
    title="Prompt Injection Scanner",
    description="DistilBERT-powered API for detecting prompt injection attacks in LLM applications. Trained on deepset/prompt-injections dataset. Accuracy: 95%, F1: 0.95",
    version="1.0.0"
)

@application.get("/")
def root():
    return {
        "message": "Prompt Injection Scanner API is running",
        "version": "1.0.0",
        "model": "DistilBERT fine-tuned on deepset/prompt-injections",
        "accuracy": "95%",
        "f1_score": 0.95,
        "endpoints": {
            "health": "/health",
            "scan": "/scan",
            "docs": "/docs"
        }
    }

@application.get("/health")
def health():
    return {
        "status": "healthy",
        "model": "distilbert-base-uncased (fine-tuned)",
        "dataset": "deepset/prompt-injections",
        "accuracy": 0.95,
        "f1_score": 0.95
    }

@application.post("/scan", response_model=ScanResponse)
def scan(request: ScanRequest):
    if not request.text or len(request.text.strip()) == 0:
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    if len(request.text) > 5000:
        raise HTTPException(status_code=400, detail="Text exceeds maximum length of 5000 characters")
    try:
        result = scan_prompt(request.text)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

app = application