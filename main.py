"""FastAPI application for RuneSmith."""

from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from quest_generator import SUPPORTED_THEMES, generate_quest
from schemas import QuestRequest


app = FastAPI(
    title="RuneSmith - Fantasy Quest Generator",
    description="Generate fantasy quests offline and retrieve recent results.",
    version="1.0.0",
)

# The list is intentionally process-local, as required by the project.
generated_quests: list[dict[str, Any]] = []


def _validation_message(error: RequestValidationError) -> str:
    """Convert Pydantic validation details into a friendly HTTP 400 message."""
    errors = error.errors()
    locations = {str(item["loc"][-1]) for item in errors if item.get("loc")}

    if locations == {"theme", "difficulty"}:
        return "Both theme and difficulty are required."
    if "theme" in locations and "difficulty" in locations:
        return "Both theme and difficulty are required."
    if "theme" in locations:
        theme_errors = [item for item in errors if item["loc"][-1] == "theme"]
        if any(item.get("input") == "" for item in theme_errors):
            return "Theme is required."
        if any(item["type"] in {"literal_error", "enum"} for item in theme_errors):
            supported = ", ".join(SUPPORTED_THEMES)
            return f"Unsupported theme. Supported themes are: {supported}."
        return "Theme is required."
    if "difficulty" in locations:
        difficulty_errors = [
            item for item in errors if item["loc"][-1] == "difficulty"
        ]
        if any(item.get("input") == "" for item in difficulty_errors):
            return "Difficulty is required."
        if any(
            item["type"]
            in {
                "int_type",
                "int_parsing",
                "greater_than_equal",
                "less_than_equal",
            }
            for item in difficulty_errors
        ):
            return "Difficulty must be an integer from 1 to 5."
        return "Difficulty is required."

    return "Invalid request. Theme and difficulty are required."


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Return HTTP 400 for invalid input instead of FastAPI's default 422."""
    del request
    return JSONResponse(status_code=400, content={"detail": _validation_message(exc)})


@app.post("/generate-quest")
async def generate_quest_endpoint(request: QuestRequest) -> dict[str, Any]:
    """Generate and store a quest."""
    quest = generate_quest(request.theme, request.difficulty)
    result = {
        "theme": request.theme,
        "difficulty": request.difficulty,
        "quest": quest,
    }
    generated_quests.insert(0, result)
    return result


@app.get("/last-quests")
async def last_quests() -> list[dict[str, Any]]:
    """Return up to five generated quests, newest first."""
    return generated_quests[:5]


@app.get("/")
async def health_check() -> dict[str, str]:
    """Confirm that the API is running."""
    return {"message": "RuneSmith API is running."}


app.mount("/static", StaticFiles(directory="static"), name="static")
