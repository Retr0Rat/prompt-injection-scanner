from pydantic import BaseModel
from typing import Literal

class ScanRequest(BaseModel):
    text: str

class ScanResponse(BaseModel):
    text: str
    is_injection: bool
    label: Literal["SAFE", "INJECTION"]
    confidence: float
    risk_level: Literal["LOW", "MEDIUM", "HIGH"]
    message: str