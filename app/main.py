import os
import shutil
from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from app.processing import extract_text, create_chunks
from app.llm_service import get_embedding, generate_answer
from app.database import save_chunk, vector_search

# Initialize FastAPI
app = FastAPI(title="Document Q&A Assistant")

# Enable CORS for frontend connectivity
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.get("/")
def read_root():
    return {"status": "Online", "message": "RAG Backend is active"}

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    try:
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        file_extension = file.filename.split(".")[-1].lower()
        text = extract_text(file_path, file_extension)
        
        if not text:
            raise HTTPException(status_code=400, detail="Could not extract text.")

        chunks = create_chunks(text)
        
        for i, chunk in enumerate(chunks):
            embedding = get_embedding(chunk)
            # We ensure the filename is stored in metadata for filtering
            metadata = {
                "filename": file.filename,
                "chunk_index": i
            }
            save_chunk(chunk, embedding, metadata)

        return {"message": f"Successfully indexed '{file.filename}'", "filename": file.filename}

    except Exception as e:
        print(f"Upload Error: {e}")
        return JSONResponse(status_code=500, content={"message": str(e)})

@app.get("/chat")
async def chat(
    query: str = Query(..., min_length=1), 
    filename: str = Query(None) # Added optional filename parameter
):
    """
    If filename is provided, the search is restricted to that document only.
    """
    try:
        query_vector = get_embedding(query)
        
        # We pass the filename to our updated vector_search function
        search_results = vector_search(query_vector, filename=filename, top_k=5)
        
        if not search_results:
            return {"answer": "I couldn't find relevant info in that document."}
        
        context = "\n---\n".join([res["text"] for res in search_results])
        answer = generate_answer(query, context)
        
        return {"answer": answer}

    except Exception as e:
        print(f"Chat Error: {e}")
        return JSONResponse(status_code=500, content={"message": str(e)})