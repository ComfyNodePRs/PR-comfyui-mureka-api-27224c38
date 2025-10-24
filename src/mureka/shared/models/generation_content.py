""" Generation content model for saved files """

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class GenerationContent(BaseModel):
    """ Represents a piece of generated content that was saved to disk """

    filename: str = Field(description="The filename of the saved content")
    subfolder: str = Field(description="The subfolder path relative to ComfyUI output directory")
    type: Literal["output"] = Field(default="output", description="The type of content")

    @classmethod
    def serialize_list(cls, results: list["GenerationContent"]) -> list[dict[str, str]]:
        """ Convert a list of GenerationContent objects to dictionaries for JSON serialization """
        return [r.model_dump() for r in results]


__all__ = [
    "GenerationContent",
]
