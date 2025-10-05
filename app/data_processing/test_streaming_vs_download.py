"""
스트리밍 vs 다운로드 방식 성능 비교 테스트
"""

import asyncio
import json
import logging
import time
from pathlib import Path

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_streaming_vs_download():
    """스트리밍 vs 다운로드 방식 성능 비교"""
    
    logger.info("=== 스트리밍 vs 다운로드 방식 성능 비교 테스트 ===")
    
    # 테스트용 설정
    confluence_config = {
        "base_url": "https://your-domain.atlassian.net/wiki",
        "username": "your-email@domain.com", 
        "api_token": "your-api-token"
    }
    
    try:
        from ..services.confluence_streaming_service import ConfluenceStreamingService
        from ..services.confluence_attachment_service import ConfluenceAttachmentService
        
        # 서비스 초기화
        streaming_service = ConfluenceStreamingService(
            base_url=confluence_config["base_url"],
            username=confluence_config["username"],
            api_token=confluence_config["api_token"]
        )
        
        download_service = ConfluenceAttachmentService(
            base_url=confluence_config["base_url"],
            username=confluence_config["username"],
            api_token=confluence_config["api_token"],
            download_dir="./data/confluence_attachments"
        )
        
        logger.info("서비스 초기화 완료")
        
        # Mock 데이터로 성능 테스트
        test_results = await run_mock_performance_test()
        
        # 결과 분석
        analyze_results(test_results)
        
        return test_results
        
    except Exception as e:
        logger.error(f"성능 테스트 실패: {e}")
        return {"error": str(e)}

