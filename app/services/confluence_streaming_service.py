"""
Confluence 스트리밍 첨부파일 처리 서비스
다운로드 없이 메모리에서 직접 파일을 처리합니다.
"""

import asyncio
import aiohttp
import json
import logging
import base64
import tempfile
from datetime import datetime
from typing import List, Dict, Optional, Union, Tuple, BinaryIO
from pathlib import Path
from urllib.parse import urljoin
from io import BytesIO

from ..data_processing.unified_document_chunker import UnifiedDocumentChunker, DocumentType, ChunkingMethod

logger = logging.getLogger(__name__)


class ConfluenceStreamingService:
    """Confluence 스트리밍 첨부파일 처리 서비스"""
    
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
    
    async def stream_attachment_content(self, attachment: Dict) -> Optional[Tuple[BytesIO, str]]:
        """첨부파일을 스트리밍으로 다운로드하여 메모리에 저장"""
        try:
            attachment_id = attachment['id']
            filename = attachment['title']
            download_url = attachment['_links']['download']
            
            # 전체 URL 생성
            full_url = urljoin(self.base_url, download_url)
            
            async with aiohttp.ClientSession(headers=self.headers) as session:
                async with session.get(full_url) as response:
                    if response.status == 200:
                        # 스트리밍으로 데이터 읽기
                        content = BytesIO()
                        async for chunk in response.content.iter_chunked(8192):
                            content.write(chunk)
                        
                        content.seek(0)  # 포인터를 시작으로 이동
                        logger.info(f"첨부파일 스트리밍 완료: {filename}")
                        return content, filename
                    else:
                        logger.error(f"첨부파일 스트리밍 실패: {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"첨부파일 스트리밍 중 오류: {e}")
            return None
    
    async def process_streamed_attachment(self, 
                                        content: BytesIO, 
                                        filename: str, 
                                        page_info: Dict = None) -> Optional[Dict]:
        """스트리밍된 첨부파일을 메모리에서 직접 처리"""
        try:
            file_extension = Path(filename).suffix.lower()
            
            # 파일 타입에 따른 문서 타입 결정
            if file_extension in ['.pdf', '.docx', '.doc']:
                document_type = DocumentType.LEGAL_ORDINANCE
            elif file_extension in ['.txt', '.md']:
                document_type = DocumentType.IMPLEMENTATION_RULES
            else:
                logger.warning(f"지원하지 않는 파일 형식: {file_extension}")
                return None
            
            # 파일 내용 추출 (메모리에서 직접)
            text_content = await self._extract_text_from_stream(content, file_extension)
            if not text_content:
                logger.warning(f"파일에서 텍스트를 추출할 수 없음: {filename}")
                return None
            
            # 청킹 처리
            chunks = self.chunker.chunk_document(
                text=text_content,
                document_id=f"streamed_{filename}",
                document_type=document_type,
                chunking_method=ChunkingMethod.ARTICLE_BASED
            )
            
            if not chunks:
                logger.warning(f"파일에서 청크를 추출할 수 없음: {filename}")
                return None
            
            # 결과 정리
            result = {
                "file_info": {
                    "filename": filename,
                    "file_size": content.getbuffer().nbytes,
                    "file_type": file_extension,
                    "processed_at": datetime.now().isoformat(),
                    "processing_method": "streaming"
                },
                "page_info": page_info or {},
                "chunks": chunks,
                "chunking_stats": {
                    "total_chunks": len(chunks),
                    "total_words": sum(chunk.word_count for chunk in chunks),
                    "total_characters": sum(chunk.char_count for chunk in chunks)
                }
            }
            
            logger.info(f"스트리밍 첨부파일 전처리 완료: {filename} - {len(chunks)}개 청크")
            return result
            
        except Exception as e:
            logger.error(f"스트리밍 첨부파일 전처리 중 오류: {e}")
            return None
    
    async def _extract_text_from_stream(self, content: BytesIO, file_extension: str) -> Optional[str]:
        """스트리밍된 파일에서 텍스트 추출"""
        try:
            content.seek(0)  # 포인터를 시작으로 이동
            
            if file_extension == '.txt':
                return content.read().decode('utf-8')
            
            elif file_extension == '.md':
                return content.read().decode('utf-8')
            
            elif file_extension == '.pdf':
                # PDF 처리 (PyPDF2 또는 pdfplumber 사용)
                try:
                    import PyPDF2
                    pdf_reader = PyPDF2.PdfReader(content)
                    text = ""
                    for page in pdf_reader.pages:
                        text += page.extract_text() + "\n"
                    return text
                except ImportError:
                    logger.error("PyPDF2가 설치되지 않았습니다.")
                    return None
            
            elif file_extension in ['.docx', '.doc']:
                # DOCX 처리
                try:
                    from docx import Document
                    doc = Document(content)
                    text = ""
                    for paragraph in doc.paragraphs:
                        text += paragraph.text + "\n"
                    return text
                except ImportError:
                    logger.error("python-docx가 설치되지 않았습니다.")
                    return None
            
            else:
                logger.warning(f"지원하지 않는 파일 형식: {file_extension}")
                return None
                
        except Exception as e:
            logger.error(f"텍스트 추출 중 오류: {e}")
            return None
    
    async def process_page_attachments_streaming(self, page_id: str, page_title: str = "") -> List[Dict]:
        """페이지의 모든 첨부파일을 스트리밍으로 처리"""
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
                "processed_at": datetime.now().isoformat(),
                "processing_method": "streaming"
            }
            
            processed_files = []
            
            for attachment in attachments:
                # 첨부파일 스트리밍
                content, filename = await self.stream_attachment_content(attachment)
                if not content:
                    continue
                
                # 스트리밍된 첨부파일 처리
                result = await self.process_streamed_attachment(content, filename, page_info)
                if result:
                    processed_files.append(result)
            
            logger.info(f"페이지 {page_id}의 {len(processed_files)}개 첨부파일 스트리밍 처리 완료")
            return processed_files
            
        except Exception as e:
            logger.error(f"페이지 첨부파일 스트리밍 처리 중 오류: {e}")
            return []
    
    async def batch_process_space_attachments_streaming(self, space_key: str, 
                                                      page_limit: int = 50) -> Dict:
        """스페이스의 모든 페이지 첨부파일을 스트리밍으로 일괄 처리"""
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
                
                logger.info(f"페이지 스트리밍 처리 중: {page_title}")
                
                # 페이지의 첨부파일 스트리밍 처리
                processed_files = await self.process_page_attachments_streaming(page_id, page_title)
                all_processed_files.extend(processed_files)
                total_files += len(processed_files)
            
            # 결과 저장
            result = {
                "space_key": space_key,
                "processed_at": datetime.now().isoformat(),
                "total_pages": len(pages),
                "total_files": total_files,
                "processed_files": all_processed_files,
                "processing_method": "streaming"
            }
            
            # 결과를 JSON 파일로 저장 (메타데이터만)
            result_file = Path("./data/confluence_streaming_results") / f"{space_key}_streaming_attachments.json"
            result_file.parent.mkdir(parents=True, exist_ok=True)
            
            # ChunkInfo 객체를 딕셔너리로 변환
            for file_info in result["processed_files"]:
                if "chunks" in file_info:
                    chunks_dict = []
                    for chunk in file_info["chunks"]:
                        chunks_dict.append({
                            "chunk_id": chunk.chunk_id,
                            "document_id": chunk.document_id,
                            "document_type": chunk.document_type.value,
                            "article_number": chunk.article_number,
                            "title": chunk.title,
                            "content": chunk.content,
                            "word_count": chunk.word_count,
                            "char_count": chunk.char_count,
                            "chunking_method": chunk.chunking_method.value,
                            "metadata": chunk.metadata
                        })
                    file_info["chunks"] = chunks_dict
            
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            
            logger.info(f"스페이스 {space_key} 스트리밍 처리 완료: {len(pages)}개 페이지, {total_files}개 파일")
            return result
            
        except Exception as e:
            logger.error(f"스페이스 첨부파일 스트리밍 일괄 처리 중 오류: {e}")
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


# 사용 예시
async def main():
    # Confluence 설정
    service = ConfluenceStreamingService(
        base_url="https://your-domain.atlassian.net/wiki",
        username="your-email@domain.com",
        api_token="your-api-token"
    )
    
    # 특정 페이지의 첨부파일 스트리밍 처리
    page_id = "123456"
    processed_files = await service.process_page_attachments_streaming(page_id, "테스트 페이지")
    print(f"스트리밍 처리된 파일: {len(processed_files)}개")
    
    # 스페이스 전체 첨부파일 스트리밍 처리
    space_key = "TEAM"
    result = await service.batch_process_space_attachments_streaming(space_key)
    print(f"스페이스 스트리밍 처리 결과: {result['total_files']}개 파일")


if __name__ == "__main__":
    asyncio.run(main())



