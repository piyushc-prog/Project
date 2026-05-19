MAX_CONTEXT_TOKENS = 4000


def build_messages(history, user_message, rag_context=""):

    messages = [
        {
            "role": "system",
            "content": "You are a helpful AI assistant. Answer questions based on the provided document context when available."
        }
    ]

    if rag_context:
        messages.append(
            {
                "role": "system",
                "content": f"The user has uploaded a document. Use the following extracted content to answer their question:\n\n{rag_context}"
            }
        )

    for msg in history[-10:]:
        messages.append(
            {
                "role": msg.role,
                "content": msg.content
            }
        )

    messages.append(
        {
            "role": "user",
            "content": user_message
        }
    )

    return messages