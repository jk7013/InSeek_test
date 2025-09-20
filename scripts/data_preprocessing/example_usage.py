"""
데이터 전처리 사용 예시 스크립트

다양한 데이터 전처리 기능의 사용 예시를 제공합니다.
"""

import asyncio
import logging
from pathlib import Path
import sys

# 상위 디렉토리의 app 모듈 import를 위한 경로 설정
sys.path.append(str(Path(__file__).parent.parent.parent))

from app.data_processing import DataPreprocessor, ProcessingConfig
from .batch_processor import BatchProcessor
from .file_converter import FileConverter
from .data_validator import DataValidator

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def example_single_file_processing():
    """단일 파일 전처리 예시"""
    print("=== 단일 파일 전처리 예시 ===")
    
    # 전처리기 생성
    config = ProcessingConfig(
        max_text_length=100000,
        enable_ocr=True
    )
    processor = DataPreprocessor(config)
    
    # 예시 텍스트 전처리
    sample_text = """
    안녕하세요. 이것은 테스트 텍스트입니다.
    여러 문장으로 구성되어 있습니다.
    데이터 전처리를 테스트하고 있습니다.
    """
    
    try:
        result = await processor.process_text(sample_text, source="example")
        print(f"원본 길이: {result['metadata']['original_length']}")
        print(f"처리된 길이: {len(result['text'])}")
        print(f"문장 수: {len(result['sentences'])}")
        print(f"단어 수: {len(result['words'])}")
        print(f"키워드: {result['keywords']}")
        print(f"요약: {result['summary']}")
        
    except Exception as e:
        print(f"텍스트 전처리 실패: {str(e)}")


async def example_batch_processing():
    """배치 처리 예시"""
    print("\n=== 배치 처리 예시 ===")
    
    # 배치 프로세서 생성
    config = ProcessingConfig(max_workers=2)
    batch_processor = BatchProcessor(config)
    
    # 예시 파일 목록 (실제 파일이 없으므로 시뮬레이션)
    print("배치 처리 시뮬레이션...")
    print("- PDF 파일 처리")
    print("- DOCX 파일 처리") 
    print("- TXT 파일 처리")
    print("- 이미지 파일 처리")
    
    # 실제로는 다음과 같이 사용:
    # result = await batch_processor.process_directory(
    #     input_dir="./input",
    #     output_dir="./output",
    #     file_patterns=["*.pdf", "*.docx", "*.txt"]
    # )


async def example_file_conversion():
    """파일 변환 예시"""
    print("\n=== 파일 변환 예시 ===")
    
    converter = FileConverter()
    
    # 지원하는 변환 목록 출력
    supported_conversions = converter.get_supported_conversions()
    print("지원하는 파일 변환:")
    for source_format, target_formats in supported_conversions.items():
        print(f"  {source_format} → {', '.join(target_formats)}")
    
    # 실제로는 다음과 같이 사용:
    # result = await converter.convert_directory(
    #     input_dir="./input",
    #     output_dir="./output",
    #     target_format="txt"
    # )


async def example_data_validation():
    """데이터 검증 예시"""
    print("\n=== 데이터 검증 예시 ===")
    
    validator = DataValidator()
    
    # 검증 규칙 출력
    rules = validator.get_validation_rules()
    print("현재 검증 규칙:")
    for key, value in rules.items():
        print(f"  {key}: {value}")
    
    # 실제로는 다음과 같이 사용:
    # result = await validator.validate_directory("./input")


async def example_api_usage():
    """API 사용 예시"""
    print("\n=== API 사용 예시 ===")
    
    print("데이터 전처리 API 엔드포인트:")
    print("1. POST /api/data-processing/documents/upload")
    print("   - 단일 문서 업로드 및 전처리")
    print("   - 파일: multipart/form-data")
    print("   - 응답: 전처리된 데이터")
    
    print("\n2. POST /api/data-processing/text/process")
    print("   - 텍스트 전처리")
    print("   - 파라미터: text, source")
    print("   - 응답: 전처리된 텍스트")
    
    print("\n3. POST /api/data-processing/documents/batch-upload")
    print("   - 배치 문서 업로드 및 전처리")
    print("   - 파일: multipart/form-data (여러 파일)")
    print("   - 응답: 배치 처리 결과")
    
    print("\n4. GET /api/data-processing/supported-formats")
    print("   - 지원하는 파일 포맷 조회")
    print("   - 응답: 지원 포맷 목록")
    
    print("\n5. GET /api/data-processing/processing-stats")
    print("   - 전처리 통계 조회")
    print("   - 응답: 처리 통계 정보")


async def example_cli_usage():
    """CLI 사용 예시"""
    print("\n=== CLI 사용 예시 ===")
    
    print("배치 처리 스크립트 사용법:")
    print("\n1. 디렉토리 배치 처리:")
    print("   python scripts/data_preprocessing/main.py process-dir -i ./input -o ./output")
    
    print("\n2. 특정 파일 패턴만 처리:")
    print("   python scripts/data_preprocessing/main.py process-dir -i ./input -o ./output -p '*.pdf' '*.docx'")
    
    print("\n3. 파일 리스트 처리:")
    print("   python scripts/data_preprocessing/main.py process-files -f file1.pdf file2.docx -o ./output")
    
    print("\n4. 파일 형식 변환:")
    print("   python scripts/data_preprocessing/main.py convert -i ./input -o ./output -t txt")
    
    print("\n5. 데이터 검증:")
    print("   python scripts/data_preprocessing/main.py validate -i ./input")


async def main():
    """메인 실행 함수"""
    print("InSeek 데이터 전처리 시스템 사용 예시")
    print("=" * 50)
    
    try:
        # 각 예시 실행
        await example_single_file_processing()
        await example_batch_processing()
        await example_file_conversion()
        await example_data_validation()
        await example_api_usage()
        await example_cli_usage()
        
        print("\n" + "=" * 50)
        print("모든 예시가 완료되었습니다! 🎉")
        print("\n더 자세한 정보는 다음을 참고하세요:")
        print("- API 문서: http://localhost:8000/docs")
        print("- README.md: 프로젝트 루트의 README.md")
        print("- 소스 코드: app/data_processing/ 및 scripts/data_preprocessing/")
        
    except Exception as e:
        logger.error(f"예시 실행 중 오류 발생: {str(e)}")
        print(f"오류가 발생했습니다: {str(e)}")


if __name__ == "__main__":
    asyncio.run(main())
