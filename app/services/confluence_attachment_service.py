"""
Confluence 첨부파일 다운로드 및 처리 서비스
Confluence API를 통해 첨부파일을 다운로드하고 전처리합니다.
"""

import asyncio
import aiohttp
import aiofiles
import json
import logging
import base64
import tempfile
from datetime import datetime
from typing import List, Dict, Optional, Union, Tuple
from pathlib import Path
from urllib.parse import urljoin

from ..data_processing.unified_document_chunker import UnifiedDocumentChunker, DocumentType, ChunkingMethod

logger = logging.getLogger(__name__)


class ConfluenceAttachmentService:
    """Confluence 첨부파일 다운로드 및 처리 서비스"""
    
    def __init__(self, base_url: str, username: str, api_token: str, 
                 download_dir: str = "./data/confluence_attachments"):
        self.base_url = base_url.rstrip('/')
        self.username = username
        self.api_token = api_token
        self.download_dir = Path(download_dir)
        self.download_dir.mkdir(parents=True, exist_ok=True)
        
        # Basic Auth 헤더 생성
        credentials = base64.b64encode(f"{username}:{api_token}".encode()).decode()
        self.headers = {
            "Authorization": f"Basic {credentials}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        # 전처리 시스템 초기화
        self.chunker = UnifiedDocumentChunker()
    
    async def get_page_attachments(self, page_id: str) -> List[Dict]:
        """페이지의 첨부파일 목록 조회"""
        try:
            url = f"{self.base_url}/rest/api/content/{page_id}/child/attachment"
            params = {
                "expand": "version,container",
                "limit": 100
            }
            
            async with aiohttp.ClientSession(headers=self.headers) as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        result = await response.json()
                        attachments = result.get('results', [])
                        
                        logger.info(f"페이지 {page_id}의 첨부파일 {len(attachments)}개 발견")
                        return attachments
                    else:
                        logger.error(f"첨부파일 목록 조회 실패: {response.status}")
                        return []
                        
        except Exception as e:
            logger.error(f"첨부파일 목록 조회 중 오류: {e}")
            return []
    
    async def download_attachment(self, attachment: Dict, page_title: str = "") -> Optional[Path]:
        """첨부파일 다운로드"""
        try:
            attachment_id = attachment['id']
            filename = attachment['title']
            download_url = attachment['_links']['download']
            
            # 전체 URL 생성
            full_url = urljoin(self.base_url, download_url)
            
            # 안전한 파일명 생성
            safe_filename = self._sanitize_filename(filename)
            if page_title:
                safe_page_title = self._sanitize_filename(page_title)
                filepath = self.download_dir / safe_page_title / safe_filename
            else:
                filepath = self.download_dir / safe_filename
            
            # 디렉토리 생성
            filepath.parent.mkdir(parents=True, exist_ok=True)
            
            async with aiohttp.ClientSession(headers=self.headers) as session:
                async with session.get(full_url) as response:
                    if response.status == 200:
                        async with aiofiles.open(filepath, 'wb') as f:
                            async for chunk in response.content.iter_chunked(8192):
                                await f.write(chunk)
                        
                        logger.info(f"첨부파일 다운로드 완료: {filename}")
                        return filepath
                    else:
                        logger.error(f"첨부파일 다운로드 실패: {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"첨부파일 다운로드 중 오류: {e}")
            return None
    
    async def process_attachment(self, file_path: Path, page_info: Dict = None) -> Optional[Dict]:
        """첨부파일 전처리 및 청킹"""
        try:
            file_extension = file_path.suffix.lower()
            
            # 파일 타입에 따른 문서 타입 결정
            if file_extension in ['.pdf', '.docx', '.doc']:
                document_type = DocumentType.LEGAL_ORDINANCE
            elif file_extension in ['.txt', '.md']:
                document_type = DocumentType.IMPLEMENTATION_RULES
            else:
                logger.warning(f"지원하지 않는 파일 형식: {file_extension}")
                return None
            
            # 파일 내용 추출 및 청킹
            chunks = await self.chunker.chunk_file(
                file_path=str(file_path),
                document_type=document_type,
                chunking_method=ChunkingMethod.ARTICLE_BASED
            )
            
            if not chunks:
                logger.warning(f"파일에서 청크를 추출할 수 없음: {file_path}")
                return None
            
            # 결과 정리
            result = {
                "file_info": {
                    "filename": file_path.name,
                    "file_path": str(file_path),
                    "file_size": file_path.stat().st_size,
                    "file_type": file_extension,
                    "processed_at": datetime.now().isoformat()
                },
                "page_info": page_info or {},
                "chunks": chunks,
                "chunking_stats": {
                    "total_chunks": len(chunks),
                    "total_words": sum(chunk.get('word_count', 0) for chunk in chunks),
                    "total_characters": sum(chunk.get('char_count', 0) for chunk in chunks)
                }
            }
            
            logger.info(f"첨부파일 전처리 완료: {file_path.name} - {len(chunks)}개 청크")
            return result
            
        except Exception as e:
            logger.error(f"첨부파일 전처리 중 오류: {e}")
            return None
    
    async def process_page_attachments(self, page_id: str, page_title: str = "") -> List[Dict]:
        """페이지의 모든 첨부파일 처리"""
        try:
            # 첨부파일 목록 조회
            attachments = await self.get_page_attachments(page_id)
            if not attachments:
                logger.info(f"페이지 {page_id}에 첨부파일이 없습니다.")
                return []
            
            # 페이지 정보 준비
            page_info = {
                "page_id": page_id,
                "page_title": page_title,
                "processed_at": datetime.now().isoformat()
            }
            
            processed_files = []
            
            for attachment in attachments:
                # 첨부파일 다운로드
                file_path = await self.download_attachment(attachment, page_title)
                if not file_path:
                    continue
                
                # 첨부파일 전처리
                result = await self.process_attachment(file_path, page_info)
                if result:
                    processed_files.append(result)
            
            logger.info(f"페이지 {page_id}의 {len(processed_files)}개 첨부파일 처리 완료")
            return processed_files
            
        except Exception as e:
            logger.error(f"페이지 첨부파일 처리 중 오류: {e}")
            return []
    
    async def batch_process_space_attachments(self, space_key: str, 
                                            page_limit: int = 50) -> Dict:
        """스페이스의 모든 페이지 첨부파일 일괄 처리"""
        try:
            # 스페이스의 페이지 목록 조회
            pages = await self._get_space_pages(space_key, page_limit)
            if not pages:
                logger.warning(f"스페이스 {space_key}에서 페이지를 찾을 수 없습니다.")
                return {"processed_files": [], "total_pages": 0, "total_files": 0}
            
            all_processed_files = []
            total_files = 0
            
            for page in pages:
                page_id = page['id']
                page_title = page['title']
                
                logger.info(f"페이지 처리 중: {page_title}")
                
                # 페이지의 첨부파일 처리
                processed_files = await self.process_page_attachments(page_id, page_title)
                all_processed_files.extend(processed_files)
                total_files += len(processed_files)
            
            # 결과 저장
            result = {
                "space_key": space_key,
                "processed_at": datetime.now().isoformat(),
                "total_pages": len(pages),
                "total_files": total_files,
                "processed_files": all_processed_files
            }
            
            # 결과를 JSON 파일로 저장
            result_file = self.download_dir / f"{space_key}_processed_attachments.json"
            async with aiofiles.open(result_file, 'w', encoding='utf-8') as f:
                await f.write(json.dumps(result, ensure_ascii=False, indent=2))
            
            logger.info(f"스페이스 {space_key} 처리 완료: {len(pages)}개 페이지, {total_files}개 파일")
            return result
            
        except Exception as e:
            logger.error(f"스페이스 첨부파일 일괄 처리 중 오류: {e}")
            return {"processed_files": [], "total_pages": 0, "total_files": 0}
    
    async def _get_space_pages(self, space_key: str, limit: int = 50) -> List[Dict]:
        """스페이스의 페이지 목록 조회"""
        try:
            url = f"{self.base_url}/rest/api/content"
            params = {
                "spaceKey": space_key,
                "type": "page",
                "expand": "version",
                "limit": limit
            }
            
            async with aiohttp.ClientSession(headers=self.headers) as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result.get('results', [])
                    else:
                        logger.error(f"스페이스 페이지 조회 실패: {response.status}")
                        return []
                        
        except Exception as e:
            logger.error(f"스페이스 페이지 조회 중 오류: {e}")
            return []
    
    def _sanitize_filename(self, filename: str) -> str:
        """파일명 안전화"""
        # 특수문자 제거 및 공백을 언더스코어로 변경
        safe_chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_."
        safe_filename = "".join(c if c in safe_chars else "_" for c in filename)
        
        # 연속된 언더스코어 제거
        while "__" in safe_filename:
            safe_filename = safe_filename.replace("__", "_")
        
        return safe_filename.strip("_")
    
    async def get_processing_history(self) -> List[Dict]:
        """처리 히스토리 조회"""
        try:
            history_files = list(self.download_dir.glob("*_processed_attachments.json"))
            history = []
            
            for file_path in history_files:
                async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
                    content = await f.read()
                    data = json.loads(content)
                    history.append(data)
            
            return sorted(history, key=lambda x: x.get('processed_at', ''), reverse=True)
            
        except Exception as e:
            logger.error(f"처리 히스토리 조회 중 오류: {e}")
            return []


# 사용 예시
async def main():
    # Confluence 설정
    service = ConfluenceAttachmentService(
        base_url="https://your-domain.atlassian.net/wiki",
        username="your-email@domain.com",
        api_token="your-api-token"
    )
    
    # 특정 페이지의 첨부파일 처리
    page_id = "123456"
    processed_files = await service.process_page_attachments(page_id, "테스트 페이지")
    print(f"처리된 파일: {len(processed_files)}개")
    
    # 스페이스 전체 첨부파일 처리
    space_key = "TEAM"
    result = await service.batch_process_space_attachments(space_key)
    print(f"스페이스 처리 결과: {result['total_files']}개 파일")


if __name__ == "__main__":
    asyncio.run(main())




