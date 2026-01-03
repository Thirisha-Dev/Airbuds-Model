import json
import os
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

app = FastAPI(title="Airbuds RAG API")

# Allow CORS for local frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_FILE = "data.json"
products = []
vectorizer = None
tfidf_matrix = None

class QueryRequest(BaseModel):
    query: str

class ProductResponse(BaseModel):
    id: str
    name: str
    price: str
    features: List[str]
    description: str
    category: str

class RAGResponse(BaseModel):
    answer: str
    related_products: List[ProductResponse]

def load_data():
    global products, vectorizer, tfidf_matrix
    if not os.path.exists(DATA_FILE):
        print(f"Warning: {DATA_FILE} not found.")
        return

    with open(DATA_FILE, "r") as f:
        products = json.load(f)
    
    # Prepare corpus for retrieval (Name + Description + Features)
    corpus = []
    for p in products:
        text = f"{p['name']} {p['description']} {' '.join(p['features'])} {p['category']}"
        corpus.append(text)
    
    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf_matrix = vectorizer.fit_transform(corpus)
    print("Data loaded and vectorized.")

@app.on_event("startup")
async def startup_event():
    load_data()

@app.post("/query", response_model=RAGResponse)
async def query_rag(request: QueryRequest):
    global products, vectorizer, tfidf_matrix
    
    if not products:
        raise HTTPException(status_code=500, detail="Data not loaded")

    query_vec = vectorizer.transform([request.query])
    similarities = cosine_similarity(query_vec, tfidf_matrix).flatten()
    
    # Get top match
    best_idx = np.argmax(similarities)
    best_score = similarities[best_idx]
    
    # Threshold for relevance
    if best_score < 0.1:
        return RAGResponse(
            answer="I'm sorry, I couldn't find any specific Airbuds matching your query. We offer AirBuds Air, Pro, Max, and Lite. Could you try asking about one of those?",
            related_products=[]
        )

    best_match = products[best_idx]
    
    # Mock Generation: Construct an answer based on the match
    # In a real RAG with LLM, we would pass the product info + query to the LLM.
    # Here we use a template.
    
    answer = f"Based on your query, I recommend the **{best_match['name']}** ({best_match['price']}). "
    answer += f"It features {', '.join(best_match['features'][:3])}. "
    answer += f" {best_match['description']}"

    return RAGResponse(
        answer=answer,
        related_products=[best_match]
    )

@app.get("/products", response_model=List[ProductResponse])
async def get_products():
    return products
