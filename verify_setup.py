import os
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.mgmt.resource.resources import ResourceManagementClient

load_dotenv()


# 1. Sign in using the az login session and no keys in the code

credential = DefaultAzureCredential()
client = ResourceManagementClient(credential, os.getenv("AZURE_SUBSCRIPTION_ID"))

# 2. Read the resource group name from the portal
rg = client.resource_groups.get(os.getenv("AZURE_RESOURCE_GROUP"))


print("Connected to Azure subscription:", os.getenv("AZURE_SUBSCRIPTION_ID"))
print("Resource group:", rg.name, "in location:", rg.location)

# 3. Check the Azure AI provider is registered in the subscription
provider =  client.providers.get("Microsoft.CognitiveServices")
print("Azure AI provider:", provider.registration_state)

print ("setup verification completed successfully.")