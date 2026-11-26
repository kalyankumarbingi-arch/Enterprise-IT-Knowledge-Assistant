# ==================================================
# DOCUMENT UPLOAD MODULE
# COMPANY + PERSONAL PDF MANAGEMENT
# ==================================================

import hashlib
import logging
import os
import pickle
import re
import sqlite3
import tempfile
import threading
import shutil

from contextlib import closing
from datetime import datetime
from pathlib import Path

import faiss
import numpy as np

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


# ==================================================
# EMBEDDING MODEL
# ==================================================

try:
    from retriever import get_embedding_model

except ImportError:

    from sentence_transformers import SentenceTransformer

    _fallback_model = None

    def get_embedding_model():

        global _fallback_model

        if _fallback_model is None:

            _fallback_model = SentenceTransformer(
                "sentence-transformers/all-MiniLM-L6-v2"
            )

        return _fallback_model


logger = logging.getLogger(__name__)


# ==================================================
# PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_DIR = BASE_DIR / "DATABASE"

USERS_DATABASE = DATABASE_DIR / "users.db"

REGISTRY_DATABASE = (
    DATABASE_DIR / "company_documents.db"
)

COMPANY_PDF_DIR = (
    BASE_DIR / "DATA" / "company_documents"
)

VECTOR_DIR = BASE_DIR / "vectorstore"

PERSONAL_VECTOR_DIR = VECTOR_DIR / "users"

COMPANY_INDEX_PATH = (
    VECTOR_DIR / "faiss_index.bin"
)

COMPANY_DOCUMENTS_PATH = (
    VECTOR_DIR / "documents.pkl"
)

# Compatibility names

INDEX_PATH = COMPANY_INDEX_PATH

DOCUMENTS_PATH = COMPANY_DOCUMENTS_PATH


# ==================================================
# SETTINGS
# ==================================================

CHUNK_SIZE = 1000

CHUNK_OVERLAP = 200

MAX_PDF_BYTES = 25 * 1024 * 1024

MAX_PREVIEW_CHARS = 50000

_STORE_LOCK = threading.RLock()


# ==================================================
# CREATE REQUIRED DIRECTORIES
# ==================================================

DATABASE_DIR.mkdir(
    parents=True,
    exist_ok=True
)

COMPANY_PDF_DIR.mkdir(
    parents=True,
    exist_ok=True
)

VECTOR_DIR.mkdir(
    parents=True,
    exist_ok=True
)

PERSONAL_VECTOR_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ==================================================
# USER ACCESS VERIFICATION
# ==================================================

def _get_active_account(user):

    try:

        user_id = int(user["id"])

    except (KeyError, TypeError, ValueError):

        raise PermissionError(
            "Invalid user session."
        ) from None

    if not USERS_DATABASE.exists():

        raise PermissionError(
            "User database not found."
        )

    with closing(
        sqlite3.connect(USERS_DATABASE)
    ) as conn:

        row = conn.execute(
            """
            SELECT role, status
            FROM users
            WHERE id = ?
            """,
            (user_id,)
        ).fetchone()

    if row is None or row[1] != "ACTIVE":

        raise PermissionError(
            "Your account is not active."
        )

    return user_id, row[0]


def verify_user(user):

    user_id, role = _get_active_account(user)

    return role


def verify_admin(user):

    role = verify_user(user)

    if role != "admin":

        raise PermissionError(
            "Administrator access required."
        )

    return True


def _require_employee(user):

    user_id, role = _get_active_account(user)

    if role != "employee":

        raise PermissionError(
            "Employee access required."
        )

    return user_id

# ==================================================
# PDF PROCESSING
# ==================================================

