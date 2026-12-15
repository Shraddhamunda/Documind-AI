from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_pages_into_chunks(pages: list[dict]):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", " ", ""]
    )

    texts = [page["content"] for page in pages]

    metadatas = [
        {"page_number": page["page_number"]}
        for page in pages
    ]

    documents = text_splitter.create_documents(
        texts,
        metadatas=metadatas
    )

    return [
        {
            "content": doc.page_content,
            "page_number": doc.metadata["page_number"]
        }
        for doc in documents
    ]
