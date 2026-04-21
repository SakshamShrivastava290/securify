import os
from openai import OpenAI
from dotenv import load_dotenv
import numpy as np
import faiss




def load_knowledge_base(folder_path):
    
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    folder_path = os.path.join(BASE_DIR, "knowledge_base")
    
    documents = []

    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)

        if filename.endswith(".txt"):
            with open(file_path, "r", encoding="utf-8") as f:
                text = f.read()
                documents.append(text)

    return documents


def chunk_text(text, chunk_size=300):
    chunks = []
    
    words = text.split()
    
    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
    
    return chunks


def get_all_chunks(folder_path="knowledge_base"):
    documents = load_knowledge_base(folder_path)
    all_chunks = []

    for doc in documents:
        chunks = chunk_text(doc)
        all_chunks.extend(chunks)

    return all_chunks



load_dotenv()

client = OpenAI()

def create_embedding(text):
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )
    return response.data[0].embedding




def build_vector_store(chunks):
    embeddings = []

    for chunk in chunks:
        embedding = create_embedding(chunk)
        embeddings.append(embedding)

    embeddings = np.array(embeddings).astype("float32")

    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings)

    return index, chunks



def search_similar_chunks(query, index, chunks, top_k=2):
    query_embedding = create_embedding(query)
    query_embedding = np.array([query_embedding]).astype("float32")

    distances, indices = index.search(query_embedding, top_k)

    results = [chunks[i] for i in indices[0]]

    return results


def initialize_rag():
    chunks = get_all_chunks()
    index, stored_chunks = build_vector_store(chunks)
    return index, stored_chunks