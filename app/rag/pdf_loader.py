from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import (
    CharacterTextSplitter,
    RecursiveCharacterTextSplitter
)
from langchain_core.documents import Document


def _build_hybrid_splitter():
    return RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=200,
        separators=["\n\n", "\n", " ", ""]
    )


def _build_paragraph_splitter():
    return CharacterTextSplitter(
        chunk_size=1200,
        chunk_overlap=250,
        separators=["\n\n", "\n"]
    )


def load_and_split_pdf(file_path: str, chunk_strategy: str = "hybrid"):

    loader = PyPDFLoader(file_path)
    documents = loader.load()

    if chunk_strategy == "hybrid":
        splitter = _build_hybrid_splitter()
    else:
        splitter = _build_paragraph_splitter()

    split_docs = splitter.split_documents(documents)

    enhanced_docs = []
    for index, doc in enumerate(split_docs):
        metadata = {**(doc.metadata or {})}
        metadata["source"] = metadata.get("source", file_path)
        metadata["chunk_id"] = index
        enhanced_docs.append(
            Document(
                page_content=doc.page_content,
                metadata=metadata
            )
        )

    return enhanced_docs