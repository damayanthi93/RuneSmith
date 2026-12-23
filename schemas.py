"""Request schemas and validation helpers for the RuneSmith API."""

from typing import Annotated, Literal

from pydantic import BaseModel, Field, StrictInt


Theme = Literal["forest", "heist", "dragon", "dungeon", "mystery"]


class QuestRequest(BaseModel):
    """Validated input for generating a quest."""

    theme: Theme
    difficulty: Annotated[StrictInt, Field(ge=1, le=5)]

