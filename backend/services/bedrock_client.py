"""
AWS Bedrock client — replaces direct Anthropic SDK.
All LLM calls go through here. Supports Claude 3.5 Sonnet and Haiku on Bedrock.
"""
import json
import logging
import boto3
from typing import List, Dict, Optional
from botocore.exceptions import ClientError
from config import settings

logger = logging.getLogger(__name__)


def _get_bedrock_client():
    return boto3.client(
        service_name="bedrock-runtime",
        region_name=settings.BEDROCK_REGION,
    )


def invoke_claude(
    messages: List[Dict[str, str]],
    system: str = "",
    model_id: Optional[str] = None,
    max_tokens: int = 1024,
    temperature: float = 0.7,
) -> str:
    """
    Invoke Claude on AWS Bedrock using the Messages API.
    Uses the converse() API for cleaner multi-turn support.
    """
    client   = _get_bedrock_client()
    model_id = model_id or settings.BEDROCK_MODEL_ID

    try:
        kwargs = {
            "modelId":    model_id,
            "messages":   messages,
            "inferenceConfig": {
                "maxTokens":   max_tokens,
                "temperature": temperature,
            },
        }
        if system:
            kwargs["system"] = [{"text": system}]

        response = client.converse(**kwargs)
        return response["output"]["message"]["content"][0]["text"]

    except ClientError as e:
        logger.error(f"Bedrock ClientError: {e}")
        raise RuntimeError(f"Bedrock invocation failed: {e}")


def invoke_claude_haiku(
    messages: List[Dict[str, str]],
    system: str = "",
    max_tokens: int = 512,
) -> str:
    """Cheaper/faster Haiku model for non-critical calls."""
    return invoke_claude(
        messages=messages,
        system=system,
        model_id=settings.BEDROCK_HAIKU_MODEL_ID,
        max_tokens=max_tokens,
        temperature=0.5,
    )


def query_knowledge_base(query: str, kb_id: Optional[str] = None) -> str:
    """
    Query a Bedrock Knowledge Base (RAG).
    Used for blood donation guidelines, NBTC rules, FAQs.
    """
    kb_id = kb_id or settings.BEDROCK_KB_ID
    if not kb_id:
        return ""

    client = boto3.client("bedrock-agent-runtime", region_name=settings.BEDROCK_REGION)

    try:
        response = client.retrieve_and_generate(
            input={"text": query},
            retrieveAndGenerateConfiguration={
                "type": "KNOWLEDGE_BASE",
                "knowledgeBaseConfiguration": {
                    "knowledgeBaseId": kb_id,
                    "modelArn": f"arn:aws:bedrock:{settings.BEDROCK_REGION}::foundation-model/{settings.BEDROCK_MODEL_ID}",
                },
            },
        )
        return response["output"]["text"]
    except Exception as e:
        logger.warning(f"Knowledge base query failed: {e}")
        return ""