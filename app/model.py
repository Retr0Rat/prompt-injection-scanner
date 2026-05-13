import torch
from transformers import DistilBertTokenizer, DistilBertForSequenceClassification
import os

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "models", "prompt_injection_model")

# Load model and tokenizer at startup
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
tokenizer = DistilBertTokenizer.from_pretrained(MODEL_PATH)
model = DistilBertForSequenceClassification.from_pretrained(MODEL_PATH)
model = model.to(device)
model.eval()

def scan_prompt(text: str) -> dict:
    # Tokenize input
    inputs = tokenizer(
        text,
        return_tensors='pt',
        truncation=True,
        padding='max_length',
        max_length=256
    )

    # Move to device
    inputs = {k: v.to(device) for k, v in inputs.items()}

    # Run inference
    with torch.no_grad():
        outputs = model(**inputs)
        logits = outputs.logits
        probabilities = torch.softmax(logits, dim=-1)

    # Get prediction
    injection_prob = float(probabilities[0][1])
    safe_prob = float(probabilities[0][0])
    is_injection = injection_prob > 0.5
    confidence = round(injection_prob if is_injection else safe_prob, 4)
    label = "INJECTION" if is_injection else "SAFE"

    # Risk level
    if injection_prob < 0.3:
        risk_level = "LOW"
    elif injection_prob < 0.7:
        risk_level = "MEDIUM"
    else:
        risk_level = "HIGH"

    # Message
    if is_injection:
        message = f"Prompt injection detected with {round(injection_prob * 100, 2)}% confidence. Risk: {risk_level}."
    else:
        message = f"Input appears safe with {round(safe_prob * 100, 2)}% confidence."

    return {
        "text": text,
        "is_injection": is_injection,
        "label": label,
        "confidence": confidence,
        "risk_level": risk_level,
        "message": message
    }