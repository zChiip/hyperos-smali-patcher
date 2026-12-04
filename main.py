import os
import time
from typing import List

import httpx
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="HyperOS Smali Patcher Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")
OWNER = "zChiip"
REPO = "hyperos-smali-patcher"
WORKFLOW_FILE = "patch-rom-jars.yml"


@app.get("/")
def root():
    return {"status": "ok", "service": "hyperos-smali-patcher"}


@app.post("/dispatch-upload")
async def dispatch_upload(
    patch_mode: str = Form("dsv16"),
    android_version: str = Form("17"),
    java_heap: str = Form("2048m"),
    ref: str = Form("main"),
    files: List[UploadFile] = File(...),
):
    if not GITHUB_TOKEN:
        raise HTTPException(status_code=500, detail="GITHUB_TOKEN não configurado no ambiente.")
    if not files:
        raise HTTPException(status_code=400, detail="Nenhum arquivo enviado.")

    tag = f"tmp-upload-{int(time.time())}"

    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }

    async with httpx.AsyncClient(timeout=120.0) as client:
        rel_resp = await client.post(
            f"https://api.github.com/repos/{OWNER}/{REPO}/releases",
            headers=headers,
            json={
                "tag_name": tag,
                "name": tag,
                "target_commitish": ref,
                "draft": False,
                "prerelease": True,
            },
        )
        if rel_resp.status_code not in (200, 201):
            raise HTTPException(
                status_code=rel_resp.status_code,
                detail=f"Falha ao criar release temporária: {rel_resp.text}",
            )

        rel_data = rel_resp.json()
        upload_url = rel_data["upload_url"].split("{", 1)[0]

        for f in files:
            content = await f.read()
            up_resp = await client.post(
                f"{upload_url}?name={f.filename}",
                headers={
                    **headers,
                    "Content-Type": "application/octet-stream",
                },
                content=content,
            )
            if up_resp.status_code not in (200, 201):
                raise HTTPException(
                    status_code=up_resp.status_code,
                    detail=f"Falha ao anexar {f.filename}: {up_resp.text}",
                )

        disp_resp = await client.post(
            f"https://api.github.com/repos/{OWNER}/{REPO}/actions/workflows/{WORKFLOW_FILE}/dispatches",
            headers=headers,
            json={
                "ref": ref,
                "inputs": {
                    "patch_mode": patch_mode,
                    "android_version": android_version,
                    "input_tag": tag,
                    "java_heap": java_heap,
                },
            },
        )
        if disp_resp.status_code not in (200, 201, 204):
            raise HTTPException(
                status_code=disp_resp.status_code,
                detail=f"Falha ao disparar workflow: {disp_resp.text}",
            )

    return {
        "ok": True,
        "message": "Arquivos enviados e workflow disparado com sucesso.",
        "tag": tag,
        "patch_mode": patch_mode,
        "android_version": android_version,
    }
