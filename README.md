
# QuizCloud AI

## 1. Project Proposal

### Problem Statement

Students preparing for computer science examinations often spend significant time reviewing lecture notes and manually creating practice questions. This makes studying time-consuming and can make it difficult to identify important concepts.

QuizCloud AI is a cloud-based study assistant that allows students to convert their course notes into practice quizzes using an open-weight artificial intelligence model.

### Target Users

The primary users are college and university students preparing for examinations, reviewing technical concepts, or practicing questions based on their course materials.

### Example Workflow

A student studying database management systems enters a lesson containing information about relational databases, primary keys, foreign keys, and SQL.

QuizCloud AI generates three practice questions, corresponding answers, and supporting passages retrieved directly from the original lesson.

The student reviews the generated content, saves the quiz, and retrieves it during a future study session.

An administrator manages student accounts and controls access to the application.

### Why Cloud Computing?

AWS provides centralized computing resources for hosting the application, running the AI model, and storing student data.

Without cloud hosting, students would need to install the model locally, maintain their own computing environment, and provide sufficient processing power and memory.

The cloud deployment centralizes these responsibilities and allows authorized users to access the application while the server is running.

## 2. Application Features

- Administrator and student authentication.
- One-time administrator account initialization.
- Password hashing and secure session handling.
- Administrator-controlled student account creation and deletion.
- AI-powered practice quiz generation.
- Three questions with answers and supporting passages.
- Structured JSON model responses.
- Sentence-based supporting evidence retrieval.
- Persistent quiz storage.
- Server-side quiz ownership validation.
- Server-side role-based access control.
- Session invalidation following account deletion.
- Model name and generation time displayed with each quiz.

## 3. System Architecture

```mermaid
flowchart TD
    A[Administrator Browser]
    B[Student Browser]

    A --> C[Encrypted SSH Tunnel]
    B --> C

    subgraph AWS["AWS EC2 - Ubuntu 24.04"]
        C --> D["Flask and Waitress<br/>127.0.0.1:5000"]

        D --> E[Authentication and Authorization]
        E --> F[Quiz Generation and Validation]

        F --> G["Private vLLM Docker Container<br/>127.0.0.1:8000"]
        G --> H["Qwen2.5-0.5B-Instruct"]
        G --> F

        E --> I["SQLite Database"]
        F --> I

        I --> J["Persistent EBS Storage"]
    end

    F --> D
    D --> C
```

### Architecture Components

| Component | Technology | Responsibility |
|---|---|---|
| Frontend | HTML, CSS, Jinja2 | Login, dashboards and quiz presentation |
| Application backend | Python, Flask | Business logic and authentication |
| Application server | Waitress | Serves the web application |
| AI inference server | vLLM | Processes model inference requests |
| AI model | Qwen2.5-0.5B-Instruct | Generates questions and answers |
| Database | SQLite | Stores accounts, drafts and saved quizzes |
| Container runtime | Docker | Runs the vLLM inference server |
| Cloud infrastructure | AWS EC2 | Hosts application and inference services |
| Persistent storage | AWS EBS | Retains application and database files |
| Network security | AWS Security Group and SSH | Restricts external access |
| Version control | Git and GitHub | Source code and development history |

### Request Flow

1. The user connects to the application through an encrypted SSH tunnel.
2. Flask validates the user's authenticated session.
3. The student submits a lesson.
4. Python divides the lesson into numbered source sentences.
5. Flask sends the numbered lesson to the private vLLM endpoint.
6. The AI model generates three questions, answers and supporting sentence identifiers.
7. Flask validates the structured response.
8. Supporting passages are retrieved directly from the original lesson.
9. The generated quiz is displayed for review.
10. The student saves the quiz to SQLite.
11. Future retrieval requests are validated against the quiz owner's identity.

### Network Accessibility

| Endpoint | Accessibility |
|---|---|
| EC2 SSH port 22 | Restricted to authorized operator IP |
| Application port 5000 | Localhost only, accessed through SSH tunnel |
| vLLM port 8000 | Private localhost endpoint |
| SQLite database | Local filesystem only |

The AI inference endpoint and database are not exposed to the public internet.

A public HTTPS reverse proxy was not deployed for this prototype.

## 4. AWS Cloud Resources

The prototype was deployed and tested using the following AWS configuration.

