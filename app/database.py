import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

# Connect to MongoDB
MONGO_URI = os.getenv("MONGODB_URI")
client = MongoClient(MONGO_URI)
db = client["rag_database"]
collection = db["document_chunks"]

def save_chunk(text, embedding, metadata):
    """
    Stores a single text chunk, its vector, and metadata in MongoDB.
    The metadata MUST include 'filename' for filtering to work.
    """
    document = {
        "text": text,
        "embedding": embedding, 
        "metadata": metadata 
    }
    return collection.insert_one(document)

def vector_search(query_embedding, filename=None, top_k=5):
    """
    Finds the most similar chunks. 
    If a filename is provided, it ONLY searches within that specific document.
    """
    
    # Base vector search configuration
    vector_search_stage = {
        "index": "vector_index",
        "path": "embedding",
        "queryVector": query_embedding,
        "numCandidates": 100,
        "limit": top_k
    }

    # Add a filter if a specific filename is requested
    # Note: For this to work, your Atlas Index must have 'metadata.filename' 
    # defined as a 'filter' type or 'token' type.
    if filename:
        vector_search_stage["filter"] = {"metadata.filename": filename}

    pipeline = [{"$vectorSearch": vector_search_stage}]
    
    return list(collection.aggregate(pipeline))

def delete_all_chunks():
    """Helper function to clear the database for a fresh start."""
    return collection.delete_many({})