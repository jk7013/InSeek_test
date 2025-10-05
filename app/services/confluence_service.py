"""
Confluence 연동 서비스
Confluence API를 통해 문서를 업로드하고 관리합니다.
"""

import asyncio
import aiohttp
import json
import logging
import base64
from datetime import datetime
from typing import List, Dict, Optional, Union
from pathlib import Path

logger = logging.getLogger(__name__)


class ConfluenceService:
    """Confluence 연동 서비스"""
    
    def __init__(self, base_url: str, username: str, api_token: str):
        self.base_url = base_url.rstrip('/')
        self.username = username
        self.api_token = api_token
        
        # Basic Auth 헤더 생성
        credentials = base64.b64encode(f"{username}:{api_token}".encode()).decode()
        self.headers = {
            "Authorization": f"Basic {credentials}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
    
    async def get_space_info(self, space_key: str) -> Optional[Dict]:
        """스페이스 정보 조회"""
        try:
            url = f"{self.base_url}/rest/api/space/{space_key}"
            
            async with aiohttp.ClientSession(headers=self.headers) as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        logger.error(f"스페이스 정보 조회 실패: {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"스페이스 정보 조회 중 오류: {e}")
            return None
    
    async def get_page_info(self, page_id: str) -> Optional[Dict]:
        """페이지 정보 조회"""
        try:
            url = f"{self.base_url}/rest/api/content/{page_id}"
            
            async with aiohttp.ClientSession(headers=self.headers) as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        logger.error(f"페이지 정보 조회 실패: {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"페이지 정보 조회 중 오류: {e}")
            return None
    
    async def create_page(self, space_key: str, title: str, content: str, 
                         parent_id: Optional[str] = None) -> Optional[Dict]:
        """새 페이지 생성"""
        try:
            url = f"{self.base_url}/rest/api/content"
            
            page_data = {
                "type": "page",
                "title": title,
                "space": {"key": space_key},
                "body": {
                    "storage": {
                        "value": content,
                        "representation": "storage"
                    }
                }
            }
            
            if parent_id:
                page_data["ancestors"] = [{"id": parent_id}]
            
            async with aiohttp.ClientSession(headers=self.headers) as session:
                async with session.post(url, json=page_data) as response:
                    if response.status == 200:
                        result = await response.json()
                        logger.info(f"페이지 생성 완료: {title}")
                        return result
                    else:
                        logger.error(f"페이지 생성 실패: {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"페이지 생성 중 오류: {e}")
            return None
    
    async def update_page(self, page_id: str, title: str, content: str, 
                         version: int) -> Optional[Dict]:
        """페이지 업데이트"""
        try:
            url = f"{self.base_url}/rest/api/content/{page_id}"
            
            page_data = {
                "version": {"number": version + 1},
                "title": title,
                "type": "page",
                "body": {
                    "storage": {
                        "value": content,
                        "representation": "storage"
                    }
                }
            }
            
            async with aiohttp.ClientSession(headers=self.headers) as session:
                async with session.put(url, json=page_data) as response:
                    if response.status == 200:
                        result = await response.json()
                        logger.info(f"페이지 업데이트 완료: {title}")
                        return result
                    else:
                        logger.error(f"페이지 업데이트 실패: {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"페이지 업데이트 중 오류: {e}")
            return None
    
    async def upload_attachment(self, page_id: str, file_path: Union[str, Path], 
                               comment: str = "") -> Optional[Dict]:
        """첨부파일 업로드"""
        try:
            file_path = Path(file_path)
            if not file_path.exists():
                logger.error(f"파일이 존재하지 않음: {file_path}")
                return None
            
            url = f"{self.base_url}/rest/api/content/{page_id}/child/attachment"
            
            # 파일 업로드를 위한 multipart/form-data
            data = aiohttp.FormData()
            data.add_field('file', 
                          open(file_path, 'rb'),
                          filename=file_path.name,
                          content_type='application/octet-stream')
            
            if comment:
                data.add_field('comment', comment)
            
            # Content-Type 헤더 제거 (multipart/form-data로 자동 설정)
            headers = {k: v for k, v in self.headers.items() if k != 'Content-Type'}
            
            async with aiohttp.ClientSession(headers=headers) as session:
                async with session.post(url, data=data) as response:
                    if response.status == 200:
                        result = await response.json()
                        logger.info(f"첨부파일 업로드 완료: {file_path.name}")
                        return result
                    else:
                        logger.error(f"첨부파일 업로드 실패: {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"첨부파일 업로드 중 오류: {e}")
            return None
    
    async def create_law_document_page(self, space_key: str, law_data: Dict, 
                                      content_template: str = None) -> Optional[Dict]:
        """법령 문서 페이지 생성"""
        try:
            # 기본 콘텐츠 템플릿
            if not content_template:
                content_template = """
                <h1>{title}</h1>
                
                <h2>기본 정보</h2>
                <table>
                    <tr><th>법령 ID</th><td>{law_id}</td></tr>
                    <tr><th>카테고리</th><td>{category}</td></tr>
                    <tr><th>주관부처</th><td>{department}</td></tr>
                    <tr><th>상태</th><td>{status}</td></tr>
                    <tr><th>다운로드 시간</th><td>{download_time}</td></tr>
                </table>
                
                <h2>법령 내용</h2>
                <p>{content}</p>
                
                <h2>첨부파일</h2>
                <p>PDF 파일이 첨부되어 있습니다.</p>
                """
            
            # 콘텐츠 생성
            content = content_template.format(
                title=law_data.get('law_name', '제목 없음'),
                law_id=law_data.get('law_id', ''),
                category=law_data.get('category', ''),
                department=law_data.get('department', ''),
                status=law_data.get('status', ''),
                download_time=law_data.get('download_time', ''),
                content=law_data.get('content', '내용 없음')
            )
            
            # 페이지 생성
            page = await self.create_page(
                space_key=space_key,
                title=f"[법령] {law_data.get('law_name', '제목 없음')}",
                content=content
            )
            
            if page and law_data.get('filepath'):
                # PDF 첨부파일 업로드
                await self.upload_attachment(
                    page_id=page['id'],
                    file_path=law_data['filepath'],
                    comment="국가법령센터에서 다운로드된 PDF"
                )
            
            return page
            
        except Exception as e:
            logger.error(f"법령 문서 페이지 생성 중 오류: {e}")
            return None
    
    async def batch_upload_laws(self, space_key: str, laws_data: List[Dict]) -> List[Dict]:
        """법령 문서 일괄 업로드"""
        uploaded_pages = []
        
        for law_data in laws_data:
            try:
                logger.info(f"법령 업로드 시작: {law_data.get('law_name')}")
                
                page = await self.create_law_document_page(space_key, law_data)
                if page:
                    uploaded_pages.append({
                        'law_data': law_data,
                        'page_id': page['id'],
                        'page_url': f"{self.base_url}/pages/viewpage.action?pageId={page['id']}",
                        'upload_time': datetime.now().isoformat()
                    })
                
                # API 호출 간격 조절
                await asyncio.sleep(1)
                
            except Exception as e:
                logger.error(f"법령 업로드 실패: {law_data.get('law_name')} - {e}")
        
        # 업로드 결과 저장
        result_file = Path("./data/confluence_upload_history.json")
        result_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(uploaded_pages, f, ensure_ascii=False, indent=2)
        
        return uploaded_pages
    
    async def search_pages(self, space_key: str, query: str, limit: int = 20) -> List[Dict]:
        """페이지 검색"""
        try:
            url = f"{self.base_url}/rest/api/content/search"
            params = {
                "cql": f'space="{space_key}" AND text~"{query}"',
                "limit": limit
            }
            
            async with aiohttp.ClientSession(headers=self.headers) as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result.get('results', [])
                    else:
                        logger.error(f"페이지 검색 실패: {response.status}")
                        return []
                        
        except Exception as e:
            logger.error(f"페이지 검색 중 오류: {e}")
            return []
    
    def get_upload_history(self) -> List[Dict]:
        """업로드 히스토리 조회"""
        try:
            result_file = Path("./data/confluence_upload_history.json")
            if result_file.exists():
                with open(result_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return []
        except Exception as e:
            logger.error(f"업로드 히스토리 조회 중 오류: {e}")
            return []


# 사용 예시
async def main():
    # Confluence 설정
    confluence = ConfluenceService(
        base_url="https://your-domain.atlassian.net/wiki",
        username="your-email@domain.com",
        api_token="your-api-token"
    )
    
    # 스페이스 정보 조회
    space_info = await confluence.get_space_info("TEAM")
    print(f"스페이스 정보: {space_info}")
    
    # 페이지 생성
    page = await confluence.create_page(
        space_key="TEAM",
        title="테스트 페이지",
        content="<h1>테스트</h1><p>내용입니다.</p>"
    )
    print(f"페이지 생성: {page}")


if __name__ == "__main__":
    asyncio.run(main())

