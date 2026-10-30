import os
import time
from datetime import datetime
from dotenv import load_dotenv
from embeddings import generate_embeddings
from vector_store import query_store
import ollama

load_dotenv()

def answer_question(question: str, document_ids: list[int] = None, n_results: int = 3) -> dict:
    t_start = time.time()
    print(f"[RAG] {datetime.now():%H:%M:%S} question received")

    query_vector = generate_embeddings([question])[0]

    if document_ids and len(document_ids) > 1:
        per_doc_results = 3
        retrieved_chunks = []
        metadatas = []
        for doc_id in document_ids:
            results = query_store(query_vector, n_results=per_doc_results, document_ids=[doc_id])
            retrieved_chunks.extend(results['documents'][0])
            metadatas.extend(results['metadatas'][0])
    else:
        results = query_store(query_vector, n_results=n_results, document_ids=document_ids)
        retrieved_chunks = results['documents'][0]
        metadatas = results['metadatas'][0]

    context_parts = []
    for chunk, meta in zip(retrieved_chunks, metadatas):
        context_parts.append(f"[Excerpt from document {meta['document_id']}]\n{chunk}")
    context = "\n\n".join(context_parts)
    print(f"[RAG] retrieval finished {time.time() - t_start:.1f}s after start")

    system_prompt = (
        "Answer the question using ONLY the information in the context below. "
        "The context contains excerpts from multiple different documents, and some excerpts "
        "may be completely unrelated to the question. Ignore any excerpt that does not help "
        "answer the question, and base your answer only on the excerpt(s) that actually do. "
        "If none of the excerpts contain the answer, respond with exactly: "
        "\"I don't have enough information to answer that.\" "
        "Never invent, continue, or complete numbered questions or multiple-choice options, "
        "even if the context contains them. Keep your answer under 3 sentences."
    )

    user_prompt = f"""Context:
{context}

Question: {question}"""

    options = {'num_predict': 300, 'temperature': 0.2}
    gpu_layers = os.getenv("OLLAMA_NUM_GPU")
    if gpu_layers not in (None, ""):
        options['num_gpu'] = int(gpu_layers)

    response = ollama.chat(
        model='llama3.2',
        messages=[
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_prompt}
        ],
        options=options,
        keep_alive="30m"
    )

    ns = 1_000_000_000
    print(
        f"[OLLAMA] load={(getattr(response, 'load_duration', 0) or 0)/ns:.1f}s  "
        f"prompt_tokens={getattr(response, 'prompt_eval_count', 0)}  "
        f"prompt_eval={(getattr(response, 'prompt_eval_duration', 0) or 0)/ns:.1f}s  "
        f"output_tokens={getattr(response, 'eval_count', 0)}  "
        f"generation={(getattr(response, 'eval_duration', 0) or 0)/ns:.1f}s  "
        f"total={(getattr(response, 'total_duration', 0) or 0)/ns:.1f}s"
    )
    print(f"[RAG] {datetime.now():%H:%M:%S} answer ready, {time.time() - t_start:.1f}s after start")

    return {
        "answer": response['message']['content'],
        "sources": metadatas
    }