
import os

from langchain_openai import OpenAIEmbeddings


def get_embedding_model():
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError("OPENAI_API_KEY is missing.")

    print("Initializing OpenAI embeddings...")

    embeddings = OpenAIEmbeddings(
        model="text-embedding-3-small",
        api_key=api_key
    )

    print("Embedding model initialized.")

    return embeddings
