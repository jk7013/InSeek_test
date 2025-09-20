import requests
import os
import json
import time
from pathlib import Path
import base64
from datetime import datetime

# 설정 파일 로드
try:
    from confluence_config_local import *
    print("✅ 로컬 설정 파일 로드됨")
except ImportError:
    try:
        from confluence_config import *
        print("⚠️ 기본 설정 파일 사용 (confluence_config_local.py를 생성하여 실제 값으로 수정하세요)")
    except ImportError:
        print("❌ 설정 파일을 찾을 수 없습니다. confluence_config.py 파일을 확인하세요.")
        exit(1)

class ConfluenceUploader:
    def __init__(self, base_url, username, api_token, space_key):
        """
        Confluence 업로더 초기화
        """
        self.base_url = base_url.rstrip('/')
        self.username = username
        self.api_token = api_token
        self.space_key = space_key
        
        # 기본 헤더 설정
        self.headers = {
            'Accept': 'application/json',
            'Content-Type': 'application/json',
            'Authorization': f'Basic {base64.b64encode(f"{username}:{api_token}".encode()).decode()}'
        }
        
        # 세션 생성
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
        # 연결 테스트
        self.test_connection()
    
    def test_connection(self):
        """Confluence 연결 테스트"""
        try:
            url = f"{self.base_url}/wiki/rest/api/space/{self.space_key}"
            response = self.session.get(url)
            response.raise_for_status()
            
            space_data = response.json()
            print(f"✅ Confluence 연결 성공: {space_data.get('name', 'Unknown Space')}")
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Confluence 연결 실패: {e}")
            print("설정을 확인하세요:")
            print(f"  - URL: {self.base_url}")
            print(f"  - 사용자: {self.username}")
            print(f"  - 스페이스: {self.space_key}")
            return False
    
    def create_page(self, title, content, parent_id=None):
        """새 페이지 생성"""
        url = f"{self.base_url}/wiki/rest/api/content"
        
        data = {
            "type": "page",
            "title": title,
            "space": {"key": self.space_key},
            "body": {
                "storage": {
                    "value": content,
                    "representation": "storage"
                }
            }
        }
        
        if parent_id:
            data["ancestors"] = [{"id": parent_id}]
        
        try:
            response = self.session.post(url, json=data)
            response.raise_for_status()
            
            page_data = response.json()
            return page_data['id']
            
        except requests.exceptions.RequestException as e:
            print(f"❌ 페이지 생성 실패: {title} - {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"   📋 응답 내용: {e.response.text}")
            return None
    
    def upload_attachment(self, page_id, file_path, comment=""):
        """페이지에 첨부파일 업로드"""
        url = f"{self.base_url}/wiki/rest/api/content/{page_id}/child/attachment"
        
        # 파일 존재 확인    
        if not os.path.exists(file_path):
            print(f"❌ 파일이 존재하지 않음: {file_path}")
            return False
        
        # 파일 크기 확인
        file_size = os.path.getsize(file_path)
        if file_size == 0:
            print(f"⚠️ 빈 파일 스킵: {file_path}")
            return False
        
        try:
            with open(file_path, "rb") as f:
                # Content-Type 헤더 제거 (multipart/form-data로 자동 설정)
                # X-Atlassian-Token 헤더 추가 (중요!)
                headers = {
                    "X-Atlassian-Token": "no-check",
                    "Authorization": f'Basic {base64.b64encode(f"{self.username}:{self.api_token}".encode()).decode()}',
                }

                files = {"file": (os.path.basename(file_path), f, "application/pdf")}
                data = {"comment": comment} if comment else {}

                response = requests.post(url, files=files, data=data, headers=headers)

                # 응답 내용 확인 추가
                print(f"📋 첨부파일 업로드 응답: {response.status_code}")
                print(f"📋 응답 내용: {response.text}")

                response.raise_for_status()

                return True
                
        except requests.exceptions.RequestException as e:
            print(f"❌ 첨부파일 업로드 실패: {os.path.basename(file_path)} - {e}")
            return False
    
    def create_page_with_attachment(self, title, file_path):
        """페이지를 생성하고 PDF를 첨부파일로 업로드"""
        # 현재 시간
        upload_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 페이지 내용 생성
        content = PAGE_TEMPLATE.format(
            title=title,
            filename=os.path.basename(file_path),
            upload_time=upload_time
        )
        
        # 테스트용: 항상 새 페이지 생성
        print(f"   🆕 새 페이지 생성 중...")
        page_id = self.create_page(title, content, PARENT_PAGE_ID)
        if not page_id:
            return False
        
        # 첨부파일 업로드
        success = self.upload_attachment(page_id, file_path, "PDF uploaded")
        
        if success:
            print(f"✅ 새 페이지 생성 및 첨부파일 업로드 완료: {title}")
        
        return success
    
    def find_existing_page(self, title):
        """제목으로 기존 페이지 찾기"""
        try:
            url = f"{self.base_url}/wiki/rest/api/content"
            params = {
                'type': 'page',
                'spaceKey': self.space_key,
                'title': title,
                'expand': 'version'
            }
            
            response = self.session.get(url, params=params)
            if response.status_code == 200:
                results = response.json().get('results', [])
                if results:
                    return results[0]['id']
            return None
            
        except Exception as e:
            print(f"   ⚠️ 기존 페이지 검색 실패: {e}")
            return None
    
    def upload_all_pdfs(self, pdf_folder, max_files=None):
        """폴더 내 모든 PDF 파일을 Confluence에 업로드"""
        pdf_files = []
        
        # PDF 파일 목록 수집
        for file in os.listdir(pdf_folder):
            if file.endswith('.pdf'):
                pdf_files.append(os.path.join(pdf_folder, file))
        
        # 테스트용: 두 번째 파일만 선택
        if max_files == 1 and len(pdf_files) > 1:
            pdf_files = [pdf_files[1]]  # 두 번째 파일 선택
        
        print(f"📁 총 {len(pdf_files)}개의 PDF 파일 발견")
        
        if max_files:
            pdf_files = pdf_files[:max_files]
            print(f"🧪 테스트 모드: 처음 {max_files}개 파일만 업로드")
        
        success_count = 0
        failed_count = 0
        
        for i, pdf_path in enumerate(pdf_files, 1):
            print(f"\n📄 업로드 중 ({i}/{len(pdf_files)}): {os.path.basename(pdf_path)}")
            
            # 파일명에서 제목 추출 (OpenAlex ID 제거)
            filename = os.path.basename(pdf_path)
            title = filename.replace('.pdf', '')
            
            # OpenAlex ID 제거 (W로 시작하는 부분)
            if '_' in title:
                parts = title.split('_', 2)  # 최대 2번만 분할
                if len(parts) >= 3 and parts[0].startswith('W'):
                    title = '_'.join(parts[2:])  # 연도와 제목 부분만 사용
            
            # 제목 길이 제한 (Confluence 제한: 255자)
            if len(title) > 200:
                title = title[:200] + "..."
            
            # 특수문자 처리
            title = title.replace('/', '-').replace('\\', '-').replace(':', '-')
            
            # 고유한 식별자 추가 (파일명의 OpenAlex ID 사용)
            original_filename = os.path.basename(pdf_path)
            if original_filename.startswith('W') and '_' in original_filename:
                openalex_id = original_filename.split('_')[0]
                title = f"[{openalex_id}] {title}"
            
            # 페이지 생성 및 첨부파일 업로드
            if self.create_page_with_attachment(title, pdf_path):
                success_count += 1
            else:
                failed_count += 1
            
            # API 제한 방지를 위한 대기
            time.sleep(UPLOAD_DELAY)
        
        print(f"\n🎉 업로드 완료!")
        print(f"📊 업로드 통계:")
        print(f"   - 성공: {success_count}개")
        print(f"   - 실패: {failed_count}개")
        print(f"   - 총 처리: {len(pdf_files)}개")

def main():
    """메인 실행 함수"""
    print("🚀 Confluence PDF 자동 업로더")
    print("=" * 50)
    
    # PDF 폴더 확인
    if not os.path.exists(PDF_FOLDER):
        print(f"❌ PDF 폴더를 찾을 수 없습니다: {PDF_FOLDER}")
        return
    
    # 업로더 초기화
    uploader = ConfluenceUploader(
        CONFLUENCE_BASE_URL, 
        CONFLUENCE_USERNAME, 
        CONFLUENCE_API_TOKEN, 
        CONFLUENCE_SPACE_KEY
    )
    
    # 업로드 실행
    uploader.upload_all_pdfs(PDF_FOLDER, MAX_FILES)

if __name__ == "__main__":
    main()
