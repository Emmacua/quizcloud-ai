# QuizCloud AI
## Proposal
Students preparing for computer science exams spend time converting notes into practice questions. QuizCloud lets a student paste a lesson, review questions, answers and supporting passages, and save the quiz. For example, a student pastes notes about database keys and reviews questions about primary and foreign keys before saving them. AWS EC2 provides a shared always-available (while running) application and model host; persistent EBS storage retains SQLite data across application restarts. Without cloud hosting, students depend on a local machine being available and having sufficient model resources.

## Architecture
Browser -> HTTPS reverse proxy (or SSH tunnel for testing) -> Flask/Waitress on EC2 localhost:5000 -> private vLLM localhost:8000; Flask -> SQLite on persistent EBS. Only the web proxy is intended for public access; SSH restricted to the operator IP. Never expose port 8000 or the database. The optional Docker configuration is for local demo use; use native processes for the localhost model deployment below.

## Local Windows setup (PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe setup_admin.py
.\.venv\Scripts\python.exe app.py
```
Open http://127.0.0.1:5000. Demo mode is deterministic placeholder text, NOT model inference. Create a student in admin dashboard and sign in in an incognito browser. Run tests with `.\.venv\Scripts\python.exe -m pytest -q`.

## AWS deployment (candidate, not yet verified)
Obtain instructor approval for any paid resources. Use Ubuntu 24.04 x86 EC2 with enough RAM and storage for CPU vLLM; check CPU instruction compatibility and memory before selecting hardware. Restrict SSH to your IP. Do not open ports 5000 or 8000. Install Python venv and Git, clone the repository, create a venv and install requirements. Copy .env.example to .env, set DEMO_MODE=0, MODEL_NAME=Qwen/Qwen2.5-0.5B-Instruct and SECRET_KEY to output of `python -c "import secrets; print(secrets.token_hex(32))"`. Run `python setup_admin.py` inside the activated venv once.
Install the CPU build of vLLM in a separate environment following https://docs.vllm.ai/en/latest/getting_started/installation/cpu/ (hardware and version dependent). Candidate command, after installation:
```bash
VLLM_CPU_KVCACHE_SPACE=1 OMP_NUM_THREADS=2 vllm serve Qwen/Qwen2.5-0.5B-Instruct --device cpu --dtype float32 --host 127.0.0.1 --port 8000 --max-model-len 2048 --max-num-seqs 1
```
Check `curl http://127.0.0.1:8000/v1/models` on the host. If the installed version does not accept a flag, consult its help. The memory fit and command have not been verified. Start app in another shell with `waitress-serve --listen=127.0.0.1:5000 --call app:create_app`. For private testing, use `ssh -i YOUR_KEY.pem -L 5000:127.0.0.1:5000 ubuntu@YOUR_EC2_IP` and open localhost:5000. For public access configure a TLS reverse proxy with a valid certificate and set COOKIE_SECURE=1; do not transmit passwords over public HTTP. Keep .env and private keys out of Git.

## Verification record (complete after deployment)
- Admin creates student; separate browser signs in.
- Generate real model result, review, save, logout; new generation redirects to login.
- Restart application and retrieve saved result.
- Regular user POST to /admin/create with valid session CSRF token returns 403; no account created.
- Another user cannot access saved quiz by ID.
- Delete student as admin; existing session and fresh login fail.
- Record model name, elapsed seconds from application log and request context. Do not report demo timing as inference.
- Scaling hypothesis: CPU inference likely limits throughput before SQLite for short quiz requests; validate with measured requests.

## Shutdown
After collecting evidence and confirming grading access requirements, stop EC2 to stop compute charges. Storage and other resources may still cost money; back up required data before terminating or deleting volumes. Check billing.

## AI disclosure
ChatGPT assisted with project scaffolding, implementation, test design and documentation. Review, run and revise the code, and record actual results. Deployment and live model inference are not yet verified.
