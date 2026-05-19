from fastapi import APIRouter, Depends, HTTPException
from app.schemas.message import ContinueMessageRequest
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.conversation import CreateConversationRequest
from app.repositories.conversation_repo import ConversationRepository
from app.repositories.message_repo import MessageRepository
from app.services.chat_service import ChatService

router = APIRouter(prefix="/conversations")


@router.post(
    "",
    summary="Start a new conversation",
    description=(
        "Creates a new conversation and sends your first message. "
        "`user_id` is the `id` you received when you registered via POST /users. "
        "**Save the `conversation_id` from the response** to continue the chat."
    ),
    responses={
        200: {
            "content": {
                "application/json": {
                    "example": {
                        "conversation_id": 5,
                        "response": "Hello! I'd be happy to help you summarize a document."
                    }
                }
            }
        }
    }
)
def create_conversation(
    request: CreateConversationRequest,
    db: Session = Depends(get_db)
):
    conversation = ConversationRepository.create(
        db,
        request.user_id,
        request.first_message[:50]
    )

    result = ChatService.chat(
        db,
        conversation.id,
        request.provider,
        request.first_message,
        metadata_filters=request.metadata_filters
    )

    return {
        "conversation_id": conversation.id,
        "response": result["content"]
    }


@router.get(
    "",
    summary="List conversations for a user",
    description=(
        "Returns all conversations belonging to the given `user_id`. "
        "Pass your `user_id` as a query parameter, e.g. `/conversations?user_id=1`"
    )
)
def list_conversations(
    user_id: int,
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    conversations = ConversationRepository.get_user_conversations(
        db, user_id, skip, limit
    )
    return conversations


@router.get(
    "/{conversation_id}",
    summary="Get conversation with all messages",
    description="Returns a conversation and its full message history."
)
def get_conversation(
    conversation_id: int,
    db: Session = Depends(get_db)
):
    conversation = ConversationRepository.get_by_id(db, conversation_id)

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    messages = MessageRepository.get_messages(db, conversation_id)

    return {
        "conversation_id": conversation.id,
        "messages": messages
    }


@router.put(
    "/{conversation_id}/messages",
    summary="Continue a conversation (send next message)",
    description=(
        "Sends a new message in an existing conversation. "
        "`user_id` must match the owner of this conversation — "
        "use the same `user_id` you got when registering."
    )
)
def continue_chat(
    conversation_id: int,
    request: ContinueMessageRequest,
    db: Session = Depends(get_db)
):
    conversation = ConversationRepository.get_by_id(db, conversation_id)

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    if conversation.user_id != request.user_id:
        raise HTTPException(
            status_code=403,
            detail="User is not allowed to access this conversation"
        )

    result = ChatService.chat(
        db,
        conversation_id,
        request.provider,
        request.message,
        metadata_filters=request.metadata_filters
    )

    return {"response": result["content"]}


@router.delete(
    "/{conversation_id}",
    summary="Delete a conversation",
    description="Permanently deletes a conversation and all its messages."
)
def delete_conversation(
    conversation_id: int,
    db: Session = Depends(get_db)
):
    conversation = ConversationRepository.get_by_id(db, conversation_id)

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    ConversationRepository.delete(db, conversation)

    return {"message": "Conversation deleted"}
