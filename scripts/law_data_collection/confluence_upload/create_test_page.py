import requests
import base64
import os
from datetime import datetime

# Confluence 설정
CONFLUENCE_BASE_URL = os.getenv("CONFLUENCE_BASE_URL", "https://your-domain.atlassian.net")
CONFLUENCE_USERNAME = os.getenv("CONFLUENCE_USERNAME", "your-email@example.com")
CONFLUENCE_API_TOKEN = os.getenv("CONFLUENCE_API_TOKEN", "your-api-token-here")
CONFLUENCE_SPACE_KEY = os.getenv("CONFLUENCE_SPACE_KEY", "INSEEK")
PARENT_PAGE_ID = os.getenv("CONFLUENCE_PARENT_PAGE_ID", "11468801")  # 테스트용 폴더

def create_test_page():
    """테스트 페이지 생성"""
    
    # 인증 헤더
    auth_string = f"{CONFLUENCE_USERNAME}:{CONFLUENCE_API_TOKEN}"
    encoded_auth = base64.b64encode(auth_string.encode()).decode()
    
    headers = {
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'Authorization': f'Basic {encoded_auth}'
    }
    
    # 현재 시간으로 고유한 제목 생성
    current_time = datetime.now().strftime("%Y%m%d_%H%M%S")
    page_title = f"테스트 페이지 - {current_time}"
    
    # 페이지 내용
    page_content = f"""
<h1>🧪 테스트 페이지</h1>

<p><strong>생성 시간:</strong> {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
<p><strong>페이지 ID:</strong> {current_time}</p>

<h2>📋 테스트 내용</h2>
<ul>
    <li>Inseek 프로젝트 법령 데이터 수집 시스템 테스트</li>
    <li>Confluence API 연결 테스트</li>
    <li>페이지 생성 기능 테스트</li>
</ul>

<h2>✅ 테스트 결과</h2>
<p>이 페이지가 정상적으로 생성되었다면 모든 기능이 정상 작동하는 것입니다!</p>

<blockquote>
    <p><strong>참고:</strong> 이 페이지는 자동으로 생성된 테스트 페이지입니다.</p>
</blockquote>
"""
    
    # 페이지 생성 데이터
    data = {
        "type": "page",
        "title": page_title,
        "space": {"key": CONFLUENCE_SPACE_KEY},
        "body": {
            "storage": {
                "value": page_content,
                "representation": "storage"
            }
        },
        "ancestors": [{"id": PARENT_PAGE_ID}]
    }
    
    # API 호출
    url = f"{CONFLUENCE_BASE_URL}/wiki/rest/api/content"
    
    try:
        print(f"🚀 테스트 페이지 생성 중...")
        print(f"📄 제목: {page_title}")
        print(f"📁 부모 페이지 ID: {PARENT_PAGE_ID}")
        
        response = requests.post(url, json=data, headers=headers)
        response.raise_for_status()
        
        result = response.json()
        page_id = result['id']
        page_url = result['_links']['webui']
        
        print(f"✅ 테스트 페이지 생성 성공!")
        print(f"📋 페이지 ID: {page_id}")
        print(f"🔗 페이지 URL: {CONFLUENCE_BASE_URL}{page_url}")
        
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"❌ 테스트 페이지 생성 실패: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"📋 응답 내용: {e.response.text}")
        return False

if __name__ == "__main__":
    print("🧪 Confluence 테스트 페이지 생성기")
    print("=" * 50)
    
    success = create_test_page()
    
    if success:
        print("\n🎉 테스트 완료! Confluence에서 새 페이지를 확인해보세요.")
    else:
        print("\n💥 테스트 실패! 설정을 확인해주세요.")
