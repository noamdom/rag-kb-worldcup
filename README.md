# World Cup RAG Assistant

Flask app that answers World Cup questions using AWS Bedrock Knowledge Base + Claude.

## Prerequisites

- Python 3.11+
- AWS account with Bedrock Knowledge Base already created
- Docker (for containerized deployment)

## .env file

Create a `.env` file (never commit this):

```
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret

BEDROCK_KB_ID=your_kb_id
BEDROCK_DS_ID=your_data_source_id

S3_BUCKET=your_bucket_name
S3_PREFIX=data

CLAUDE_MODEL_ID=us.anthropic.claude-3-5-sonnet-20241022-v2:0
```

---

## Run locally (without Docker)

```bash
pip install -r requirements.txt
python app.py
```

Open [http://localhost:5000](http://localhost:5000)

---

## Run locally (with Docker)

```bash
docker build --platform linux/amd64 -t <your-dockerhub-user>/rag-kb-worldcup .
docker run --env-file .env -p 5000:5000 <your-dockerhub-user>/rag-kb-worldcup
```

---

## Deploy to EC2

### 1. Local machine — build and push image (Apple Silicon)

```bash
docker buildx build --platform linux/amd64 -t <your-dockerhub-user>/rag-kb-worldcup . --push
```

### 2. EC2 — install Docker (Ubuntu)

```bash
sudo apt update && sudo apt install -y docker.io
sudo usermod -aG docker $USER   # allow running docker without sudo (re-login after)
```

### 3. EC2 — create the .env file

```bash
nano .env   # paste your env values, save with Ctrl+X
```

### 4. EC2 — pull and run

```bash
docker pull <your-dockerhub-user>/rag-kb-worldcup
docker run -d --env-file .env -p 80:5000 <your-dockerhub-user>/rag-kb-worldcup
```

App is now available at `http://<ec2-public-ip>`

---

## API

```bash
curl -X POST http://localhost:5000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Who won the 2018 World Cup?"}'
```
