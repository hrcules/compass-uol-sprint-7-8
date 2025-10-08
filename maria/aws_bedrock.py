
import json
import boto3
from tenacity import retry, stop_after_attempt, wait_exponential
from config import AWS_REGION, AWS_PROFILE, EMBEDDINGS_MODEL_ID, LLM_MODEL_ID

if AWS_PROFILE:
    session = boto3.Session(profile_name=AWS_PROFILE)
    bedrock_client = session.client("bedrock-runtime", region_name=AWS_REGION)
else:
    bedrock_client = boto3.client("bedrock-runtime", region_name=AWS_REGION)

@retry(
    stop=stop_after_attempt(3),  
    wait=wait_exponential(multiplier=1, min=2, max=10)  
)
def embed_texts(texts: list[str]) -> list[list[float]]:
    
    embeddings = []

    for text in texts:
        body = json.dumps({
            "inputText": text
        })

        response = bedrock_client.invoke_model(
            modelId=EMBEDDINGS_MODEL_ID,
            body=body,
            contentType="application/json",
            accept="application/json"
        )

        response_body = json.loads(response["body"].read())

        embedding = response_body.get("embedding", [])
        embeddings.append(embedding)

    return embeddings

@retry(
    stop=stop_after_attempt(3), 
    wait=wait_exponential(multiplier=1, min=2, max=10)  
)
def generate_text(prompt: str) -> str:
  
    body = json.dumps({
        "inputText": prompt,
        "textGenerationConfig": {
            "maxTokenCount": 3000,  
            "temperature": 0.7,  
            "topP": 0.95,  
            "stopSequences": []  
        }
    })

    response = bedrock_client.invoke_model(
        modelId=LLM_MODEL_ID,
        body=body,
        contentType="application/json",
        accept="application/json"
    )

    response_body = json.loads(response["body"].read())

    results = response_body.get("results", [])
    if results:
        return results[0].get("outputText", "").strip()

    return "Desculpe, não consegui gerar uma resposta."
