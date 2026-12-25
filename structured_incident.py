import os
from dotenv import load_dotenv
from azure.identity import AzureCliCredential, get_bearer_token_provider
from openai import AzureOpenAI

load_dotenv()
credential = AzureCliCredential()
token_provider = get_bearer_token_provider(
    credential, "https://cognitiveservices.azure.com/.default"
)

client = AzureOpenAI(
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"], 
    azure_ad_token_provider=token_provider,
    api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-10-21"),
)

DEPLOYMENT = os.environ["AZURE_OPENAI_DEPLOYMENT"]
from typing import Literal
from pydantic import BaseModel, ConfigDict

class Incident(BaseModel):
    model_config = ConfigDict(extra="forbid")
    service: str
    severity: Literal["Critical", "High", "Medium", "Low"]  
    summary: str
    recommendation: str

result = client.chat.completions.parse(
    model=DEPLOYMENT,
    messages=[
        {"role": "system", "content": "Extract a cloud incident record. Use only the supplied facts."},
        {"role": "user", "content": (
            "A non-production Azure Container Apps service has been down for 2 minnutes."
            "No impact reported"
            "Operations should check the metrics and logs for the service and restart it if necessary."
        )}
    ],
    response_format=Incident,
)

message =result.choices[0].message
if message.refusal:
    print("Model refused to answer:", message.refusal.reason)
elif message.parsed:
    incident = message.parsed
    print(incident.model_dump_json(indent=2))
    print("Validation severity:", incident.severity )
else:
    print("No structured output returned. inspect final response")