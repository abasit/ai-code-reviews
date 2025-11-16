import os
import hmac
import hashlib

from dotenv import load_dotenv
from fastapi import FastAPI, Request, Header, HTTPException

from app.github import get_pull_request_files, get_file_contents
from app.context_generator import PythonContextGenerator

load_dotenv()

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "AI Code Reviews API"}


@app.get("/test-review")
async def test_review(repo: str, pull_number: int, installation_id: int):
    """
    Test endpoint: http://localhost:8000/test-review?repo=matiasb/python-unidiff&pull_number=123&installation_id=91894962
    """

    ### Ingestion and Preprocessing

    # Fetch list of files changed in PR
    all_files = await get_pull_request_files(repo, pull_number, installation_id)
    if not all_files:
        return {"status": "error", "message": "Something went wrong!"}

    eligible_files = []
    ctx_generator = PythonContextGenerator()
    for file in all_files:
        if ctx_generator.is_file_eligible(file):
            file['contents'] = await get_file_contents(file['raw_url'], installation_id)
            file['context'] = ctx_generator.generate_context(file)

            eligible_files.append(file)

    res = eligible_files

    # Comment Generation
    # pr_comments =

    # Post-Processing and Quality Filtering

    # # Comment Delivery
    # res = await post_pull_request_comments(repo, pull_number, pr_comments, installation_id)

    return res


@app.post("/webhook")
async def webhook(
    request: Request,
    x_hub_signature_256: str = Header(None),
    x_github_event: str = Header(None),
    x_github_delivery: str = Header(None),
):
    # 1. Read raw body (bytes)
    body = await request.body()

    # 2. Verify signature
    if not x_hub_signature_256:
        HTTPException(status_code=403, detail="x-hub-signature-256 header is missing!")

    webhook_secret = os.getenv("GITHUB_WEBHOOK_SECRET")
    hash_object = hmac.new(
        webhook_secret.encode('utf-8'),
        msg=body,
        digestmod=hashlib.sha256
    )
    expected_signature = "sha256=" + hash_object.hexdigest()

    if not hmac.compare_digest(expected_signature, x_hub_signature_256):
        raise HTTPException(status_code=403, detail="Request signatures didn't match!")

    # 3. Parse JSON and print info
    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON")

    # x_github_event should be pull_request
    # x_github_delivery is the globally unique identifier for the event (e.g., 25c17170-bb8e-11f0-9f93-30e49ed03425)

    action = payload["action"]
    installation_id = payload["installation"]["id"]
    pull_number = payload["pull_request"]["number"]

    # Start worker to generate comments here

    # 4. Always return 200
    return {"status": "ok"}
