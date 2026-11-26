
import faiss
import pickle
import os
from sentence_transformers import SentenceTransformer

BASE_VECTORSTORE = "VECTORSTORE"
PERSONAL_VECTORSTORE = os.path.join(BASE_VECTORSTORE, "users")

model = None


def get_embedding_model():
    global model

    if model is None:
        model = SentenceTransformer(
            "sentence-transformers/all-MiniLM-L6-v2"
        )

    return model


def load_documents(index_path, documents_path):
    if not os.path.exists(index_path):
        return None, []

    if not os.path.exists(documents_path):
        return None, []

    index = faiss.read_index(index_path)

    with open(documents_path, "rb") as file:
        documents = pickle.load(file)

    return index, documents


def retrieve_documents(query, user_id=None, top_k=3):

    model = get_embedding_model()

    query_embedding = model.encode([query])
    query_embedding = query_embedding.astype("float32")

    all_results = []

    # 1. Company documents
    company_index, company_docs = load_documents(
        os.path.join(BASE_VECTORSTORE, "faiss_index.bin"),
        os.path.join(BASE_VECTORSTORE, "documents.pkl")
    )

    if company_index is not None:
        distances, indices = company_index.search(
            query_embedding,
            min(top_k, len(company_docs))
        )

        for distance, idx in zip(distances[0], indices[0]):
            if idx != -1:
                all_results.append(
                    (float(distance), company_docs[idx])
                )

    # 2. Current employee personal documents
    if user_id is not None:

        personal_folder = os.path.join(
            PERSONAL_VECTORSTORE,
            str(user_id)
        )

        personal_index, personal_docs = load_documents(
            os.path.join(personal_folder, "faiss_index.bin"),
            os.path.join(personal_folder, "documents.pkl")
        )

        if personal_index is not None:
            distances, indices = personal_index.search(
                query_embedding,
                min(top_k, len(personal_docs))
            )

            for distance, idx in zip(distances[0], indices[0]):
                if idx != -1:
                    all_results.append(
                        (float(distance), personal_docs[idx])
                    )

    # 3. Combine and sort results
    all_results.sort(key=lambda item: item[0])

    selected_results = all_results[:top_k]

    print("\nRelevant Documents:\n")

    for i, (distance, doc) in enumerate(selected_results):
        print(f"\nResult {i + 1}")
        print("Distance:", distance)
        print("Source:", doc.metadata.get("source", "Unknown"))
        print("Content:")
        print(doc.page_content)

    return [doc for distance, doc in selected_results]


if __name__ == "__main__":

    question = "How can I create a secure password?"

    retrieve_documents(question, user_id=1)