| Resource | Configuration |
|---|---|
| AWS Region | us-east-1 |
| EC2 instance type | m7i.xlarge |
| Operating system | Ubuntu 24.04 LTS |
| Architecture | x86_64 |
| Virtual CPUs | 4 |
| Memory | 16 GiB |
| Storage | 30 GiB encrypted gp3 EBS |
| AI inference | CPU-based vLLM |
| GPU | Not required |
| Security group | SSH restricted to operator IP |
| Model | Qwen/Qwen2.5-0.5B-Instruct |
| vLLM version | 0.35.0 |
| Python version | 3.12.3 |

### Resource Selection

The EC2 instance was selected to provide sufficient memory and CPU instruction support for running the vLLM CPU container alongside the Flask application.

The instance supports advanced CPU instructions, including AVX-512 and AMX, which are useful for compatible CPU inference workloads.

The selected model contains approximately 0.5 billion parameters, making it more suitable for CPU inference than larger language models.

Persistent EBS storage retains the SQLite database, application files, Docker image and downloaded model files.

### Cost and Free-Tier Considerations

The selected m7i.xlarge instance is a billable EC2 resource.

AWS promotional credits were available in the account. The estimated EC2 compute rate displayed during configuration was $0.2016 per hour, excluding additional storage and networking charges.

Promotional credits do not automatically establish compliance with the course's free-tier resource requirement. Instructor approval or confirmation of eligibility is required for this configuration.

Resources should only remain running during deployment, testing and demonstration.

## 5. Repository Structure

```text
quizcloud-ai/
|
|-- app.py
|-- setup_admin.py
|-- requirements.txt
|-- README.md
|-- .env.example
|-- .gitignore
|-- .dockerignore
|
|-- deployment/
|   |-- Dockerfile
|   |-- compose.yaml
|
|-- static/
|   |-- style.css
|
|-- templates/
|   |-- base.html
|   |-- login.html
|   |-- admin.html
|   |-- dashboard.html
|   |-- quiz.html
|
|-- tests/
    |-- test_app.py
```

The runtime database, environment configuration, virtual environment and private SSH keys are excluded from Git.

The deployment directory contains optional application container configuration. The verified AWS deployment uses a native Python application process and a separate vLLM Docker container.

## 6. Local Development Setup

### Windows PowerShell

Clone the repository:

```powershell
git clone https://github.com/Emmacua/quizcloud-ai.git
cd quizcloud-ai
```

Create a Python virtual environment:

```powershell
python -m venv .venv
```

Install dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Create the environment configuration:

```powershell
Copy-Item .env.example .env
```

Configure local demo mode in `.env`:

```env
DEMO_MODE=1
DATABASE=data/quizcloud.db
MODEL_URL=http://127.0.0.1:8000/v1
MODEL_NAME=Qwen/Qwen2.5-0.5B-Instruct
SECRET_KEY=REPLACE_WITH_RANDOM_SECRET
COOKIE_SECURE=0
```

Generate a random secret using:

```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
```

Replace the secret placeholder with the generated value.

Initialize the administrator:

```powershell
.\.venv\Scripts\python.exe setup_admin.py
```

Start the application:

```powershell
.\.venv\Scripts\python.exe app.py
```

Open:

```text
http://localhost:5000
```

Demo mode produces deterministic placeholder output and does not perform real AI inference.

## 7. AWS Deployment Instructions

The following configuration was successfully used for the AWS deployment.

### Step 1: Launch an EC2 Instance

Configure an Ubuntu 24.04 LTS x86_64 instance with sufficient memory and storage.

The tested instance type was m7i.xlarge with 30 GiB of encrypted gp3 EBS storage.

Confirm resource eligibility and instructor approval before launching billable resources.

Configure the security group to allow SSH port 22 only from the authorized operator's IP address.

Do not expose ports 5000 or 8000.

### Step 2: Connect to EC2

```bash
ssh -i "YOUR_KEY.pem" ubuntu@YOUR_EC2_PUBLIC_DNS
```

### Step 3: Install System Dependencies

```bash
sudo apt update

sudo apt install -y \
  git \
  python3-pip \
  python3-venv \
  curl \
  docker.io

sudo systemctl enable --now docker
```

Verify Docker:

```bash
sudo docker --version
```

### Step 4: Clone the Application

