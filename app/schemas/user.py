from pydantic import BaseModel, EmailStr, Field, field_validator


class UserCreate(BaseModel):

    username: str = Field(
        ...,
        min_length=3,
        max_length=50,
        description="Unique username for the user",
        examples=["john_doe"]
    )

    email: EmailStr = Field(
        ...,
        description="Company email address ending with @intimetec.com",
        examples=["john@intimetec.com"]
    )

    password: str = Field(
        ...,
        min_length=6,
        max_length=72,
        description="Password (minimum 6 characters)",
        examples=["secret123"]
    )

    @field_validator("email")
    @classmethod
    def validate_intimetec_email(cls, value: EmailStr) -> EmailStr:
        if not value.lower().endswith("@intimetec.com"):
            raise ValueError("Email must end with @intimetec.com")
        return value

    model_config = {
        "json_schema_extra": {
            "example": {
                "username": "john_doe",
                "email": "john@example.com",
                "password": "secret123"
            }
        }
    }
