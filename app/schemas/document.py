from pydantic import BaseModel, Field
from datetime import datetime
from typing import Literal


PROVIDER_OPTIONS = Literal["openrouter", "huggingface", "azure", "ollama"]


class DocumentResponse(BaseModel):

    id: int

    file_name: str

    created_at: datetime

    class Config:
        from_attributes = True


class DocumentChatRequest(BaseModel):

    user_id: int = Field(
        ...,
        gt=0,
        description="Your user ID — must be the owner of the conversation",
        examples=[1]
    )

    conversation_id: int = Field(
        ...,
        gt=0,
        description="The conversation ID where the PDF was uploaded",
        examples=[3]
    )

    provider: PROVIDER_OPTIONS = Field(
        ...,
        description="LLM provider to use. Options: openrouter, huggingface, azure, ollama",
        examples=["openrouter"]
    )

    metadata_filters: dict[str, str] | None = Field(
        default=None,
        description=(
            "Optional metadata filters for retrieval. "
            "Example: {'source': 'uploads/15/mydoc.pdf'}"
        )
    )

    message: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Your question about the uploaded PDF",
        examples=["What are the key points in this document?"]
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "user_id": 1,
                "conversation_id": 3,
                "provider": "openrouter",
                "message": "What are the key points in this document?"
            }
        }
    }
