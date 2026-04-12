"""Quick test: Azure OpenAI via LangChain using .env credentials."""

import os
from dotenv import dotenv_values

# Load .env (handles the typo'd var names manually)
env = dotenv_values(".env")

api_key = env.get("OPENAI_APT_KEY") or env.get("OPENAI_API_KEY")
base_url = env.get("OPENAI_BASE_URL", "").rstrip("/")
api_version = env.get("OPENAI_API_VERSION", "2024-08-01-preview")
deployment = env.get("OPENAI_DEPLOYEMENT_NAME") or env.get("OPENAI_DEPLOYMENT_NAME")

print(f"Base URL   : {base_url}")
print(f"API Version: {api_version}")
print(f"Deployment : {deployment}")
print(f"Key present: {'yes' if api_key else 'NO - missing!'}")
print()

if not all([api_key, base_url, deployment]):
    raise SystemExit("Missing required env vars — check .env")

from langchain_openai import AzureChatOpenAI

llm = AzureChatOpenAI(
    azure_endpoint=base_url,
    azure_deployment=deployment,
    api_key=api_key,
    api_version=api_version,
    temperature=0,
    max_tokens=64,
)

print("Sending test message...")
response = llm.invoke("Reply with exactly: 'Model is working.'")
print(f"Response: {response.content}")
