import numpy as np
from llama_index.embeddings.huggingface import HuggingFaceEmbedding

embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-base-en-v1.5")

def cosine_similarity(a, b):
    a = np.array(a)
    b = np.array(b)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def find_chapter_by_query(query: str, tree: dict):
    """Find the most relevant chapter for the query"""
    query_embedding = embed_model.get_text_embedding(query)
    
    best_score = -1
    best_chapter = None

    for chapter in tree.get("chapters", []):
        # Search by chapter name first
        name_lower = chapter["name"].lower()
        query_lower = query.lower()
        
        # Check if query mentions chapter number
        import re
        ch_numbers = re.findall(r'\d+', query_lower)
        ch_name_numbers = re.findall(r'\d+', name_lower)
        
        if ch_numbers and ch_name_numbers:
            if any(n in ch_name_numbers for n in ch_numbers):
                return chapter

        # Otherwise use embedding similarity
        chapter_text = chapter["summary"] + " " + chapter["name"]
        chapter_embedding = embed_model.get_text_embedding(chapter_text)
        score = cosine_similarity(query_embedding, chapter_embedding)
        
        if score > best_score:
            best_score = score
            best_chapter = chapter

    return best_chapter

def retrieve_from_textbook(query: str, tree: dict):
    print(f"Retrieving from textbook for: {query}")

    chapter = find_chapter_by_query(query, tree)

    if chapter:
        content = f"UNIT/CHAPTER: {chapter['name']}\n\n"
        content += f"SUMMARY: {chapter['summary']}\n\n"
        content += "DETAILED CONTENT:\n"
        content += "\n\n".join(chapter["chunks"][:10])
    else:
        content = "No relevant chapter found."

    return {
        "source": "textbook",
        "content": content,
        "chapter_name": chapter["name"] if chapter else "Unknown"
    }