def process_pdf_data(pdf_bytes, filename, file_hash=None):

    if not pdf_bytes:

        raise ValueError(
            "Uploaded PDF is empty."
        )

    if len(pdf_bytes) > MAX_PDF_BYTES:

        raise ValueError(
            "PDF size must be below 25 MB."
        )

    if not pdf_bytes.startswith(b"%PDF-"):

        raise ValueError(
            "Invalid PDF file."
        )

    if file_hash is None:

        file_hash = hashlib.sha256(
            pdf_bytes
        ).hexdigest()

    temp_file = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".pdf"
    )

    temp_path = temp_file.name

    try:

        temp_file.write(pdf_bytes)
        temp_file.close()

        documents = PyPDFLoader(
            temp_path
        ).load()

    except Exception as error:

        raise ValueError(
            f"Unable to read PDF: {error}"
        ) from error

    finally:

        if not temp_file.closed:
            temp_file.close()

        if os.path.exists(temp_path):
            os.remove(temp_path)

    if not documents:

        raise ValueError(
            "PDF contains no readable pages."
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )

    chunks = splitter.split_documents(
        documents
    )

    chunks = [
        chunk
        for chunk in chunks
        if chunk.page_content.strip()
    ]

    if not chunks:

        raise ValueError(
            "No readable text found in PDF."
        )

    for chunk in chunks:

        chunk.metadata["source"] = filename

        chunk.metadata["doc_hash"] = file_hash

    full_text = "\n\n".join(
        doc.page_content
        for doc in documents
    )

    embeddings = get_embedding_model().encode(
        [chunk.page_content for chunk in chunks],
        show_progress_bar=False,
        batch_size=32
    )

    embeddings = np.ascontiguousarray(
        embeddings,
        dtype="float32"
    )

    return (
        documents,
        chunks,
        full_text,
        embeddings
    )


# ==================================================
# PERSONAL PDF STORAGE PATHS
# ==================================================

def get_personal_paths(user_id):

    user_folder = (
        PERSONAL_VECTOR_DIR / str(int(user_id))
    )

    return (
        user_folder / "faiss_index.bin",
        user_folder / "documents.pkl"
    )


# ==================================================
# DOCUMENT SOURCE HELPER
# ==================================================

def _source_name(document):

    return Path(
        str(
            document.metadata.get(
                "source",
                ""
            )
        )
    ).name


# ==================================================
# LOAD STORED DOCUMENTS
# ==================================================

def _read_documents(documents_path):

    if not documents_path.exists():

        return []

    with open(
        documents_path,
        "rb"
    ) as file:

        return pickle.load(file)


# ==================================================
# SAVE VECTOR STORE
# ==================================================

def _save_store(
    index,
    documents,
    index_path,
    documents_path
):

    index_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temp_index = index_path.with_name(
        index_path.name + ".tmp"
    )

    temp_documents = documents_path.with_name(
        documents_path.name + ".tmp"
    )

    try:

        faiss.write_index(
            index,
            str(temp_index)
        )

        with open(
            temp_documents,
            "wb"
        ) as file:

            pickle.dump(
                documents,
                file
            )

        os.replace(
            temp_index,
            index_path
        )

        os.replace(
            temp_documents,
            documents_path
        )

    finally:

        if temp_index.exists():
            temp_index.unlink()

        if temp_documents.exists():
            temp_documents.unlink()


# ==================================================
# LOAD VECTOR STORE
# ==================================================

def _load_store(index_path, documents_path):

    documents = _read_documents(
        documents_path
    )

    if not documents:

        return None, []

    if not index_path.exists():

        raise ValueError(
            "Vector index is missing. "
            "Please rebuild the vector store."
        )

    index = faiss.read_index(
        str(index_path)
    )

    if index.ntotal != len(documents):

        raise ValueError(
            "Vector index and document count mismatch."
        )

    return index, documents


# ==================================================
# ADD NEW CHUNKS TO VECTOR STORE
# ==================================================

def _add_chunks_to_store(
    index_path,
    documents_path,
    chunks,
    embeddings
):

    index, existing_documents = _load_store(
        index_path,
        documents_path
    )

    if index is None:

        index = faiss.IndexFlatL2(
            embeddings.shape[1]
        )

    elif index.d != embeddings.shape[1]:

        raise ValueError(
            "Embedding dimension mismatch."
        )

    index.add(embeddings)

    all_documents = (
        existing_documents + list(chunks)
    )

    _save_store(
        index,
        all_documents,
        index_path,
        documents_path
    )

    return index.ntotal