```bash
git clone https://github.com/Emmacua/quizcloud-ai.git

cd quizcloud-ai
```

### Step 5: Configure Python

```bash
python3 -m venv .venv

source .venv/bin/activate

pip install --upgrade pip

pip install -r requirements.txt
```

Run automated testing:

```bash
python -m py_compile app.py

python -m pytest -v
```

### Step 6: Download the vLLM CPU Image

```bash
sudo docker pull vllm/vllm-openai-cpu:latest-x86_64
```

The tested image reported vLLM version 0.35.0.

The latest tag may change. The image digest recorded during the deployment was:

```text
sha256:5af55dea0e78377c16e1c54d328e6a39134d62ea6c88374fd6bebe2918977a35
```

### Step 7: Start the Private vLLM Server

```bash
sudo docker run -d \
  --name quizcloud-vllm \
  --shm-size=4g \
  -p 127.0.0.1:8000:8000 \
  -v "$HOME/.cache/huggingface:/root/.cache/huggingface" \
  -e VLLM_CPU_KVCACHE_SPACE=2 \
  vllm/vllm-openai-cpu:latest-x86_64 \
  --model Qwen/Qwen2.5-0.5B-Instruct \
  --dtype bfloat16 \
  --max-model-len 4096 \
  --max-num-seqs 2 \
  --enforce-eager
```

Verify container status:

```bash
sudo docker ps
```

Monitor startup:

```bash
sudo docker logs -f quizcloud-vllm
```

After startup completes, press Ctrl+C to exit the log viewer. This does not stop the container.

Verify model availability:

```bash
curl http://127.0.0.1:8000/v1/models
```

The response should include:

```text
Qwen/Qwen2.5-0.5B-Instruct
```

### Step 8: Configure Application Environment

Create the environment file:

```bash
cp .env.example .env
nano .env
```

Configure:

```env
DEMO_MODE=0
DATABASE=data/quizcloud.db
MODEL_URL=http://127.0.0.1:8000/v1
MODEL_NAME=Qwen/Qwen2.5-0.5B-Instruct
SECRET_KEY=REPLACE_WITH_RANDOM_SECRET
COOKIE_SECURE=0
```

Generate a secret:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Replace the secret placeholder with the generated value.

Restrict environment file permissions:

```bash
chmod 600 .env
```

COOKIE_SECURE is disabled for the local HTTP endpoint accessed through the encrypted SSH tunnel. A future public HTTPS deployment should enable secure cookies and use a valid TLS certificate.

Never commit the actual environment file or credentials to GitHub.

### Step 9: Initialize Administrator Account

Run:

```bash
python setup_admin.py
```

Enter an administrator username and password when prompted.

The password must contain at least eight characters.

The password is hashed before storage.

Running the setup command again after administrator creation returns:

```text
Admin already exists.
```

This behavior was verified on the AWS deployment.

### Step 10: Start the Web Application

```bash
waitress-serve --listen=127.0.0.1:5000 --call app:create_app
```

Expected output:

```text
INFO:waitress:Serving on http://127.0.0.1:5000
```

### Step 11: Establish the SSH Tunnel

Open a separate terminal on the local computer:

```bash
ssh -i "YOUR_KEY.pem" -N -L 5000:127.0.0.1:5000 ubuntu@YOUR_EC2_PUBLIC_DNS
```

Keep the SSH tunnel running.

Open the application in a browser:

```text
http://localhost:5000
```

The localhost address is forwarded through SSH to the application running on AWS.

## 8. Application Usage

### Administrator Workflow

1. Sign in using the administrator credentials.
2. Enter a student username and password.
3. Select Create account.
4. Verify the account appears in the student list.
5. Delete student accounts when access is no longer required.

### Student Workflow

1. Open a separate browser or incognito session.
2. Sign in using the student credentials.
3. Paste a lesson into the study dashboard.
4. Select Generate quiz.
5. Review the generated questions, answers and supporting passages.
6. Select Save quiz.
7. Return to the dashboard.
8. Retrieve the saved quiz.
9. Log out when finished.

### Example Lesson

A database management system (DBMS) is software used to store, organize, retrieve, and manage data. A relational database stores information in tables consisting of rows and columns. A primary key uniquely identifies each record in a table. A foreign key establishes a relationship between two tables. Structured Query Language (SQL) is used to retrieve, insert, update, and delete data. Database normalization reduces data redundancy and improves data integrity. An index improves the speed of data retrieval operations.

