from openai import AzureOpenAI

from app.core.config import settings

from app.llm.base import BaseLLM


class AzureProvider(BaseLLM):

    def __init__(self):

        self.client = AzureOpenAI(
            api_key=settings.AZURE_OPENAI_API_KEY,
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINTENDPOINT,
            api_version="2024-02-01"
        )

    def generate(self, messages):

        response = self.client.chat.completions.create(
            model=settings.AZURE_DEPLOYMENT,
            messages=messages
        )

        return {
            "content": response.choices[0].message.content,
            "prompt_tokens": response.usage.prompt_tokens,
            "completion_tokens": response.usage.completion_tokens
        }