# ==================================================
# DELETE VECTOR STORE FILES
# ==================================================

def _delete_store_files(
    index_path,
    documents_path
):

    if index_path.exists():
        index_path.unlink()

    if documents_path.exists():
        documents_path.unlink()


# ==================================================
# REMOVE DOCUMENTS FROM VECTOR STORE
# ==================================================

def _remove_from_store(
    index_path,
    documents_path,
    should_remove
):

    index, documents = _load_store(
        index_path,
        documents_path
    )

    if index is None:
        return 0

    keep = np.array(
        [
            not should_remove(doc)
            for doc in documents
        ],
        dtype=bool
    )

    if keep.all():
        return index.ntotal

    if not keep.any():

        _delete_store_files(
            index_path,
            documents_path
        )

        return 0

    vectors = index.reconstruct_n(
        0,
        index.ntotal
    )

    new_index = faiss.IndexFlatL2(
        index.d
    )

    new_index.add(
        np.ascontiguousarray(
            vectors[keep],
            dtype="float32"
        )
    )

    remaining_documents = [
        doc
        for doc, keep_document in zip(documents, keep)
        if keep_document
    ]

    _save_store(
        new_index,
        remaining_documents,
        index_path,
        documents_path
    )

    return new_index.ntotal

# ==================================================
# PDF PROCESSING
# ==================================================

def process_pdf_data(pdf_bytes, filename, file_hash=None):

    if not pdf_bytes:

        raise ValueError(
            "Uploaded PDF is empty."
        )

    if len(pdf_bytes) > MAX_PDF_BYTES:

        raise ValueError(
            "PDF size must be below 25 MB."
        )

    if not pdf_bytes.startswith(b"%PDF-"):

        raise ValueError(
            "Invalid PDF file."
        )

    if file_hash is None:

        file_hash = hashlib.sha256(
            pdf_bytes
        ).hexdigest()

    temp_file = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".pdf"
    )

    temp_path = temp_file.name

    try:

        temp_file.write(pdf_bytes)
        temp_file.close()

        documents = PyPDFLoader(
            temp_path
        ).load()

    except Exception as error:

        raise ValueError(
            f"Unable to read PDF: {error}"
        ) from error

    finally:

        if not temp_file.closed:
            temp_file.close()

        if os.path.exists(temp_path):
            os.remove(temp_path)

    if not documents:

        raise ValueError(
            "PDF contains no readable pages."
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )

    chunks = splitter.split_documents(
        documents
    )

    chunks = [
        chunk
        for chunk in chunks
        if chunk.page_content.strip()
    ]

    if not chunks:

        raise ValueError(
            "No readable text found in PDF."
        )

    for chunk in chunks:

        chunk.metadata["source"] = filename

        chunk.metadata["doc_hash"] = file_hash

    full_text = "\n\n".join(
        doc.page_content
        for doc in documents
    )

    embeddings = get_embedding_model().encode(
        [chunk.page_content for chunk in chunks],
        show_progress_bar=False,
        batch_size=32
    )

    embeddings = np.ascontiguousarray(
        embeddings,
        dtype="float32"
    )

    return (
        documents,
        chunks,
        full_text,
        embeddings
    )


# ==================================================
# PERSONAL PDF STORAGE PATHS
# ==================================================

def get_personal_paths(user_id):

    user_folder = (
        PERSONAL_VECTOR_DIR / str(int(user_id))
    )

    return (
        user_folder / "faiss_index.bin",
        user_folder / "documents.pkl"
    )


# ==================================================
# DOCUMENT SOURCE HELPER
# ==================================================

def _source_name(document):

    return Path(
        str(
            document.metadata.get(
                "source",
                ""
            )
        )
    ).name


# ==================================================
# LOAD STORED DOCUMENTS
# ==================================================

def _read_documents(documents_path):

    if not documents_path.exists():

        return []

    with open(
        documents_path,
        "rb"
    ) as file:

        return pickle.load(file)


