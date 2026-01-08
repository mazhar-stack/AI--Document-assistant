import os
from openai import OpenAI
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

# 1. Load the variables from your .env file
load_dotenv()

# 2. Get the key and verify it exists to prevent the OpenAIError
groq_key = os.getenv("GROQ_API_KEY")

if not groq_key:
    # This helps you debug if your .env file is labeled incorrectly
    raise ValueError("ERROR: GROQ_API_KEY not found in .env. check your labels!")

# 3. Configure the OpenAI client to talk to Groq instead
client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=groq_key
)

# 4. Initialize the local embedding model
# This runs on your CPU, so it's 100% free and requires no API key.
# Model 'all-MiniLM-L6-v2' produces vectors with 384 dimensions.
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

def get_embedding(text):
    """
    Converts a text chunk into a 384-dimensional vector.
    """
    # Clean text to remove newlines for better embedding quality
    text = text.replace("\n", " ")
    embedding = embedding_model.encode(text)
    return embedding.tolist()

def generate_answer(question, context):
    """
    The RAG completion step using Groq's high-speed Llama-3 model.
    """
    system_prompt = (
        "You are a helpful assistant. Answer the question strictly using the provided context. "
        "If the answer is not in the context, say 'I couldn't find this information in the uploaded document.' "
        "Always include citations at the end of your answer."
    )
    
    user_prompt = f"Context:\n{context}\n\nQuestion: {question}"

    # We use Groq's Llama-3 model which is very fast and has a high free-tier limit
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0
    )
    
    return response.choices[0].message.content