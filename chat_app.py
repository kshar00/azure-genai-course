import os
from dotenv import load_dotenv
from azure.identity import AzureCliCredential, get_bearer_token_provider
from openai import AzureOpenAI, BadRequestError

from safe_assistant import SAFETY_RULES, validate_input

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

Deployment = os.environ["AZURE_OPENAI_DEPLOYMENT"]

system_prompt = os.getenv("CHAT_SYSTEM_PROMPT", "You are an Azure support assistant.")
system_prompt = f"{system_prompt} {SAFETY_RULES}"
max_tokens = int(os.getenv("CHAT_MAX_TOKENS", 180))
temperature = float(os.getenv("CHAT_TEMPERATURE", 0.2)) 
messages = [{"role": "system", "content": system_prompt}]
print("Azure chat ready. Type exit to quit")

while True:
    question = input("You: ").strip()
    if question.lower() in {"exit", "quit"}:
        break
    if not question:
        continue
    warning = validate_input(question)
    if warning:
        print("Assistant:", warning)
        continue
    messages.append({"role": "user", "content": question})
    try:
        reply = client.chat.completions.create(
            model=Deployment,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
        ).choices[0].message.content or ""
    except BadRequestError as exc:
        messages.pop() # Do not retain a failed user turn
        if "content_filter" in str(exc).lower():
            print("Assistant: This request cannot be processed under the safety policy.")
        else:
            print("Assistant: The request was rejected. Check the request settings.")
        continue
    except Exception as exc:
        messages.pop() # Do not retain a failed user turn
        print("Request failed:", type(exc).__name__)
        continue
    messages.append({"role": "assistant", "content": reply})
    print("Assistant:", reply)
    print("stored messages:", len(messages))
    