# ==================================================
# SAVE VECTOR STORE
# ==================================================

def _save_store(
    index,
    documents,
    index_path,
    documents_path
):

    index_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temp_index = index_path.with_name(
        index_path.name + ".tmp"
    )

    temp_documents = documents_path.with_name(
        documents_path.name + ".tmp"
    )

    try:

        faiss.write_index(
            index,
            str(temp_index)
        )

        with open(
            temp_documents,
            "wb"
        ) as file:

            pickle.dump(
                documents,
                file
            )

        os.replace(
            temp_index,
            index_path
        )

        os.replace(
            temp_documents,
            documents_path
        )

    finally:

        if temp_index.exists():
            temp_index.unlink()

        if temp_documents.exists():
            temp_documents.unlink()


# ==================================================
# LOAD VECTOR STORE
# ==================================================

def _load_store(index_path, documents_path):

    documents = _read_documents(
        documents_path
    )

    if not documents:

        return None, []

    if not index_path.exists():

        raise ValueError(
            "Vector index is missing. "
            "Please rebuild the vector store."
        )

    index = faiss.read_index(
        str(index_path)
    )

    if index.ntotal != len(documents):

        raise ValueError(
            "Vector index and document count mismatch."
        )

    return index, documents


# ==================================================
# ADD NEW CHUNKS TO VECTOR STORE
# ==================================================

def _add_chunks_to_store(
    index_path,
    documents_path,
    chunks,
    embeddings
):

    index, existing_documents = _load_store(
        index_path,
        documents_path
    )

    if index is None:

        index = faiss.IndexFlatL2(
            embeddings.shape[1]
        )

    elif index.d != embeddings.shape[1]:

        raise ValueError(
            "Embedding dimension mismatch."
        )

    index.add(embeddings)

    all_documents = (
        existing_documents + list(chunks)
    )

    _save_store(
        index,
        all_documents,
        index_path,
        documents_path
    )

    return index.ntotal


# ==================================================
# DELETE VECTOR STORE FILES
# ==================================================

def _delete_store_files(
    index_path,
    documents_path
):

    if index_path.exists():
        index_path.unlink()

    if documents_path.exists():
        documents_path.unlink()


# ==================================================
# REMOVE DOCUMENTS FROM VECTOR STORE
# ==================================================

def _remove_from_store(
    index_path,
    documents_path,
    should_remove
):

    index, documents = _load_store(
        index_path,
        documents_path
    )

    if index is None:
        return 0

    keep = np.array(
        [
            not should_remove(doc)
            for doc in documents
        ],
        dtype=bool
    )

    if keep.all():
        return index.ntotal

    if not keep.any():

        _delete_store_files(
            index_path,
            documents_path
        )

        return 0

    vectors = index.reconstruct_n(
        0,
        index.ntotal
    )

    new_index = faiss.IndexFlatL2(
        index.d
    )

    new_index.add(
        np.ascontiguousarray(
            vectors[keep],
            dtype="float32"
        )
    )

    remaining_documents = [
        doc
        for doc, keep_document in zip(documents, keep)
        if keep_document
    ]

    _save_store(
        new_index,
        remaining_documents,
        index_path,
        documents_path
    )

    return new_index.ntotal


# ==================================================
# UPLOAD PERSONAL PDF
# ==================================================

def upload_personal_pdf(uploaded_file, user):

    user_id = _require_employee(user)

    pdf_bytes = uploaded_file.getvalue()

    filename = Path(
        uploaded_file.name
    ).name

    index_path, documents_path = get_personal_paths(
        user_id
    )

    with _STORE_LOCK:

        existing_documents = _read_documents(
            documents_path
        )

        if any(
            _source_name(doc).lower() == filename.lower()
            for doc in existing_documents
        ):

            raise ValueError(
                "A personal PDF with this filename already exists."
            )

    documents, chunks, full_text, embeddings = process_pdf_data(
        pdf_bytes,
        filename
    )

    with _STORE_LOCK:

        existing_documents = _read_documents(
            documents_path
        )

        if any(
            _source_name(doc).lower() == filename.lower()
            for doc in existing_documents
        ):

            raise ValueError(
                "This personal PDF is already uploaded."
            )

        total_vectors = _add_chunks_to_store(
            index_path,
            documents_path,
            chunks,
            embeddings
        )

    return {
        "filename": filename,
        "pages": len(documents),
        "chunks": len(chunks),
        "total_vectors": total_vectors
    }


