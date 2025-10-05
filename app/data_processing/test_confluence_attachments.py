"""
Confluence 첨부파일 처리 시스템 테스트
"""

import asyncio
import json
import logging
from pathlib import Path

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_confluence_attachment_service():
    """Confluence 첨부파일 서비스 테스트"""
    
    # 테스트용 설정 (실제 Confluence 정보로 변경 필요)
    confluence_config = {
        "base_url": "https://your-domain.atlassian.net/wiki",
        "username": "your-email@domain.com", 
        "api_token": "your-api-token"
    }
    
    try:
        from ..services.confluence_attachment_service import ConfluenceAttachmentService
        
        # 서비스 초기화
        service = ConfluenceAttachmentService(
            base_url=confluence_config["base_url"],
            username=confluence_config["username"],
            api_token=confluence_config["api_token"],
            download_dir="./data/confluence_attachments"
        )
        
        logger.info("Confluence 첨부파일 서비스 초기화 완료")
        
        # 테스트 1: 특정 페이지의 첨부파일 목록 조회
        test_page_id = "123456"  # 실제 페이지 ID로 변경 필요
        logger.info(f"페이지 {test_page_id}의 첨부파일 목록 조회 중...")
        
        attachments = await service.get_page_attachments(test_page_id)
        logger.info(f"발견된 첨부파일: {len(attachments)}개")
        
        for attachment in attachments:
            logger.info(f"- {attachment['title']} ({attachment['extensions']})")
        
        # 테스트 2: 첨부파일 처리 (첨부파일이 있는 경우)
        if attachments:
            logger.info("첨부파일 처리 중...")
            processed_files = await service.process_page_attachments(
                page_id=test_page_id,
                page_title="테스트 페이지"
            )
            
            logger.info(f"처리 완료: {len(processed_files)}개 파일")
            
            for file_info in processed_files:
                logger.info(f"파일: {file_info['file_info']['filename']}")
                logger.info(f"청크 수: {file_info['chunking_stats']['total_chunks']}")
                logger.info(f"총 단어 수: {file_info['chunking_stats']['total_words']}")
        
        # 테스트 3: 스페이스 페이지 목록 조회
        test_space_key = "TEAM"  # 실제 스페이스 키로 변경 필요
        logger.info(f"스페이스 {test_space_key}의 페이지 목록 조회 중...")
        
        pages = await service._get_space_pages(test_space_key, limit=10)
        logger.info(f"발견된 페이지: {len(pages)}개")
        
        for page in pages:
            logger.info(f"- {page['title']} (ID: {page['id']})")
        
        # 테스트 4: 처리 히스토리 조회
        logger.info("처리 히스토리 조회 중...")
        history = await service.get_processing_history()
        logger.info(f"처리 히스토리: {len(history)}개")
        
        return {
            "success": True,
            "attachments_found": len(attachments),
            "pages_found": len(pages),
            "history_count": len(history)
        }
        
    except ImportError as e:
        logger.error(f"모듈 import 실패: {e}")
        return {"success": False, "error": f"Import error: {e}"}
        
    except Exception as e:
        logger.error(f"테스트 실패: {e}")
        return {"success": False, "error": str(e)}

async def test_with_mock_data():
    """Mock 데이터로 테스트"""
    logger.info("Mock 데이터로 테스트 시작...")
    
    try:
        from .unified_document_chunker import UnifiedDocumentChunker, DocumentType, ChunkingMethod
        
        # Mock 첨부파일 데이터 생성
        mock_attachments = [
            {
                "id": "att_001",
                "title": "용인시 조례.pdf",
                "extensions": "pdf",
                "_links": {
                    "download": "/rest/api/content/attachments/att_001/download"
                }
            },
            {
                "id": "att_002", 
                "title": "성남시 시행규칙.docx",
                "extensions": "docx",
                "_links": {
                    "download": "/rest/api/content/attachments/att_002/download"
                }
            }
        ]
        
        # Mock 페이지 데이터
        mock_pages = [
            {
                "id": "page_001",
                "title": "법령 문서 모음",
                "type": "page"
            },
            {
                "id": "page_002", 
                "title": "시행규칙 모음",
                "type": "page"
            }
        ]
        
        # 청킹 시스템 테스트
        chunker = UnifiedDocumentChunker()
        
        # 기존 테스트 데이터로 청킹 테스트
        test_text = """
        제1조 (목적) 이 조례는 용인시의회 소속 공무원의 후생복지에 관한 기본적인 사항을 정함으로써 공무원의 다양한 복지수요를 효과적으로 충족시키고, 공무원이 건강하고 활기차게 근무할 수 있는 여건을 조성하여 용인시의회의 생산성을 높이는 것을 목적으로 한다.
        
        제2조 (정의) 이 조례에서 사용하는 용어의 뜻은 다음 각 호와 같다.
        1. "소속 공무원"이란 용인시의회에 소속된 공무원을 말한다.
        2. "후생복지제도"란 용인시의회 소속 공무원의 보건, 휴양, 안전후생 등에 관한 복지제도, 시설 운영 등의 사업을 말한다.
        """
        
        chunks = chunker.chunk_document(
            text=test_text,
            document_id="test_document",
            document_type=DocumentType.LEGAL_ORDINANCE,
            chunking_method=ChunkingMethod.ARTICLE_BASED
        )
        
        logger.info(f"Mock 청킹 테스트 완료: {len(chunks)}개 청크")
        
        # 결과 저장
        result = {
            "mock_test": True,
            "attachments": mock_attachments,
            "pages": mock_pages,
            "chunks": chunks,
            "chunking_stats": {
                "total_chunks": len(chunks),
                "total_words": sum(chunk.word_count for chunk in chunks),
                "total_characters": sum(chunk.char_count for chunk in chunks)
            }
        }
        
        # 결과를 JSON 파일로 저장
        output_file = Path("./data/confluence_attachments/mock_test_result.json")
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        # ChunkInfo 객체를 딕셔너리로 변환
        chunks_dict = []
        for chunk in chunks:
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
        
        result["chunks"] = chunks_dict
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Mock 테스트 결과 저장: {output_file}")
        
        return {
            "success": True,
            "mock_test": True,
            "chunks_created": len(chunks),
            "result_file": str(output_file)
        }
        
    except Exception as e:
        logger.error(f"Mock 테스트 실패: {e}")
        return {"success": False, "error": str(e)}

async def main():
    """메인 테스트 함수"""
    logger.info("=== Confluence 첨부파일 처리 시스템 테스트 시작 ===")
    
    # Mock 데이터 테스트 (실제 Confluence 연결 없이)
    mock_result = await test_with_mock_data()
    logger.info(f"Mock 테스트 결과: {mock_result}")
    
    # 실제 Confluence 테스트 (설정이 있는 경우)
    # real_result = await test_confluence_attachment_service()
    # logger.info(f"실제 Confluence 테스트 결과: {real_result}")
    
    logger.info("=== 테스트 완료 ===")

if __name__ == "__main__":
    asyncio.run(main())
