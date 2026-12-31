
from pathlib import Path

from langchain_chroma import Chroma
from langchain_openai import ChatOpenAI

from app.services.embedding_service import get_embedding_model


DB_PATH = str(
    Path(__file__).resolve().parents[2] / "chroma_db"
)

COLLECTION_NAME = "documents"


def ask_question(question: str):

    # 1. Load the existing vector database
    embeddings = get_embedding_model()

    vector_store = Chroma(
        persist_directory=DB_PATH,
        embedding_function=embeddings,
        collection_name=COLLECTION_NAME
    )

    # 2. Check whether documents exist
    document_count = vector_store._collection.count()

    print("Documents in vector database:", document_count)

    if document_count == 0:
        raise ValueError(
            "No indexed documents found. Upload a PDF first."
        )

    # 3. Retrieve relevant document chunks
    retriever = vector_store.as_retriever(
        search_kwargs={"k": 5}
    )

    retrieved_docs = retriever.invoke(question)

    print("Retrieved chunks:", len(retrieved_docs))

    if not retrieved_docs:
        return {
            "answer": "I could not find relevant information in the uploaded documents.",
            "sources": []
        }

    # 4. Build context from retrieved document content
    context_parts = []

    for index, doc in enumerate(retrieved_docs, start=1):
        page = doc.metadata.get("page", "Unknown")
        source = doc.metadata.get("source", "Unknown")

        context_parts.append(
            f"""
Document chunk: {index}
Source: {source}
Page: {page}

Content:
{doc.page_content}
"""
        )

    context = "\n\n".join(context_parts)

    print("Retrieved context length:", len(context))

    # 5. Generate an actual answer using the LLM
    llm = ChatOpenAI(
        model="gpt-4.1-mini",
        temperature=0
    )

    prompt = f"""
You are AskMyDocs, an intelligent PDF document assistant.

Answer the user's question using the document context provided below.

Rules:
1. Base factual claims on the retrieved document content.
2. Do not invent information or make unsupported assumptions.
3. If the answer is not available in the context, clearly state that.
4. Explain the answer clearly and naturally.
5. Include relevant details when available.
6. If the question asks for an overview, summarize the main themes
   and important information found in the retrieved content.
7. Do not claim to have reviewed the entire document when only
   retrieved sections are available.

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}

ANSWER:
"""

    response = llm.invoke(prompt)

    answer = response.content

    # 6. Return actual generated answer and source metadata
    sources = []

    for doc in retrieved_docs:
        sources.append({
            "page": doc.metadata.get("page"),
            "source": doc.metadata.get("source")
        })

    return {
        "answer": answer,
        "sources": sources
    }
