from langchain_openai import ChatOpenAI

from app.services.vector_store import get_vector_store


def ask_question(question: str):

    # 1. Load the configured vector database
    vector_store = get_vector_store()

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

    # 4. Build context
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

    # 5. Generate answer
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
6. If the question asks for an overview, summarize the main themes.
7. Do not claim to have reviewed the entire document when only
   retrieved sections are available.

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}

ANSWER:
"""

    response = llm.invoke(prompt)

    # 6. Return answer and sources
    sources = [
        {
            "page": doc.metadata.get("page"),
            "source": doc.metadata.get("source")
        }
        for doc in retrieved_docs
    ]

    return {
        "answer": response.content,
        "sources": sources
    }