# ==================================================
# LIST PERSONAL PDFs
# ==================================================

def list_personal_pdfs(user):

    user_id = _require_employee(user)

    index_path, documents_path = get_personal_paths(
        user_id
    )

    with _STORE_LOCK:

        documents = _read_documents(
            documents_path
        )

    grouped = {}

    for doc in documents:

        filename = _source_name(doc) or "Unknown"

        if filename not in grouped:

            grouped[filename] = {
                "filename": filename,
                "pages": set(),
                "chunks": 0
            }

        grouped[filename]["chunks"] += 1

        page = doc.metadata.get("page")

        if page is not None:

            grouped[filename]["pages"].add(page)

    return [
        {
            "filename": item["filename"],
            "pages": len(item["pages"]),
            "chunks": item["chunks"]
        }
        for item in grouped.values()
    ]


# ==================================================
# GET PERSONAL PDF CONTENT
# ==================================================

def get_personal_pdf_content(user, filename):

    user_id = _require_employee(user)

    index_path, documents_path = get_personal_paths(
        user_id
    )

    with _STORE_LOCK:

        documents = _read_documents(
            documents_path
        )

    selected_documents = [
        doc
        for doc in documents
        if _source_name(doc) == filename
    ]

    selected_documents.sort(
        key=lambda doc: doc.metadata.get("page", 0)
    )

    return "\n\n".join(
        doc.page_content
        for doc in selected_documents
    )


# ==================================================
# DELETE PERSONAL PDF
# ==================================================

def delete_personal_pdf(user, filename):

    user_id = _require_employee(user)

    index_path, documents_path = get_personal_paths(
        user_id
    )

    with _STORE_LOCK:

        documents = _read_documents(
            documents_path
        )

        if not any(
            _source_name(doc) == filename
            for doc in documents
        ):

            raise ValueError(
                "Personal PDF not found."
            )

        total_vectors = _remove_from_store(
            index_path,
            documents_path,
            lambda doc: _source_name(doc) == filename
        )

    return {
        "filename": filename,
        "total_vectors": total_vectors
    }



# ==================================================
# COMPANY DOCUMENT DATABASE
# ==================================================

def initialize_document_database():

    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(REGISTRY_DATABASE) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS company_documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                file_hash TEXT NOT NULL UNIQUE,
                stored_path TEXT NOT NULL,
                pages INTEGER,
                chunks INTEGER,
                characters INTEGER,
                uploaded_by INTEGER,
                uploaded_at TEXT NOT NULL
            )
        """)

        conn.commit()


# ==================================================
# COMPANY PDF UPLOAD
# ==================================================

def upload_pdf(uploaded_file, user):

    verify_admin(user)

    initialize_document_database()

    filename = Path(uploaded_file.name).name

    pdf_bytes = uploaded_file.getvalue()

    if not pdf_bytes:
        raise ValueError("Uploaded PDF is empty.")

    file_hash = hashlib.sha256(pdf_bytes).hexdigest()

    with sqlite3.connect(REGISTRY_DATABASE) as conn:

        existing = conn.execute(
            "SELECT id FROM company_documents WHERE file_hash = ?",
            (file_hash,)
        ).fetchone()

    if existing:
        raise ValueError("This PDF is already uploaded.")

    documents, chunks, full_text, embeddings = process_pdf_data(
        pdf_bytes,
        filename,
        file_hash
    )

    stored_path = COMPANY_PDF_DIR / filename

    COMPANY_PDF_DIR.mkdir(parents=True, exist_ok=True)

    if stored_path.exists():
        raise ValueError("A file with this filename already exists.")

    stored_path.write_bytes(pdf_bytes)

    try:

        total_vectors = _add_chunks_to_store(
            COMPANY_INDEX_PATH,
            COMPANY_DOCUMENTS_PATH,
            chunks,
            embeddings
        )

        admin_id = _get_active_account(user)[0]

        with sqlite3.connect(REGISTRY_DATABASE) as conn:

            conn.execute("""
                INSERT INTO company_documents
                (
                    filename,
                    file_hash,
                    stored_path,
                    pages,
                    chunks,
                    characters,
                    uploaded_by,
                    uploaded_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                filename,
                file_hash,
                str(stored_path),
                len(documents),
                len(chunks),
                len(full_text),
                admin_id,
                datetime.now().isoformat(timespec="seconds")
            ))

            conn.commit()

    except Exception:
        if stored_path.exists():
            stored_path.unlink()
        raise

    return {
        "filename": filename,
        "pages": len(documents),
        "chunks": len(chunks),
        "total_vectors": total_vectors,
        "extracted_text": full_text
    }


