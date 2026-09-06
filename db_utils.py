import os
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_chroma import Chroma
from get_embedding_function import get_embedding_function
from populate_database import split_documents, calculate_chunk_ids

CATEGORY_CONFIG = {
    "FAQ": {"data_path": os.path.join("data", "FAQ"), "mode": "faq"},
    "MBBS": {"data_path": os.path.join("data", "MBBS"), "mode": "handbook"},
    "UG": {"data_path": os.path.join("data", "UG"), "mode": "handbook"},
    "PG": {"data_path": os.path.join("data", "PG"), "mode": "handbook"},
}

def get_categories():
    return [name for name, config in CATEGORY_CONFIG.items() if os.path.isdir(config["data_path"])]

def get_category_files(category):
    config = CATEGORY_CONFIG[category]
    return sorted(
        name for name in os.listdir(config["data_path"])
        if name.lower().endswith(".pdf")
    )

def get_or_build_bot_db_path(folder_name: str):
    config = CATEGORY_CONFIG[folder_name]
    db_dir = f"chroma_{folder_name}"
    database_file = os.path.join(db_dir, "chroma.sqlite3")
    if not os.path.exists(database_file):
        document_loader = PyPDFDirectoryLoader(config["data_path"])
        documents = document_loader.load()
        chunks = split_documents(documents, mode=config["mode"])
        add_to_chroma(chunks, persist_directory=db_dir)
    return db_dir

def add_to_chroma(chunks, persist_directory):
    db = Chroma(persist_directory=persist_directory, embedding_function=get_embedding_function())
    chunks_with_ids = calculate_chunk_ids(chunks)
    existing_items = db.get(include=[])
    existing_ids = set(existing_items["ids"])
    new_chunks = [chunk for chunk in chunks_with_ids if chunk.metadata["id"] not in existing_ids]
    if new_chunks:
        new_chunk_ids = [chunk.metadata["id"] for chunk in new_chunks]
        db.add_documents(new_chunks, ids=new_chunk_ids)
