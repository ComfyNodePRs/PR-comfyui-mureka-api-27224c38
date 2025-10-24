""" Pydantic models for Mureka API responses """

from typing import List

from pydantic import BaseModel, Field, field_validator


class GenerationChoice(BaseModel):
    """ Individual generation choice from Mureka API """
    url: str = Field(..., description="URL to the generated audio file")
    flac_url: str = Field(..., description="URL to the FLAC version of the audio file")
    duration: int = Field(..., gt=0, description="Duration in milliseconds")
    id: str = Field(..., min_length=1, description="Unique identifier for this choice")

    @field_validator('url', 'flac_url')
    @classmethod
    def validate_urls(cls, v: str) -> str:
        """ Validate that URLs are properly formatted """
        if not v.startswith(('http://', 'https://')):
            raise ValueError('URL must start with http:// or https://')
        return v


class GenerationResult(BaseModel):
    """ Complete generation result from Mureka API """
    id: str = Field(..., min_length=1, description="Unique identifier for this generation")
    created_at: int = Field(..., gt=0, description="Unix timestamp when generation was created")
    finished_at: int = Field(..., gt=0, description="Unix timestamp when generation finished")
    model: str = Field(..., min_length=1, description="Model used for generation")
    status: str = Field(..., description="Status of the generation")
    choices: List[GenerationChoice] = Field(..., min_length=1, description="List of generated choices")
    trace_id: str = Field(..., min_length=1, description="Trace ID for debugging")

    @field_validator('finished_at')
    @classmethod
    def validate_finished_after_created(cls, v: int, info) -> int:
        """ Validate that finished_at is after created_at """
        if info.data and 'created_at' in info.data and v < info.data['created_at']:
            raise ValueError('finished_at must be after created_at')
        return v

    @field_validator('status')
    @classmethod
    def validate_status(cls, v: str) -> str:
        """ Validate status is one of expected values """
        valid_statuses = {'succeeded', 'failed', 'timeouted', 'cancelled', 'processing'}
        if v.lower() not in valid_statuses:
            raise ValueError(f'Status must be one of: {", ".join(valid_statuses)}')
        return v.lower()


__all__ = [
    "GenerationChoice",
    "GenerationResult",
]
