import os
import json
import re
import numpy as np
from sklearn.cluster import KMeans
from llama_index.core import SimpleDirectoryReader
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-base-en-v1.5")

def get_embedding(text):
    return embed_model.get_text_embedding(text)

def summarize(text):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": f"Summarize this text in 3-4 sentences:\n\n{text}"}],
        max_tokens=300
    )
    return response.choices[0].message.content.strip()

def detect_chapters(text):
    lines = text.split('\n')
    chapters = []
    current_chapter = {"name": "Introduction", "unit": "", "content": []}
    chapter_pattern = re.compile(r'(chapter\s+\d+|unit\s+\d+|\d+\.\s+[A-Z])', re.IGNORECASE)
    for line in lines:
        line = line.strip()
        if not line:
            continue
        match = chapter_pattern.match(line)
        if match and len(line) < 100:
            if current_chapter["content"]:
                chapters.append(current_chapter)
            current_chapter = {"name": line, "unit": line, "content": []}
        else:
            current_chapter["content"].append(line)
    if current_chapter["content"]:
        chapters.append(current_chapter)
    return chapters

def chunk_text(text, chunk_size=500):
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i:i+chunk_size])
        chunks.append(chunk)
    return chunks

def build_raptor_tree(pdf_path):
    print("Loading PDF...")
    documents = SimpleDirectoryReader(input_files=[pdf_path]).load_data()
    full_text = "\n".join([doc.text for doc in documents])
    print("Detecting chapters...")
    chapters = detect_chapters(full_text)
    print(f"Found {len(chapters)} chapters/sections")
    tree = {"chapters": [], "top_summary": ""}
    all_summaries = []
    for i, chapter in enumerate(chapters):
        chapter_text = " ".join(chapter["content"])
        if len(chapter_text.strip()) < 100:
            continue
        print(f"Processing: {chapter['name']}")
        chunks = chunk_text(chapter_text, chunk_size=400)
        summary = summarize(chapter_text[:3000])
        all_summaries.append(summary)
        chapter_embedding = get_embedding(chapter_text[:1000])
        tree["chapters"].append({
            "name": chapter["name"],
            "unit": chapter["unit"],
            "summary": summary,
            "chunks": chunks,
            "embedding": chapter_embedding
        })
    print("Building top level summary...")
    combined = " ".join(all_summaries[:5])
    tree["top_summary"] = summarize(combined[:3000])
    return tree

def process_pdf(pdf_path: str, save_dir: str = "indexes/"):
    os.makedirs(save_dir, exist_ok=True)
    tree = build_raptor_tree(pdf_path)
    tree_to_save = {
        "top_summary": tree["top_summary"],
        "chapters": [
            {
                "name": ch["name"],
                "unit": ch["unit"],
                "summary": ch["summary"],
                "chunks": ch["chunks"]
            }
            for ch in tree["chapters"]
        ]
    }
    filename = os.path.basename(pdf_path).replace(".pdf", "_index.json")
    index_path = os.path.join(save_dir, filename)
    with open(index_path, "w") as f:
        json.dump(tree_to_save, f, indent=2)
    print(f"RAPTOR tree saved to: {index_path}")
    return index_path, tree