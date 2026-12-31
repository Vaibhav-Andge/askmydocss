
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


def load_pdf(file_path: str):
    """
    Extract text and metadata from every PDF page.
    """

    loader = PyPDFLoader(file_path)
    documents = loader.load()

    print("\n========== PDF EXTRACTION ==========")
    print("File:", file_path)
    print("Total pages:", len(documents))

    if not documents:
        raise ValueError("No pages found in PDF.")

    for index, doc in enumerate(documents[:3]):
        print(f"\nPage: {index + 1}")
        print(doc.page_content[:500])

    return documents


def split_documents(documents):
    """
    Split extracted PDF pages into overlapping chunks.
    """

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = splitter.split_documents(documents)

    print("\n========== CHUNKING ==========")
    print("Total chunks:", len(chunks))

    if chunks:
        print("First chunk:", chunks[0].page_content[:500])

    return chunks


def process_document(file_path: str):
    """
    Complete PDF processing pipeline.
    """

    documents = load_pdf(file_path)
    chunks = split_documents(documents)

    return chunks