### Example Generated Question

Question:

What is a primary key in a table?

Answer:

It uniquely identifies each record in a table.

Supporting passage:

A primary key uniquely identifies each record in a table.

This example was generated by the deployed model during AWS testing.

## 9. AI Model Integration

The application communicates with the vLLM OpenAI-compatible endpoint:

```text
http://127.0.0.1:8000/v1/chat/completions
```

Model configuration:

| Setting | Value |
|---|---|
| Model | Qwen/Qwen2.5-0.5B-Instruct |
| Data type | bfloat16 |
| Maximum model context | 4096 tokens |
| Maximum concurrent sequences | 2 |
| Maximum generated tokens | 768 |
| Temperature | 0.0 |
| KV cache allocation | 2 GiB |
| Output format | Structured JSON |

The application requests exactly three objects using the following fields:

```json
[
  {
    "question": "What is a primary key?",
    "answer": "It uniquely identifies each record.",
    "evidence_id": 3
  }
]
```

The example shows one object for illustration. Actual accepted responses must contain exactly three objects.

The application validates:

- Successful model response.
- Complete response termination.
- Valid JSON structure.
- Exactly three questions.
- Nonempty questions and answers.
- Valid supporting sentence identifiers.
- Absence of duplicate questions.

Invalid or incomplete responses are rejected without saving a quiz.

## 10. Database Design

SQLite stores the application data on the EC2 instance's persistent EBS volume.

### Users Table

| Field | Purpose |
|---|---|
| id | Unique user identifier |
| username | Unique login name |
| password | Hashed password |
| role | Administrator or regular user |

### Drafts Table

| Field | Purpose |
|---|---|
| id | Unique draft identifier |
| owner | Associated user |
| lesson | Original lesson |
| result | Generated quiz |
| model | Model used |
| elapsed | Generation time |

### Quizzes Table

| Field | Purpose |
|---|---|
| id | Unique saved quiz identifier |
| owner | Associated user |
| lesson | Original lesson |
| result | Saved questions and answers |
| model | Model used |
| elapsed | Generation time |

Foreign key constraints associate quizzes and drafts with their owners.

Deleting a student account removes the associated drafts and saved quizzes through cascading deletion.

## 11. Security Implementation

The application implements the following security controls:

- Password hashing using Werkzeug.
- Parameterized SQL queries.
- Session-based authentication.
- Server-side administrator role validation.
- Server-side quiz ownership checks.
- Cross-Site Request Forgery (CSRF) protection.
- HTTP-only session cookies.
- SameSite cookie protection.
- Authentication checks before AI generation.
- Authentication checks before quiz retrieval.
- Database-backed user validation on each request.
- Session invalidation after account deletion.
- Private AI inference endpoint.
- Restricted SSH access.
- Environment-based secret configuration.

Regular students cannot access the administrator dashboard or execute administrator-only account management routes.

Users cannot retrieve quizzes belonging to another account by modifying a quiz identifier in the browser URL.

The repository excludes sensitive runtime files, including `.env`, database files and private SSH keys.

These controls support the prototype requirements but do not represent a comprehensive production security audit.

## 12. Deployment Verification Results

Testing was performed on the AWS-hosted application on December 15, 2026.

| Test | Observed Result | Status |
|---|---|---|
| Initial administrator creation | Administrator account created | PASS |
| Existing administrator detection | Admin already exists | PASS |
| Administrator creates student | Student appears in account list | PASS |
| Separate student browser session | Student signs in through incognito browser | PASS |
| Real AI generation | Three questions generated through vLLM | PASS |
| Answer accuracy | Three correct answers in final database lesson test | PASS |
| Supporting passage accuracy | Three exact source passages | PASS |
| Supporting passage relevance | Three relevant passages in final database lesson test | PASS |
| Save generated quiz | Quiz appears on student dashboard | PASS |
| Retrieve saved quiz | Saved content displayed | PASS |
| Logout | Redirected to login page | PASS |
| Generation after logout | POST request redirected to login | PASS |
| Student administrator dashboard access | HTTP 403 Forbidden | PASS |
| Direct unauthorized account creation POST | HTTP 403 Forbidden | PASS |
| Saved quiz retrieval after latest restart | Previously saved quiz successfully retrieved | PASS |
| Cross-user quiz access | HTTP 404 Not Found | PASS |
| Administrator deletes student | Account removed from dashboard | PASS |
| Deleted student session | Login page displayed after deletion test | PASS |
| Deleted credentials | Invalid username or password | PASS |
| Unaffected student data | Other student's saved quiz remains available | PASS |
| Application restart | Waitress restarted successfully | PASS |
| Private model endpoint | Bound to localhost | PASS |
| Model and inference timing | Displayed with generated results | PASS |

