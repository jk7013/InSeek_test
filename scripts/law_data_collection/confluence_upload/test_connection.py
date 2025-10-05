# test_connection.py
import requests
import base64

username = "pjk900701@gmail.com"
api_token = "ATATT3xFfGF07HxY0E8o1B3S85CVRrbrEeLGdns7mzfKMgcWLjAZDw6CcoxGv9rzu2UTagtzbcuUMOC_EMUFQoVX6zKozSGb-m0NK0Vuh4sBlz9XeuiEwGDEdLv2UNXCGuB0ye3n8xDBfy1U0KLOzmizInwWgp752Jn-eEjRC55M=A58FEBCF"
base_url = "https://pjk900701.atlassian.net"

def test_basic_connection():
    """기본적인 연결을 테스트합니다."""
    print("=== Confluence 기본 연결 테스트 ===")
    
    # 1. 사용자 정보 확인
    print("\n1. 사용자 정보 확인 중...")
    headers = {
        'Authorization': f'Basic {base64.b64encode(f"{username}:{api_token}".encode()).decode()}',
        'Accept': 'application/json'
    }
    
    try:
        response = requests.get(f"{base_url}/wiki/rest/api/user/current", headers=headers)
        print(f"사용자 정보 응답: {response.status_code}")
        if response.status_code == 200:
            user_info = response.json()
            print(f"사용자: {user_info.get('displayName', 'Unknown')}")
            print(f"이메일: {user_info.get('email', 'Unknown')}")
        else:
            print(f"응답 내용: {response.text}")
    except Exception as e:
        print(f"사용자 정보 조회 실패: {e}")
    
    # 2. 스페이스 목록 확인
    print("\n2. 스페이스 목록 확인 중...")
    try:
        response = requests.get(f"{base_url}/wiki/rest/api/space", headers=headers)
        print(f"스페이스 목록 응답: {response.status_code}")
        if response.status_code == 200:
            spaces = response.json()
            print(f"사용 가능한 스페이스 수: {spaces.get('size', 0)}")
            for space in spaces.get('results', []):
                print(f"  - {space.get('key', 'Unknown')}: {space.get('name', 'Unknown')}")
        else:
            print(f"응답 내용: {response.text}")
    except Exception as e:
        print(f"스페이스 목록 조회 실패: {e}")
    
    # 3. 특정 스페이스 접근 테스트
    print("\n3. TEAM 스페이스 접근 테스트 중...")
    try:
        response = requests.get(f"{base_url}/wiki/rest/api/space/TEAM", headers=headers)
        print(f"TEAM 스페이스 응답: {response.status_code}")
        if response.status_code == 200:
            space_info = response.json()
            print(f"스페이스 이름: {space_info.get('name', 'Unknown')}")
            print(f"스페이스 키: {space_info.get('key', 'Unknown')}")
        else:
            print(f"응답 내용: {response.text}")
    except Exception as e:
        print(f"TEAM 스페이스 조회 실패: {e}")
    
    # 4. 간단한 콘텐츠 조회 테스트
    print("\n4. 간단한 콘텐츠 조회 테스트 중...")
    try:
        response = requests.get(f"{base_url}/wiki/rest/api/content?spaceKey=TEAM&limit=5", headers=headers)
        print(f"콘텐츠 조회 응답: {response.status_code}")
        if response.status_code == 200:
            content = response.json()
            print(f"콘텐츠 수: {content.get('size', 0)}")
            for item in content.get('results', [])[:3]:
                print(f"  - {item.get('title', 'Unknown')} (ID: {item.get('id', 'Unknown')})")
        else:
            print(f"응답 내용: {response.text}")
    except Exception as e:
        print(f"콘텐츠 조회 실패: {e}")

if __name__ == "__main__":
    test_basic_connection()


