"""Packaged FastAPI checkpoint: no external API, database or model."""
import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from app.assistant import answer_question, load_document

LAB=Path(__file__).resolve().parents[1]
DOCUMENT=Path(os.environ.get("DOCUMENT_PATH", str(LAB/"fixtures/knowledge.txt")))
VERSION=(LAB/"app/version.txt").read_text().strip()
app=FastAPI(title="D02 document assistant",version=VERSION)

class Question(BaseModel):
    question: str = Field(min_length=1,max_length=1000)

def facts():
    try:
        return load_document(DOCUMENT)
    except OSError as error:
        raise HTTPException(503,"Knowledge document is unavailable") from error

@app.get("/health")
def health():
    return {"status":"healthy","version":VERSION}

@app.get("/documents")
def documents():
    rows=facts()
    return {"total":len(rows),"facts":rows}

@app.post("/ask")
def ask(question:Question):
    return {"question":question.question,"answer":answer_question(question.question,facts()),"source":DOCUMENT.name}
