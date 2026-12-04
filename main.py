import os
from typing import Any, Dict, Optional

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="HyperOS Smali Patcher API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "").strip()
GITHUB_REPO = os.getenv("GITHUB_REPO", "zChiip/hyperos-smali-patcher").strip()
WORKFLOW_FILE = os.getenv("WORKFLOW_FILE", "patch-rom-jars.yml").strip()
GITHUB_REF = os.getenv("GITHUB_REF", "main").strip()


class DispatchRequest(BaseModel):
    ref: Optional[str] = None
    inputs: Dict[str, Any] = {}


@app.get("/")
def root():
    return {
        "status": "ok",
        "repo_configured": bool(GITHUB_REPO),
        "token_configured": bool(GITHUB_TOKEN),
    }


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/dispatch")
async def dispatch_workflow(payload: DispatchRequest):
    if not GITHUB_TOKEN:
        raise HTTPException(
            status_code=500,
            detail="GITHUB_TOKEN não configurado nas variáveis de ambiente do Render.",
        )

    url = (
        f"https://api.github.com/repos/{GITHUB_REPO}/actions/workflows/"
        f"{WORKFLOW_FILE}/dispatches"
    )
    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    body = {
        "ref": payload.ref or GITHUB_REF,
        "inputs": payload.inputs,
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(url, headers=headers, json=body)

    if resp.status_code not in (200, 201, 204):
        raise HTTPException(
            status_code=resp.status_code,
            detail=f"Falha ao disparar workflow no GitHub: {resp.text}",
        )

    return {
        "ok": True,
        "message": "Workflow disparado com sucesso.",
        "repo": GITHUB_REPO,
        "workflow": WORKFLOW_FILE,
    }