async def run_mock_performance_test():
    """Mock 데이터로 성능 테스트 실행"""
    
    logger.info("Mock 데이터로 성능 테스트 시작...")
    
    # Mock 첨부파일 데이터 (다양한 크기)
    mock_attachments = [
        {
            "id": "att_001",
            "title": "small_document.txt",
            "extensions": "txt",
            "size": 1024,  # 1KB
            "_links": {"download": "/rest/api/content/attachments/att_001/download"}
        },
        {
            "id": "att_002", 
            "title": "medium_document.pdf",
            "extensions": "pdf",
            "size": 1024 * 1024,  # 1MB
            "_links": {"download": "/rest/api/content/attachments/att_002/download"}
        },
        {
            "id": "att_003",
            "title": "large_document.docx", 
            "extensions": "docx",
            "size": 10 * 1024 * 1024,  # 10MB
            "_links": {"download": "/rest/api/content/attachments/att_003/download"}
        }
    ]
    
    # Mock 텍스트 내용 생성
    mock_texts = {
        "small_document.txt": generate_mock_text(100),  # 100단어
        "medium_document.pdf": generate_mock_text(1000),  # 1000단어
        "large_document.docx": generate_mock_text(10000)  # 10000단어
    }
    
    results = {
        "streaming_method": {},
        "download_method": {},
        "comparison": {}
    }
    
    # 스트리밍 방식 테스트
    logger.info("스트리밍 방식 테스트 시작...")
    streaming_start = time.time()
    
    streaming_results = []
    for attachment in mock_attachments:
        start_time = time.time()
        
        # Mock 스트리밍 처리
        mock_content = mock_texts[attachment["title"]].encode('utf-8')
        from io import BytesIO
        content = BytesIO(mock_content)
        
        # 청킹 처리 (실제 청킹 시스템 사용)
        from .unified_document_chunker import UnifiedDocumentChunker, DocumentType, ChunkingMethod
        chunker = UnifiedDocumentChunker()
        
        chunks = chunker.chunk_document(
            text=mock_texts[attachment["title"]],
            document_id=f"streaming_{attachment['id']}",
            document_type=DocumentType.LEGAL_ORDINANCE,
            chunking_method=ChunkingMethod.ARTICLE_BASED
        )
        
        processing_time = time.time() - start_time
        
        streaming_results.append({
            "filename": attachment["title"],
            "size": attachment["size"],
            "chunks": len(chunks),
            "processing_time": processing_time,
            "memory_usage": len(mock_content)  # Mock 메모리 사용량
        })
    
    streaming_total_time = time.time() - streaming_start
    
    # 다운로드 방식 테스트
    logger.info("다운로드 방식 테스트 시작...")
    download_start = time.time()
    
    download_results = []
    for attachment in mock_attachments:
        start_time = time.time()
        
        # Mock 다운로드 처리 (파일 저장 시뮬레이션)
        download_path = Path(f"./data/test_downloads/{attachment['title']}")
        download_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(download_path, 'w', encoding='utf-8') as f:
            f.write(mock_texts[attachment["title"]])
        
        # 파일 읽기
        with open(download_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 청킹 처리
        from .unified_document_chunker import UnifiedDocumentChunker, DocumentType, ChunkingMethod
        chunker = UnifiedDocumentChunker()
        
        chunks = chunker.chunk_document(
            text=content,
            document_id=f"download_{attachment['id']}",
            document_type=DocumentType.LEGAL_ORDINANCE,
            chunking_method=ChunkingMethod.ARTICLE_BASED
        )
        
        processing_time = time.time() - start_time
        
        download_results.append({
            "filename": attachment["title"],
            "size": attachment["size"],
            "chunks": len(chunks),
            "processing_time": processing_time,
            "disk_usage": len(mock_texts[attachment["title"]])  # Mock 디스크 사용량
        })
        
        # 테스트 파일 정리
        download_path.unlink()
    
    download_total_time = time.time() - download_start
    
    # 결과 정리
    results["streaming_method"] = {
        "total_time": streaming_total_time,
        "files": streaming_results,
        "total_files": len(streaming_results),
        "total_chunks": sum(r["chunks"] for r in streaming_results),
        "total_memory_usage": sum(r["memory_usage"] for r in streaming_results)
    }
    
    results["download_method"] = {
        "total_time": download_total_time,
        "files": download_results,
        "total_files": len(download_results),
        "total_chunks": sum(r["chunks"] for r in download_results),
        "total_disk_usage": sum(r["disk_usage"] for r in download_results)
    }
    
    # 성능 비교
    results["comparison"] = {
        "time_difference": download_total_time - streaming_total_time,
        "time_improvement_percent": ((download_total_time - streaming_total_time) / download_total_time) * 100,
        "memory_vs_disk": {
            "streaming_memory": results["streaming_method"]["total_memory_usage"],
            "download_disk": results["download_method"]["total_disk_usage"]
        },
        "recommendation": "streaming" if streaming_total_time < download_total_time else "download"
    }
    
    # 결과 저장
    output_file = Path("./data/performance_comparison.json")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    logger.info(f"성능 비교 결과 저장: {output_file}")
    
    return results

def generate_mock_text(word_count: int) -> str:
    """Mock 텍스트 생성"""
    base_text = """
    제1조 (목적) 이 조례는 용인시의회 소속 공무원의 후생복지에 관한 기본적인 사항을 정함으로써 공무원의 다양한 복지수요를 효과적으로 충족시키고, 공무원이 건강하고 활기차게 근무할 수 있는 여건을 조성하여 용인시의회의 생산성을 높이는 것을 목적으로 한다.
    
    제2조 (정의) 이 조례에서 사용하는 용어의 뜻은 다음 각 호와 같다.
    1. "소속 공무원"이란 용인시의회에 소속된 공무원을 말한다.
    2. "후생복지제도"란 용인시의회 소속 공무원의 보건, 휴양, 안전후생 등에 관한 복지제도, 시설 운영 등의 사업을 말한다.
    3. "맞춤형 복지제도"란 사전에 설계되어 제공되는 복지혜택 중에서 공무원이 본인의 선호와 필요에 따라 개별적으로 부여된 복지점수를 사용하여 자신에게 적합한 복지혜택을 선택하는 제도를 말한다.
    """
    
    # 단어 수에 맞게 텍스트 반복
    words = base_text.split()
    target_words = word_count
    repeated_text = []
    
    while len(repeated_text) < target_words:
        repeated_text.extend(words)
    
    return " ".join(repeated_text[:target_words])

def analyze_results(results: dict):
    """결과 분석 및 권장사항 출력"""
    
    logger.info("=== 성능 비교 결과 분석 ===")
    
    streaming = results["streaming_method"]
    download = results["download_method"]
    comparison = results["comparison"]
    
    logger.info(f"스트리밍 방식 총 처리 시간: {streaming['total_time']:.2f}초")
    logger.info(f"다운로드 방식 총 처리 시간: {download['total_time']:.2f}초")
    logger.info(f"시간 차이: {comparison['time_difference']:.2f}초")
    logger.info(f"성능 개선율: {comparison['time_improvement_percent']:.1f}%")
    
    logger.info(f"스트리밍 방식 메모리 사용량: {streaming['total_memory_usage']:,} bytes")
    logger.info(f"다운로드 방식 디스크 사용량: {download['total_disk_usage']:,} bytes")
    
    logger.info(f"권장 방식: {comparison['recommendation'].upper()}")
    
    # 상세 분석
    logger.info("\n=== 파일별 상세 분석 ===")
    for i, (streaming_file, download_file) in enumerate(zip(streaming["files"], download["files"])):
        logger.info(f"\n파일 {i+1}: {streaming_file['filename']}")
        logger.info(f"  스트리밍 처리 시간: {streaming_file['processing_time']:.2f}초")
        logger.info(f"  다운로드 처리 시간: {download_file['processing_time']:.2f}초")
        logger.info(f"  청크 수: {streaming_file['chunks']}개")
        
        if streaming_file['processing_time'] < download_file['processing_time']:
            improvement = ((download_file['processing_time'] - streaming_file['processing_time']) / download_file['processing_time']) * 100
            logger.info(f"  스트리밍이 {improvement:.1f}% 빠름")
        else:
            logger.info(f"  다운로드가 더 빠름")

async def main():
    """메인 테스트 함수"""
    results = await test_streaming_vs_download()
    
    if "error" not in results:
        analyze_results(results)
    
    logger.info("=== 성능 비교 테스트 완료 ===")

if __name__ == "__main__":
    asyncio.run(main())




