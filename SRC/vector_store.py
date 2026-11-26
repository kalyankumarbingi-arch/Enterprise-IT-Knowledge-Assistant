
import faiss
import pickle
import os

from embeddings import generate_embeddings
from text_splitter import split_documents


def create_vector_store():

    # Step 1: Generate embeddings
    embeddings = generate_embeddings()

    # Step 2: Load document chunks
    chunks = split_documents()

    # Step 3: Convert embeddings into float32
    embeddings = embeddings.astype("float32")

    # Step 4: Create FAISS index
    dimension = embeddings.shape[1]

    index = faiss.IndexFlatL2(dimension)

    # Step 5: Add embeddings
    index.add(embeddings)

    # Step 6: Create storage folder
    os.makedirs("VECTORSTORE", exist_ok=True)

    # Step 7: Save FAISS index
    faiss.write_index(
        index,
        "VECTORSTORE/faiss_index.bin"
    )

    # Step 8: Save document chunks
    with open("VECTORSTORE/documents.pkl", "wb") as file:
        pickle.dump(chunks, file)

    print("\nFAISS Vector Database created successfully!")

    print("Total vectors stored:", index.ntotal)
    print("Vector dimensions:", dimension)


if __name__ == "__main__":
    create_vector_store()
