from pydantic import BaseModel, Field
from typing import Literal


PROVIDER_OPTIONS = Literal["openrouter", "huggingface", "azure", "ollama"]


class CreateConversationRequest(BaseModel):

    user_id: int = Field(
        ...,
        gt=0,
        description="Your user ID — returned from POST /users when you registered",
        examples=[1]
    )

    first_message: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="The first message to start the conversation with",
        examples=["Hello! Can you help me summarize a document?"]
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

    model_config = {
        "json_schema_extra": {
            "example": {
                "user_id": 1,
                "first_message": "Hello! Can you help me summarize a document?",
                "provider": "openrouter"
            }
        }
    }


class ConversationResponse(BaseModel):

    id: int

    title: str
