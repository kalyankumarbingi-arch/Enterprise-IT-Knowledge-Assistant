
from langchain_text_splitters import RecursiveCharacterTextSplitter
from document_loader import load_documents


def split_documents():

    documents = load_documents()

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = text_splitter.split_documents(documents)

    print("\nTotal documents loaded:", len(documents))
    print("Total chunks created:", len(chunks))

    if chunks:
        print("\nFirst Chunk:")
        print(chunks[0].page_content)

    return chunks


if __name__ == "__main__":
    split_documents()
