from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.user import UserCreate
from app.repositories.user_repo import UserRepository

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


@router.post(
    "",
    summary="Register a new user",
    description=(
        "Creates a new user account. "
        "**Save the `id` from the response** — you will need it as `user_id` "
        "in all conversation and message requests."
    ),
    responses={
        200: {
            "description": "User created successfully",
            "content": {
                "application/json": {
                    "example": {
                        "id": 1,
                        "username": "john_doe",
                        "email": "john@example.com"
                    }
                }
            }
        }
    }
)
def create_user(
    request: UserCreate,
    db: Session = Depends(get_db)
):
    existing = db.query(__import__('app.models.user', fromlist=['User']).User)\
        .filter_by(username=request.username).first()
    if existing:
        raise HTTPException(status_code=409, detail="Username already taken")

    user = UserRepository.create(
        db,
        request.username,
        request.email,
        request.password
    )

    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "_note": f"Save your user_id = {user.id}. Use it in all future requests."
    }


@router.get(
    "",
    summary="List all users",
    description="Returns a list of all registered users with their IDs."
)
def get_users(
    db: Session = Depends(get_db)
):
    users = UserRepository.get_all(db)
    return users


@router.delete(
    "/{user_id}",
    summary="Delete a user",
    description="Deletes a user by their numeric user_id."
)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db)
):
    UserRepository.delete(db, user_id)
    return {"message": "User deleted"}
