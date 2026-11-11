import time

def timed(label, fn):
    t = time.time()
    fn()
    print(f"{label:24} {time.time() - t:6.1f}s")

timed("import torch", lambda: __import__("torch"))
timed("import transformers", lambda: __import__("transformers"))
timed("import sentence_transformers", lambda: __import__("sentence_transformers"))
timed("import chromadb", lambda: __import__("chromadb"))

from sentence_transformers import SentenceTransformer
timed("load embedding model", lambda: SentenceTransformer("all-MiniLM-L6-v2"))