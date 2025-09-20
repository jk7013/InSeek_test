# check_folder_id.py
import requests
import base64
import json

username = "pjk900701@gmail.com"
api_token = "ATATT3xFfGF07HxY0E8o1B3S85CVRrbrEeLGdns7mzfKMgcWLjAZDw6CcoxGv9rzu2UTagtzbcuUMOC_EMUFQoVX6zKozSGb-m0NK0Vuh4sBlz9XeuiEwGDEdLv2UNXCGuB0ye3n8xDBfy1U0KLOzmizInwWgp752Jn-eEjRC55M=A58FEBCF"
base_url = "https://pjk900701.atlassian.net"
space_key = "TEAM"  # 공공행정 스페이스

headers = {
    'Authorization': f'Basic {base64.b64encode(f"{username}:{api_token}".encode()).decode()}',
    'Content-Type': 'application/json'
}

def get_space_content():
    """스페이스의 모든 콘텐츠를 가져옵니다."""
    print(f"스페이스 '{space_key}'의 콘텐츠를 확인 중...")
    
    # 스페이스의 모든 페이지 가져오기
    response = requests.get(
        f"{base_url}/wiki/rest/api/content?spaceKey={space_key}&type=page&limit=100",
        headers=headers
    )
    
    if response.status_code == 200:
        content = response.json()
        print(f"총 {content['size']}개의 페이지를 찾았습니다.\n")
        
        print("=== 페이지 목록 ===")
        for page in content['results']:
            print(f"제목: {page['title']}")
            print(f"ID: {page['id']}")
            print(f"상태: {page['status']}")
            print(f"타입: {page['type']}")
            print(f"URL: {page['_links']['webui']}")
            print("-" * 50)
            
            # 공공행정 폴더와 그 하위 폴더 찾기
            if "공공행정" in page['title']:
                print(f"*** 공공행정 관련 페이지 발견! ***")
                print(f"제목: {page['title']}")
                print(f"ID: {page['id']}")
                print(f"URL: {page['_links']['webui']}")
                print("=" * 50)
                
                # 이 페이지의 하위 페이지들 확인
                get_child_pages(page['id'])
    else:
        print(f"오류 발생: {response.status_code}")
        print(response.text)

def get_child_pages(parent_id):
    """특정 페이지의 하위 페이지들을 가져옵니다."""
    print(f"\n부모 페이지 ID {parent_id}의 하위 페이지들을 확인 중...")
    
    response = requests.get(
        f"{base_url}/wiki/rest/api/content/{parent_id}/child?type=page&limit=100",
        headers=headers
    )
    
    if response.status_code == 200:
        children = response.json()
        if children['size'] > 0:
            print(f"하위 페이지 {children['size']}개 발견:")
            for child in children['results']:
                print(f"  - 제목: {child['title']}")
                print(f"    ID: {child['id']}")
                print(f"    URL: {child['_links']['webui']}")
                
                # 더 깊은 하위 페이지들도 확인
                get_deeper_children(child['id'], 2)
        else:
            print("하위 페이지가 없습니다.")
    else:
        print(f"하위 페이지 조회 실패: {response.status_code}")

def get_deeper_children(parent_id, depth):
    """더 깊은 레벨의 하위 페이지들을 가져옵니다."""
    indent = "  " * depth
    
    response = requests.get(
        f"{base_url}/wiki/rest/api/content/{parent_id}/child?type=page&limit=100",
        headers=headers
    )
    
    if response.status_code == 200:
        children = response.json()
        if children['size'] > 0:
            for child in children['results']:
                print(f"{indent}- 제목: {child['title']}")
                print(f"{indent}  ID: {child['id']}")
                print(f"{indent}  URL: {child['_links']['webui']}")
                
                # 더 깊은 레벨도 확인 (최대 3단계)
                if depth < 3:
                    get_deeper_children(child['id'], depth + 1)

def search_by_title(search_title):
    """제목으로 페이지를 검색합니다."""
    print(f"\n제목에 '{search_title}'이 포함된 페이지 검색 중...")
    
    response = requests.get(
        f"{base_url}/wiki/rest/api/content/search?cql=space={space_key} AND text~\"{search_title}\"",
        headers=headers
    )
    
    if response.status_code == 200:
        results = response.json()
        if results['size'] > 0:
            print(f"검색 결과 {results['size']}개:")
            for result in results['results']:
                print(f"제목: {result['title']}")
                print(f"ID: {result['id']}")
                print(f"URL: {result['_links']['webui']}")
                print("-" * 30)
        else:
            print("검색 결과가 없습니다.")
    else:
        print(f"검색 실패: {response.status_code}")

if __name__ == "__main__":
    print("=== Confluence 폴더 구조 확인 ===")
    
    # 1. 전체 페이지 구조 확인
    get_space_content()
    
    # 2. 특정 키워드로 검색
    search_by_title("공공행정")
    search_by_title("용인시")
    search_by_title("조례")
