# check_spaces.py
import requests
import base64
import os

username = os.getenv("CONFLUENCE_USERNAME", "your-email@example.com")
api_token = os.getenv("CONFLUENCE_API_TOKEN", "your-api-token-here")
base_url = os.getenv("CONFLUENCE_BASE_URL", "https://your-domain.atlassian.net")

headers = {
    'Authorization': f'Basic {base64.b64encode(f"{username}:{api_token}".encode()).decode()}'
}

response = requests.get(f"{base_url}/wiki/rest/api/space?limit=50", headers=headers)
spaces = response.json()

print("사용 가능한 스페이스:")
for space in spaces['results']:
    print(f"키: {space['key']} | 이름: {space['name']}")
