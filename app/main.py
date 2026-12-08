import logging
import re

import httpx

from fastapi import FastAPI, HTTPException

from app.github_client import get_public_gists

logger = logging.getLogger(__name__)


app = FastAPI(
    title="GitHub Gists API",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
    )

USERNAME_PATTERN = re.compile(
    r"[a-zA-Z0-9]+(?:-[a-zA-Z0-9]+)*"
)

@app.get("/_health")
def health_check():
    return {"status": "ok"} 


@app.get("/{username}")
def list_gists(username: str):
    
    if ( len(username) > 39 
    or not USERNAME_PATTERN.fullmatch(username)
    ):
        raise HTTPException(
            status_code=400, 
            detail="Invalid GitHub username"
        )

    try:
        gists = get_public_gists(username)
        return gists

    except httpx.TimeoutException:
        
        logger.warning("GitHub API request timed out")
        
        raise HTTPException(
            status_code=504, 
            detail="GitHub API request timed out"
        )
    except httpx.HTTPStatusError as exc:
        
        status = exc.response.status_code

        if status == 404:
            raise HTTPException(
                status_code=404, 
                detail="GitHub user not found"
            )

        if status == 429 or (
            status == 403
            and (
                exc.response.headers.get(
                    "X-RateLimit-Remaining"
                ) == "0"
                or "Retry-After" in exc.response.headers
            )
        ):
            raise HTTPException(
                status_code=503,
                detail="GitHub API rate limit exceeded",
            )  

        logger.warning(
            "GitHub API returned status %s", status
        )

        raise HTTPException(
            status_code=502,
            detail="GitHub API request failed",
        )    
    
    except httpx.RequestError:
        logger.warning("Unable to connect to GitHub API")

        raise HTTPException(
            status_code=502,
            detail="Unable to connect to GitHub API",
        )

    except ValueError:
        logger.warning("Invalid response from GitHub API")

        raise HTTPException(
            status_code=502,
            detail="Invalid response from GitHub API",
        )

    