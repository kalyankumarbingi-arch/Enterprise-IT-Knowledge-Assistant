
from sentence_transformers import SentenceTransformer
from text_splitter import split_documents


def generate_embeddings():

    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    print("Embedding model loaded successfully!")

    chunks = split_documents()

    texts = [chunk.page_content for chunk in chunks]

    embeddings = model.encode(
        texts,
        show_progress_bar=True
    )

    print("\nTotal chunks:", len(chunks))
    print("Embeddings generated:", len(embeddings))
    print("Vector dimensions:", embeddings.shape[1])

    return embeddings


if __name__ == "__main__":
    generate_embeddings()

