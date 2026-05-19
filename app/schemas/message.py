from pydantic import BaseModel, Field
from datetime import datetime
from typing import Literal


PROVIDER_OPTIONS = Literal["openrouter", "huggingface", "azure", "ollama"]


class MessageResponse(BaseModel):

    id: int

    role: str

    content: str

    provider: str

    prompt_tokens: int

    completion_tokens: int

    created_at: datetime

    class Config:
        from_attributes = True


class ContinueMessageRequest(BaseModel):

    user_id: int = Field(
        ...,
        gt=0,
        description="Your user ID — must match the owner of this conversation",
        examples=[1]
    )

    provider: PROVIDER_OPTIONS = Field(
        ...,
        description="LLM provider to use. Options: openrouter, huggingface, azure, ollama",
        examples=["openrouter"]
    )

    metadata_filters: dict[str, str] | None = Field(
        default=None,
        description=(
            "Optional metadata filters for RAG retrieval. "
            "Example: {'source': 'uploads/15/mydoc.pdf'}"
        )
    )

    message: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Your message to continue the conversation",
        examples=["Can you explain that in simpler terms?"]
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "user_id": 1,
                "provider": "openrouter",
                "message": "Can you explain that in simpler terms?"
            }
        }
    }


class UpdateMessageRequest(BaseModel):

    user_id: int = Field(
        ...,
        gt=0,
        description="Your user ID — must be the owner of the conversation",
        examples=[1]
    )

    conversation_id: int = Field(
        ...,
        gt=0,
        description="The conversation this message belongs to",
        examples=[5]
    )

    content: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="The updated content for this message",
        examples=["What is machine learning?"]
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "user_id": 1,
                "conversation_id": 5,
                "content": "What is machine learning?"
            }
        }
    }
