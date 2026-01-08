import PyPDF2
from docx import Document

def extract_text(file_path: str, file_type: str):
    text = ""
    try:
        if file_type == "pdf":
            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    content = page.extract_text()
                    if content:
                        text += content + "\n"
        
        elif file_type == "docx":
            doc = Document(file_path)
            for para in doc.paragraphs:
                text += para.text + "\n"
                
        elif file_type in ["txt", "md"]:
            with open(file_path, "r", encoding="utf-8") as f:
                text = f.read()
                
        # Basic cleanup: remove excessive whitespace
        return " ".join(text.split())
    except Exception as e:
        print(f"Error extracting text: {e}")
        return ""

def create_chunks(text, chunk_size=700, overlap=100):
    """
    Splits text into chunks of roughly 'chunk_size' characters.
    The 'overlap' ensures that context is preserved between chunks.
    """
    if not text:
        return []
        
    chunks = []
    start = 0
    text_length = len(text)
    
    while start < text_length:
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        
        # Move the window forward by chunk_size minus overlap
        start += (chunk_size - overlap)
        
        # Break if we've reached the end of the text
        if start >= text_length - overlap:
            break
            
    return chunks