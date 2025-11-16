import os
import time
import jwt
import httpx
from typing import Optional, List, Dict


def generate_jwt() -> str:
    """
    Generate a JWT for GitHub App authentication.
    Valid for 10 minutes.
    """
    client_id = os.getenv("GITHUB_CLIENT_ID")
    private_key_path = os.getenv("GITHUB_PRIVATE_KEY_PATH")

    with open(private_key_path, 'r') as key_file:
        signing_key = key_file.read()

    now = int(time.time())
    payload = {
        'iat': now,         # Issued at time
        'exp': now + 600,   # JWT expiration time (10 minutes maximum)
        'iss': client_id       # GitHub App's client ID
    }

    token = jwt.encode(payload, signing_key, algorithm='RS256')
    return token


async def get_access_token(installation_id: int) -> Optional[str]:
    """
    Exchange JWT for an access token.
    """
    jwt_token = generate_jwt()

    url = f"https://api.github.com/app/installations/{installation_id}/access_tokens"
    headers = {
        "Authorization": f"Bearer {jwt_token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(url, headers=headers)

        if response.status_code == 201:
            return response.json()["token"]
        else:
            print(f"Failed to get installation token: {response.status_code}")
            print(response.text)
            return None


async def get_pull_request(repo: str, pull_number: int, installation_id: int) -> Optional[str]:
    """
    Fetch the data for a pull request.
    """
    token = await get_access_token(installation_id)
    if not token:
        return None

    url = f"https://api.github.com/repos/{repo}/pulls/{pull_number}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers)

        if response.status_code == 200:
            return response.json()
        else:
            print(f"Failed to fetch pull request: {response.status_code}")
            print(response.text)
            return None


async def get_pull_request_diff(repo: str, pull_number: int, installation_id: int) -> Optional[str]:
    """
    Fetch the data for a pull request.
    """
    token = await get_access_token(installation_id)
    if not token:
        return None

    url = f"https://api.github.com/repos/{repo}/pulls/{pull_number}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github.diff",
        "X-GitHub-Api-Version": "2022-11-28"
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers)

        if response.status_code == 200:
            return response.text
        else:
            print(f"Failed to fetch pull request: {response.status_code}")
            print(response.text)
            return None


async def get_pull_request_files(repo: str, pull_number: int, installation_id: int) -> Optional[List[Dict]]:
    """
    Fetch the data for a pull request.
    """
    token = await get_access_token(installation_id)
    if not token:
        return None

    url = f"https://api.github.com/repos/{repo}/pulls/{pull_number}/files"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers)

        if response.status_code == 200:
            return response.json()
        else:
            print(f"Failed to fetch pull request: {response.status_code}")
            print(response.text)
            return None


async def get_pull_request_comments(repo: str, pull_number: int, installation_id: int) -> Optional[List[Dict]]:
    token = await get_access_token(installation_id)
    if not token:
        return None

    url = f"https://api.github.com/repos/{repo}/issues/{pull_number}/comments"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers)

        if response.status_code == 200:
            return response.json()
        else:
            print(f"Failed to fetch pull request: {response.status_code}")
            print(response.text)
            return None


async def post_pull_request_comments(repo: str, pull_number: int, comment: str, installation_id: int) -> Optional[bool]:
    token = await get_access_token(installation_id)
    if not token:
        return None

    url = f"https://api.github.com/repos/{repo}/issues/{pull_number}/comments"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }
    body = {
        "body": comment,
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(url, headers=headers, json=body)

        if response.status_code == 201:
            return response.json()
        else:
            print(f"Failed to fetch pull request: {response.status_code}")
            print(response.text)
            return None


async def get_file_contents(file_url: str, installation_id: int) -> Optional[str]:
    """Fetch raw file contents (async)."""
    url = file_url
    print(url)

    token = await get_access_token(installation_id)
    if not token:
        return None

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers, follow_redirects=True)
        if response.status_code == 200:
            return response.text
        else:
            print(f"Failed to fetch pull request: {response.status_code}")
            print(response.text)
            return None