The unauthorized generation test submitted a POST request after logout. The browser followed the server's authentication redirect and returned the login page with a final HTTP status of 200.

## 13. Automated Testing

The repository contains an automated workflow test.

Run:

```bash
python -m pytest -v
```

Final local Windows result:

```text
tests/test_app.py::test_workflow PASSED
1 passed in 1.12s
```

Final AWS Ubuntu result:

```text
tests/test_app.py::test_workflow PASSED
1 passed in 0.83s
```

Python syntax validation also completed without errors.

The automated workflow test uses demo mode. Real model generation was verified separately through the AWS-hosted application.

## 14. Performance Measurements

### Test Environment

- AWS EC2 m7i.xlarge.
- Four virtual CPUs.
- 16 GiB RAM.
- CPU-based vLLM inference.
- Qwen2.5-0.5B-Instruct.
- Single interactive quiz requests.

### Application Generation Measurements

| Implementation | Test Input | Observed Time | Result |
|---|---|---|---|
| Initial prompt-based generation | Cloud computing lesson | 46.367 seconds | Incomplete output and unsupported evidence |
| Structured JSON generation | Cloud computing lesson | 18.717 seconds | Three questions; one weak supporting passage |
| Sentence-based evidence retrieval | Database lesson | 13.419 seconds | Three correct questions and relevant passages |
| Saved database quiz | Database lesson | 13.236 seconds | Successful saved result |

The application measures elapsed time using Python's `time.perf_counter()`.

The measured interval includes request preparation, the vLLM request, model response generation and application-side validation. It excludes the student's manual review and save operation.

The observed generation time decreased from 46.367 seconds to 13.419 seconds, approximately 71.1 percent.

However, these measurements represent individual requests, and the final implementation was tested using a different lesson. They should not be interpreted as a controlled benchmark or guaranteed performance improvement.

### Direct vLLM Endpoint Measurement

A separate direct model request was executed during deployment.

| Metric | Observed Value |
|---|---|
| Model | Qwen/Qwen2.5-0.5B-Instruct |
| Prompt tokens | 40 |
| Generated tokens | 143 |
| Total tokens | 183 |
| Request duration | 30.818 seconds |
| Effective output rate | Approximately 4.64 tokens/second |

This rate represents generated tokens divided by total request duration, rather than isolated model decoding throughput.

## 15. Evidence-Based Design Decision

### Initial Problem

The original implementation asked the model to generate questions, answers and supporting passages as unrestricted text.

During AWS testing, the model produced incomplete output and supporting passages that were not present in the original lesson.

### First Improvement: Structured JSON

The application was revised to request structured JSON output.

A JSON schema was supplied to vLLM to enforce three question objects with the required fields.

This improved output completeness and made the response easier to validate.

However, the model could still rewrite or incorrectly reproduce supporting passages.

### Second Improvement: Sentence-Based Evidence Retrieval

The application was revised again to divide the original lesson into numbered sentences.

Instead of asking the model to reproduce a supporting passage, the application requests a supporting sentence identifier.

Python then retrieves the corresponding sentence directly from the original lesson.

This approach provides the following benefits:

- Supporting passages are retrieved from the original input.
- The model generates less repeated source text.
- Supporting sentence identifiers can be validated.
- Invalid identifiers are rejected.
- The application can preserve original source wording.

### Observed Result

A database lesson that previously failed supporting evidence validation was successfully processed after the sentence-based retrieval implementation.

The final test produced three correct questions, three exact supporting passages and three relevant supporting passages.

This supports the decision to separate AI-generated content from deterministic evidence retrieval.

## 16. Scalability and Limitations

### Expected Scalability Bottleneck

If twenty times as many requests arrived simultaneously, the vLLM inference service would likely become the first major bottleneck.

The prototype uses CPU-based inference with four virtual CPUs and a maximum of two concurrent model sequences.

