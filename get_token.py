import requests

# 1. Store Details
STORE_NAME = "fyp-ai-agent"
# Client ID aur Secret ko dhyan se check karein
CLIENT_ID = #"86c8133ded19ea2365efd8865b3f8749"
CLIENT_SECRET = #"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"

url = f"https://{STORE_NAME}.myshopify.com/admin/oauth/access_token"

# Request Payload
payload = {
    "client_id": CLIENT_ID,
    "client_secret": CLIENT_SECRET,
    "grant_type": "client_credentials"
}

headers = {
    "Content-Type": "application/x-www-form-urlencoded"
}

print(f"Connecting to Shopify: {url}...")

try:
    # POST request bhej rahe hain
    response = requests.post(url, data=payload, headers=headers)

    if response.status_code == 200:
        access_token = response.json().get("access_token")
        print("\n✅ SUCCESS! Aapka Access Token ye raha:")
        print("="*50)
        print(access_token)
        print("="*50)
    else:
        print(f"\n❌ Error {response.status_code}:")
        print(response.text) # Agar abhi bhi error aye to yahan waja likhi hogi
except Exception as e:
    print(f"Network error: {e}")