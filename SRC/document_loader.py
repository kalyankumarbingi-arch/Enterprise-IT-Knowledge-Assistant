
import os
import pickle
import faiss

from pathlib import Path
from tempfile import NamedTemporaryFile

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer


BASE_DIR = Path(__file__).resolve().parent.parent

VECTOR_DIR = BASE_DIR / "VECTORSTORE"

INDEX_PATH = VECTOR_DIR / "faiss_index.bin"
DOCUMENTS_PATH = VECTOR_DIR / "documents.pkl"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def upload_pdf(uploaded_file):

    VECTOR_DIR.mkdir(exist_ok=True)

    # Step 1: Save uploaded PDF temporarily
    with NamedTemporaryFile(
        delete=False,
        suffix=".pdf"
    ) as temp_file:

        temp_file.write(uploaded_file.getvalue())
        temp_path = temp_file.name

    try:

        # Step 2: Load PDF
        loader = PyPDFLoader(temp_path)
        documents = loader.load()

        if not documents:
            raise ValueError("PDF contains no readable pages.")

        # Step 3: Split documents
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )

        chunks = splitter.split_documents(documents)

        if not chunks:
            raise ValueError("No readable text found in PDF.")

        # Step 4: Update source metadata
        for chunk in chunks:
            chunk.metadata["source"] = uploaded_file.name

        # Step 5: Generate embeddings
        model = SentenceTransformer(MODEL_NAME)

        texts = [
            chunk.page_content for chunk in chunks
        ]

        embeddings = model.encode(
            texts,
            show_progress_bar=True
        ).astype("float32")

        # Step 6: Load existing FAISS database
        if INDEX_PATH.exists() and DOCUMENTS_PATH.exists():

            index = faiss.read_index(str(INDEX_PATH))

            with open(DOCUMENTS_PATH, "rb") as file:
                all_documents = pickle.load(file)

            if embeddings.shape[1] != index.d:
                raise ValueError("Embedding dimension mismatch.")

        else:

            index = faiss.IndexFlatL2(embeddings.shape[1])
            all_documents = []

        # Step 7: Add new vectors
        index.add(embeddings)

        all_documents.extend(chunks)

        # Step 8: Save updated database
        faiss.write_index(
            index,
            str(INDEX_PATH)
        )

        with open(DOCUMENTS_PATH, "wb") as file:
            pickle.dump(all_documents, file)

        return {
            "filename": uploaded_file.name,
            "pages": len(documents),
            "chunks": len(chunks),
            "total_vectors": index.ntotal
        }

    finally:

        if os.path.exists(temp_path):
            os.remove(temp_path)


if __name__ == "__main__":
    print("PDF Upload Backend Ready!")