Additional requests could experience queuing and longer response times.

SQLite may also become a bottleneck under sustained concurrent database writes, although quiz generation is expected to be more computationally expensive for the current workload.

This is a design hypothesis based on the deployed configuration and observed single-request timings. A concurrent load test has not been performed.

### Current Limitations

- The small model may generate inaccurate answers.
- Exact supporting passage retrieval does not guarantee semantic relevance.
- Sentence splitting uses basic punctuation and newline rules.
- Long or complex lessons may exceed the model's effective context capacity.
- CPU inference is slower than suitable GPU inference for many workloads.
- SQLite is appropriate for a small prototype but has concurrent write limitations.
- The application currently requires an SSH tunnel.
- Public HTTPS access has not been implemented.
- The selected EC2 instance is billable and course resource eligibility requires confirmation.

### Future Improvements

- Semantic validation of answers and supporting passages.
- Improved sentence segmentation.
- Additional quiz formats and difficulty levels.
- Larger or more capable open-weight models.
- Request queuing and rate limiting.
- PostgreSQL for larger multi-user workloads.
- Public HTTPS access through a secure reverse proxy.
- Automated monitoring and concurrent load testing.

## 17. Development History

The project was developed through incremental implementation, deployment, testing and revision.

| Commit | Description |
|---|---|
| 1df1608 | Implement QuizCloud AI application with authentication and automated testing |
| 0af514e | Improve AI quiz generation and supporting evidence validation |
| 6f1cd09 | Enforce structured JSON output using vLLM |
| 696c902 | Implement sentence-based supporting evidence retrieval |

The commit history documents the progression from the initial application to the tested AI-integrated prototype.

## 18. Resource Shutdown Instructions

After completing the demonstration and confirming grading access requirements, shut down resources to avoid unnecessary charges.

### Stop the Application

Press Ctrl+C in the terminal running Waitress.

### Stop the Model Container

```bash
sudo docker stop quizcloud-vllm
```

### Close the SSH Tunnel

Press Ctrl+C in the local terminal running the SSH tunnel.

### Stop the EC2 Instance

1. Open the AWS Management Console.
2. Navigate to EC2 Instances.
3. Select the QuizCloud-AI instance.
4. Choose Instance state.
5. Select Stop instance.
6. Verify that the instance reaches the Stopped state.

Stopping the instance stops its normal compute charges. EBS storage and other retained billable resources may continue to incur charges.

Review AWS Billing and Cost Management to verify resource usage.

Do not terminate the instance until required evidence and data have been preserved and grading access requirements have been confirmed.

### Restart the Deployment Later

Start the EC2 instance from the AWS console.

Check whether its public DNS or IP address has changed.

Reconnect using SSH and run:

```bash
sudo systemctl start docker

sudo docker start quizcloud-vllm

cd ~/quizcloud-ai

source .venv/bin/activate

waitress-serve --listen=127.0.0.1:5000 --call app:create_app
```

Reestablish the SSH tunnel using the current EC2 public DNS.

## 19. AI Usage Disclosure

ChatGPT was used throughout the development of QuizCloud AI to assist with:

- Project planning and architecture design.
- Application scaffolding and implementation.
- Flask authentication and authorization.
- SQLite database design.
- AWS EC2 deployment guidance.
- Docker and vLLM configuration.
- Prompt engineering.
- Structured JSON schema implementation.
- Supporting evidence validation.
- Debugging and troubleshooting.
- Automated test development.
- Documentation and performance analysis.

AI-generated suggestions were reviewed, implemented, executed and revised during local and AWS testing.

The project also uses the open-weight Qwen2.5-0.5B-Instruct model as its runtime AI component.

The documented deployment observations and performance measurements were collected from the running application and model server.

## 20. Conclusion

QuizCloud AI demonstrates a cloud-based study assistant integrating a web application, persistent database, authentication system and privately hosted open-weight AI model.

The deployed prototype successfully generates practice quizzes from student-provided lessons, retrieves supporting passages directly from source material and allows authorized users to save and retrieve their work.

Iterative testing identified limitations in the original AI output. Structured JSON generation and sentence-based evidence retrieval improved the reliability of the demonstrated workflow.

The project illustrates how cloud infrastructure, application security, persistent storage and AI inference can work together to solve a practical educational problem.