# ==================================================
# LIST COMPANY PDFs
# ==================================================

def list_company_pdfs(user):

    verify_admin(user)

    initialize_document_database()

    with sqlite3.connect(REGISTRY_DATABASE) as conn:

        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT id, filename, pages, chunks, uploaded_at
            FROM company_documents
            ORDER BY id DESC
        """).fetchall()

    return [dict(row) for row in rows]


# ==================================================
# DELETE COMPANY PDF
# ==================================================

def delete_company_pdf(document_id, user):

    verify_admin(user)

    with sqlite3.connect(REGISTRY_DATABASE) as conn:

        row = conn.execute("""
            SELECT filename, file_hash, stored_path
            FROM company_documents
            WHERE id = ?
        """, (document_id,)).fetchone()

    if row is None:
        raise ValueError("Company document not found.")

    filename, file_hash, stored_path = row

    total_vectors = _remove_from_store(
        COMPANY_INDEX_PATH,
        COMPANY_DOCUMENTS_PATH,
        lambda doc: (
            doc.metadata.get("doc_hash") == file_hash
            or _source_name(doc) == filename
        )
    )

    with sqlite3.connect(REGISTRY_DATABASE) as conn:

        conn.execute(
            "DELETE FROM company_documents WHERE id = ?",
            (document_id,)
        )

        conn.commit()

    pdf_path = Path(stored_path) if stored_path else None

    if pdf_path and pdf_path.exists():
        pdf_path.unlink()

    return {
        "filename": filename,
        "total_vectors": total_vectors,
        "message":f"{filename} deleted successfully."
    }

# --------------------------------------------------
# PERMANENTLY DELETE ARCHIVED EMPLOYEE PERSONAL DATA
# --------------------------------------------------

def permanently_delete_archived_personal_data(
    admin_user_id,
    old_user_id
):
    import sqlite3
    import shutil

    old_user_id = int(old_user_id)

    if old_user_id <= 0:
        return False, "Invalid employee ID."

    # Verify active admin
    with sqlite3.connect(USERS_DATABASE) as conn:

        admin = conn.execute("""
            SELECT id FROM users
            WHERE id = ?
            AND role = 'admin'
            AND status = 'ACTIVE'
        """, (admin_user_id,)).fetchone()

        if not admin:
            return False, "Admin permission denied."

        archived = conn.execute("""
            SELECT archive_id
            FROM archived_employees
            WHERE old_user_id = ?
            AND archive_status = 'RETAINED'
        """, (old_user_id,)).fetchone()

        if not archived:
            return False, "Retained employee archive not found."

    # Delete only this employee's personal vector folder
    user_folder = (
        PERSONAL_VECTOR_DIR / str(old_user_id)
    ).resolve()

    personal_root = PERSONAL_VECTOR_DIR.resolve()

    if user_folder.parent != personal_root:
        return False, "Invalid personal data path."

    if user_folder.exists():
        shutil.rmtree(user_folder)

    return True, "Personal PDF vectors deleted successfully."
