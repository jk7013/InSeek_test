import os
import requests
from dotenv import load_dotenv

# 환경변수 로드
load_dotenv()

base_url = "https://inseek.atlassian.net"
username = os.getenv("CONFLUENCE_USERNAME")
api_token = os.getenv("CONFLUENCE_API_TOKEN")
auth = (username, api_token)

print("=" * 60)
print("Confluence API 디버깅")
print("=" * 60)

print(f"Base URL: {base_url}")
print(f"Username: {username}")
print(f"API Token: {api_token[:20]}..." if api_token else "None")

# 1. 사용자 정보 확인
print("\n1. 사용자 정보 확인")
try:
    url = f"{base_url}/wiki/rest/api/user/current"
    response = requests.get(url, auth=auth)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        user_data = response.json()
        print(f"User: {user_data.get('displayName', 'Unknown')}")
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Error: {e}")

# 2. 스페이스 목록 확인
print("\n2. 스페이스 목록 확인")
try:
    url = f"{base_url}/wiki/rest/api/space"
    response = requests.get(url, auth=auth)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        spaces = response.json()
        print(f"Spaces: {[space['key'] for space in spaces.get('results', [])]}")
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Error: {e}")

# 3. 페이지 목록 확인
print("\n3. 페이지 목록 확인")
try:
    url = f"{base_url}/wiki/rest/api/content"
    params = {"spaceKey": "INSEEK", "limit": 10}
    response = requests.get(url, auth=auth, params=params)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        pages = data.get('results', [])
        print(f"Pages found: {len(pages)}")
        for page in pages[:5]:
            print(f"  - {page['id']}: {page['title']} ({page['type']})")
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Error: {e}")

# 4. 특정 페이지 ID 확인
print("\n4. 특정 페이지 ID 확인")
page_id = "11468801"
try:
    url = f"{base_url}/wiki/rest/api/content/{page_id}"
    response = requests.get(url, auth=auth)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        page_data = response.json()
        print(f"Page: {page_data.get('title', 'Unknown')}")
        print(f"Type: {page_data.get('type', 'Unknown')}")
        print(f"Space: {page_data.get('space', {}).get('key', 'Unknown')}")
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Error: {e}")

# 5. 페이지의 첨부파일 확인
print("\n5. 페이지의 첨부파일 확인")
try:
    url = f"{base_url}/wiki/rest/api/content/{page_id}/child/attachment"
    response = requests.get(url, auth=auth)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        attachments = data.get('results', [])
        print(f"Attachments: {len(attachments)}")
        for att in attachments[:3]:
            print(f"  - {att['title']} ({att['id']})")
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Error: {e}")




