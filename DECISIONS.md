# Design Decisions
## Argon2 instead of bcrypt/passlib

While researching about password hashing, I found that passlib is unmaintained since 2020 and breaks against the current version of bcrypt that pip installs. I switched to argon2-cffi directly instead, which is the current OWASP-recommended standard for password hashing and the winner of the Password Hashing Competition.

## Windows venv paths are not portable

This came up during the project reorganization, when I moved venv into the backend folder. After that, uvicorn stopped being recognized, even though my prompt still showed (venv). The actual error was: 'uvicorn' is not recognized as an internal or external command, operable program or batch file. This happens because Windows' activate.bat hardcodes the absolute path at creation time, so moving the folder silently breaks it. The fix: delete the venv and recreate it in its new location, then reinstall everything from requirements.txt.

## Database: SQLite instead of PostgreSQL
Chose SQLite for local development to avoid any hosted database service or payment method — this project runs entirely on one machine at zero cost. SQLite ships with Python's standard library and stores everything as a single file. Swapping to PostgreSQL for production would mean changing one connection string, since SQLAlchemy abstracts the underlying database engine.

## LLM: Local Ollama instead of a hosted API
Running an open-source model locally via Ollama instead of Claude/OpenAI's paid APIs, to avoid adding any payment method to any account for this project. Trade-off: slower inference and lower answer quality than a hosted frontier model, in exchange for zero cost and complete data privacy — no document or query ever leaves the machine.

## Auth library: PyJWT instead of python-jose
Compared both before choosing. python-jose has an unresolved denial-of-service issue ("JWT bomb"). PyJWT is more actively maintained, and pinned to 2.13.0+ specifically since earlier versions had signature-verification vulnerabilities patched in that release.

## No LICENSE file (all rights reserved)
Repo is public for portfolio visibility, but deliberately has no LICENSE file, so default copyright applies: visitors can view the code but have no legal right to reuse or run it without permission, as stated explicitly in the README.

## Project structure: backend/ and frontend/ separation
Started with a flat folder while learning FastAPI fundamentals, then reorganized once the file count grew, to reflect the actual deployment boundary between the API server and the client. Kept README, DECISIONS, and .gitignore at the repo root since they describe the whole project, not just one layer.


## Local LLM sensitivity to question phrasing
Observed that the "/ask" endpoint returned "I don't have enough information" for the question "give at least two references," despite the correct chunk being retrieved successfully (verified independently). Rephrasing to "What references are listed in this document?" returned a complete, correct answer using the same retrieved chunk. This confirms retrieval works reliably; the 3B local model is simply more sensitive to ambiguous phrasing than a larger hosted model would typically be — an accepted trade-off of running entirely offline at zero cost.

## Serving the frontend from the same FastAPI server
Instead of running a separate frontend server and configuring CORS, I mount the frontend folder as static files on the FastAPI app, so the browser and the API share one origin and cross-origin restrictions never come up. The trade-off is that the two can't be deployed or scaled independently, which is fine at this size. The folder path is resolved from the file's own location, so it works no matter which directory the server is started from.


## Avatar colors: email hash instead of signup-order rotation
Each user's avatar color is picked by hashing their email into a four-color palette. This is stateless and needs no extra request, but it can't guarantee distinct colors: with three accounts, all three differ only about 37.5% of the time, so repeats are normal. Rotating by database ID would guarantee distinct colors for consecutive signups, but it depends on signup order and needs an extra request after login. I chose the hash because a repeated avatar color has no real cost.


## Startup time is dominated by importing the machine-learning libraries
Starting the server takes several minutes on my laptop. Timing each import separately showed about 130 s in total, of which torch, transformers and sentence-transformers account for about 117 s (90%); loading the embedding model takes only 7.6 s and chromadb 5.4 s. Nothing in my own code is slow. I did not change it: once running, the server stays up, and avoiding --reload and avoiding saving .py files while it runs prevents repeat restarts. A possible fix is replacing sentence-transformers with Chroma's ONNX build of the same all-MiniLM-L6-v2 model, which would skip those imports; I confirmed the class exists in my Chroma version but have not tested its speed or whether its vectors match, so I would re-embed documents and re-check answers before adopting it.


## Context interference between documents in multi-document questions
Found that /ask retrieved the right chunk but still answered "I don't have enough information" whenever a second, unrelated document was also present. Ruled out retrieval (Chroma's raw distances showed the chunk was retrieved) and prompt complexity (an isolated test with only the correct chunk worked). The cause was irrelevant chunks from the second document making the 3B model refuse. Fixed by labeling each chunk with its source document and telling the model to ignore unrelated excerpts. Also fixed an indentation bug that left context_parts undefined on the multi-document path.

## Fixed-size chunking can dilute retrieval for short facts
The chunk containing the answer to "tech stack used" ranked worst of six by Chroma distance, because 150-word chunks cut across topics: it mixed churn methodology with the tools list, so its embedding leaned toward churn. Section-aware, token-aware chunking is the proper fix. I noted it as future work instead of reworking the pipeline.

## Forcing CPU-only inference made answers about 4x faster on this laptop
Ollama's own timing showed 88% of a 325 s answer was spent reading the prompt, at about 5 tokens/sec, while Ollama split the model across the CPU and a small GPU (ollama ps showed 66%/34% CPU/GPU). A benchmark with a 437-token prompt ran about 10x faster CPU-only (47.3 vs 4.7 tokens/sec), although a repeat run in the default mode was also fast, so the split may not be the whole story. Setting num_gpu to 0 cut the same 1,539-token question from 325 s to 74 s. I made it a .env setting (OLLAMA_NUM_GPU) instead of hardcoding it, because on a machine with a capable GPU forcing CPU would be slower. Speed still varies between runs, and I could not fully explain one very long wait where Ollama's own timer reported about two minutes.

## Non-English documents are costly and unreliable with this stack
A Kannada exam paper made answers slower and worse: Kannada text produces many more tokens per word (prompts grew from about 1,500 to over 3,300 tokens), its extracted text was damaged by the PDF's font encoding, and its multiple-choice chunks pushed the model into answering quiz questions instead of the user's question. A different embedding model would not repair text that is already damaged at extraction, so I tested with English documents and left multilingual support as future work.

## Rebuilt the virtual environment after library files were damaged
After a normal restart the server failed with PermissionError while Python read files inside the transformers package. A scan found 7 unreadable files; reinstalling that package then revealed a torch DLL failure (WinError 1114) and a sympy file that was missing. Because three unrelated libraries were damaged, I saved a pip freeze snapshot, moved the old venv aside, created a fresh one on Python 3.11, installed the CPU build of torch first, then the rest. I did not find the root cause. Lesson: keep requirements.txt current so a rebuild is one command.

## The app answers "not found", not "no", and top-k limits list-style questions
Asked whether the project used frameworks, the app replied "I don't have enough information" even though strictly the answer is no. I kept that wording: retrieval only sees a few excerpts, so it cannot prove something is absent, and a confident "no" would be wrong whenever the needed chunk was not retrieved. For the same reason, "list all X" questions can miss items, because only the top 3 chunks per document are read. Each extra chunk costs about 8 seconds of reading time on my CPU, so I kept the budget fixed. Options I evaluated but have not built: a larger budget for list-style questions, section-aware chunking, hybrid keyword and semantic search, and reranking.