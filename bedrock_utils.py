import os
import time
import boto3
from dotenv import load_dotenv

load_dotenv()

_runtime_client = None
_agent_client = None


def _get_runtime_client():
    global _runtime_client
    if _runtime_client is None:
        _runtime_client = boto3.client(
            "bedrock-agent-runtime",
            region_name=os.getenv("AWS_REGION"),
            aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
            aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
        )
    return _runtime_client


def _get_agent_client():
    global _agent_client
    if _agent_client is None:
        _agent_client = boto3.client(
            "bedrock-agent",
            region_name=os.getenv("AWS_REGION"),
            aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
            aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
        )
    return _agent_client


def ask(question: str) -> dict:
    """Retrieve relevant chunks from the KB and generate an answer via Claude."""
    region = os.getenv("AWS_REGION")
    kb_id = os.getenv("BEDROCK_KB_ID")
    model_id = os.getenv("CLAUDE_MODEL_ID")
    # Cross-region inference profiles (e.g. "us.anthropic.claude-...")
    # use a different ARN format than plain foundation models.
    if model_id.startswith(("us.", "eu.", "ap.")):
        model_arn = f"arn:aws:bedrock:{region}:aws:inference-profile/{model_id}"
    else:
        model_arn = f"arn:aws:bedrock:{region}::foundation-model/{model_id}"

    prompt_template = (
        "You are a World Cup assistant. Answer ONLY using the retrieved documents below. "
        "If the answer is not found in the documents, reply exactly: "
        "'I don't have information about that in my knowledge base.'\n\n"
        "$search_results$"
    )
    print(f"Sending question to Bedrock: {question}")

    response = _get_runtime_client().retrieve_and_generate(
        input={"text": question},
        retrieveAndGenerateConfiguration={
            "type": "KNOWLEDGE_BASE",
            "knowledgeBaseConfiguration": {
                "knowledgeBaseId": kb_id,
                "modelArn": model_arn,
                "generationConfiguration": {
                    "promptTemplate": {
                        "textPromptTemplate": prompt_template,
                    }
                },
            },
        },
    )

    answer = response["output"]["text"]

    sources = []
    for citation in response.get("citations", []):
        for ref in citation.get("retrievedReferences", []):
            location = ref.get("location", {})
            s3 = location.get("s3Location", {})
            uri = s3.get("uri", "")
            if uri:
                sources.append(uri)

    return {"answer": answer, "sources": list(dict.fromkeys(sources))}


def sync_knowledge_base() -> dict:
    """Start an ingestion job and block until it completes or fails."""
    kb_id = os.getenv("BEDROCK_KB_ID")
    ds_id = os.getenv("BEDROCK_DS_ID")
    client = _get_agent_client()

    job = client.start_ingestion_job(
        knowledgeBaseId=kb_id,
        dataSourceId=ds_id,
    )
    job_id = job["ingestionJob"]["ingestionJobId"]

    while True:
        result = client.get_ingestion_job(
            knowledgeBaseId=kb_id,
            dataSourceId=ds_id,
            ingestionJobId=job_id,
        )
        status = result["ingestionJob"]["status"]
        print(f"Ingestion job status: {status}")

        if status == "COMPLETE":
            return {"status": "complete"}
        if status == "FAILED":
            reasons = result["ingestionJob"].get("failureReasons", [])
            return {"status": "failed", "reason": reasons[0] if reasons else "unknown"}

        time.sleep(3)