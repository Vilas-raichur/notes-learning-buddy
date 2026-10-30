import random
import ollama

NS = 1_000_000_000
base = "The quick brown fox jumps over the lazy dog. " * 40  # about 400 tokens

def run(label, **opts):
    # random prefix so Ollama can't reuse its cached prompt between runs
    prompt = f"Reference {random.randint(100000, 999999)}.\n{base}\nQuestion: what animal jumps?"
    r = ollama.chat(
        model='llama3.2',
        messages=[{'role': 'user', 'content': prompt}],
        options={'num_predict': 10, **opts},
        keep_alive="30m"
    )
    tokens = getattr(r, 'prompt_eval_count', 0)
    secs = (getattr(r, 'prompt_eval_duration', 0) or 0) / NS
    rate = tokens / secs if secs else 0
    print(f"{label}: {tokens} prompt tokens in {secs:.1f}s = {rate:.1f} tokens/sec")

run("default (CPU+GPU split)")
run("CPU only", num_gpu=0)
run("default again")