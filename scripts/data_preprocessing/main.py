"""
배치 데이터 전처리 메인 스크립트

사용자 친화적인 인터페이스를 제공하는 메인 스크립트입니다.
"""

import asyncio
import logging
import sys
from pathlib import Path
from typing import List, Optional
import argparse

# 상위 디렉토리의 app 모듈 import를 위한 경로 설정
sys.path.append(str(Path(__file__).parent.parent.parent))

from app.data_processing import ProcessingConfig
from .batch_processor import BatchProcessor
from .file_converter import FileConverter
from .data_validator import DataValidator

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('data_preprocessing.log', encoding='utf-8')
    ]
)

logger = logging.getLogger(__name__)


class DataPreprocessingCLI:
    """데이터 전처리 CLI 클래스"""
    
    def __init__(self):
        """CLI 초기화"""
        self.batch_processor = None
        self.file_converter = None
        self.data_validator = None
        
        logger.info("DataPreprocessingCLI 초기화 완료")
    
    async def process_directory(
        self,
        input_dir: str,
        output_dir: str,
        file_patterns: Optional[List[str]] = None,
        recursive: bool = True,
        workers: int = 4
    ):
        """디렉토리 배치 처리"""
        try:
            config = ProcessingConfig(max_workers=workers)
            self.batch_processor = BatchProcessor(config)
            
            result = await self.batch_processor.process_directory(
                input_dir=input_dir,
                output_dir=output_dir,
                file_patterns=file_patterns,
                recursive=recursive
            )
            
            self._print_result_summary(result)
            return result
            
        except Exception as e:
            logger.error(f"디렉토리 배치 처리 실패: {str(e)}")
            raise
    
    async def process_file_list(
        self,
        file_paths: List[str],
        output_dir: str,
        workers: int = 4
    ):
        """파일 리스트 배치 처리"""
        try:
            config = ProcessingConfig(max_workers=workers)
            self.batch_processor = BatchProcessor(config)
            
            result = await self.batch_processor.process_file_list(
                file_paths=file_paths,
                output_dir=output_dir
            )
            
            self._print_result_summary(result)
            return result
            
        except Exception as e:
            logger.error(f"파일 리스트 배치 처리 실패: {str(e)}")
            raise
    
    async def convert_files(
        self,
        input_dir: str,
        output_dir: str,
        target_format: str,
        file_patterns: Optional[List[str]] = None
    ):
        """파일 형식 변환"""
        try:
            self.file_converter = FileConverter()
            
            result = await self.file_converter.convert_directory(
                input_dir=input_dir,
                output_dir=output_dir,
                target_format=target_format,
                file_patterns=file_patterns
            )
            
            print(f"\n=== 파일 변환 완료 ===")
            print(f"변환된 파일 수: {result['converted_files']}")
            print(f"실패한 파일 수: {result['failed_files']}")
            print(f"출력 디렉토리: {output_dir}")
            
            return result
            
        except Exception as e:
            logger.error(f"파일 변환 실패: {str(e)}")
            raise
    
    async def validate_data(
        self,
        input_dir: str,
        validation_rules: Optional[dict] = None
    ):
        """데이터 검증"""
        try:
            self.data_validator = DataValidator()
            
            result = await self.data_validator.validate_directory(
                input_dir=input_dir,
                validation_rules=validation_rules
            )
            
            print(f"\n=== 데이터 검증 완료 ===")
            print(f"검증된 파일 수: {result['total_files']}")
            print(f"유효한 파일 수: {result['valid_files']}")
            print(f"무효한 파일 수: {result['invalid_files']}")
            print(f"검증 성공률: {result['valid_files'] / result['total_files'] * 100:.1f}%")
            
            return result
            
        except Exception as e:
            logger.error(f"데이터 검증 실패: {str(e)}")
            raise
    
    def _print_result_summary(self, result):
        """결과 요약 출력"""
        print(f"\n=== 배치 처리 완료 ===")
        print(f"총 파일 수: {result.total_files}")
        print(f"처리된 파일 수: {result.processed_files}")
        print(f"실패한 파일 수: {result.failed_files}")
        print(f"성공률: {result.processed_files / result.total_files * 100:.1f}%")
        print(f"총 처리 시간: {result.total_processing_time:.2f}초")
        print(f"평균 처리 시간: {result.total_processing_time / result.total_files:.2f}초/파일")
        
        # 실패한 파일 목록 출력
        failed_files = [r for r in result.results if r.status.value == "failed"]
        if failed_files:
            print(f"\n실패한 파일 목록:")
            for failed in failed_files:
                print(f"  - {failed.file_path}: {failed.error}")


async def main():
    """메인 실행 함수"""
    parser = argparse.ArgumentParser(
        description="데이터 전처리 스크립트",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
사용 예시:
  # 디렉토리 배치 처리
  python main.py process-dir -i ./input -o ./output
  
  # 특정 파일 패턴만 처리
  python main.py process-dir -i ./input -o ./output -p "*.pdf" "*.docx"
  
  # 파일 리스트 처리
  python main.py process-files -f file1.pdf file2.docx -o ./output
  
  # 파일 형식 변환
  python main.py convert -i ./input -o ./output -t txt
  
  # 데이터 검증
  python main.py validate -i ./input
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='사용 가능한 명령어')
    
    # 디렉토리 배치 처리 명령어
    process_dir_parser = subparsers.add_parser('process-dir', help='디렉토리 배치 처리')
    process_dir_parser.add_argument('-i', '--input', required=True, help='입력 디렉토리 경로')
    process_dir_parser.add_argument('-o', '--output', required=True, help='출력 디렉토리 경로')
    process_dir_parser.add_argument('-p', '--patterns', nargs='+', help='파일 패턴 리스트')
    process_dir_parser.add_argument('-r', '--recursive', action='store_true', help='하위 디렉토리 재귀 처리')
    process_dir_parser.add_argument('-w', '--workers', type=int, default=4, help='동시 처리 수')
    
    # 파일 리스트 처리 명령어
    process_files_parser = subparsers.add_parser('process-files', help='파일 리스트 처리')
    process_files_parser.add_argument('-f', '--files', nargs='+', required=True, help='처리할 파일 경로 리스트')
    process_files_parser.add_argument('-o', '--output', required=True, help='출력 디렉토리 경로')
    process_files_parser.add_argument('-w', '--workers', type=int, default=4, help='동시 처리 수')
    
    # 파일 변환 명령어
    convert_parser = subparsers.add_parser('convert', help='파일 형식 변환')
    convert_parser.add_argument('-i', '--input', required=True, help='입력 디렉토리 경로')
    convert_parser.add_argument('-o', '--output', required=True, help='출력 디렉토리 경로')
    convert_parser.add_argument('-t', '--target', required=True, help='대상 파일 형식')
    convert_parser.add_argument('-p', '--patterns', nargs='+', help='파일 패턴 리스트')
    
    # 데이터 검증 명령어
    validate_parser = subparsers.add_parser('validate', help='데이터 검증')
    validate_parser.add_argument('-i', '--input', required=True, help='입력 디렉토리 경로')
    validate_parser.add_argument('-r', '--rules', help='검증 규칙 파일 경로')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # CLI 인스턴스 생성
    cli = DataPreprocessingCLI()
    
    try:
        if args.command == 'process-dir':
            await cli.process_directory(
                input_dir=args.input,
                output_dir=args.output,
                file_patterns=args.patterns,
                recursive=args.recursive,
                workers=args.workers
            )
            
        elif args.command == 'process-files':
            await cli.process_file_list(
                file_paths=args.files,
                output_dir=args.output,
                workers=args.workers
            )
            
        elif args.command == 'convert':
            await cli.convert_files(
                input_dir=args.input,
                output_dir=args.output,
                target_format=args.target,
                file_patterns=args.patterns
            )
            
        elif args.command == 'validate':
            validation_rules = None
            if args.rules:
                import json
                with open(args.rules, 'r', encoding='utf-8') as f:
                    validation_rules = json.load(f)
            
            await cli.validate_data(
                input_dir=args.input,
                validation_rules=validation_rules
            )
        
        print("\n처리가 완료되었습니다! 🎉")
        
    except KeyboardInterrupt:
        print("\n사용자에 의해 중단되었습니다.")
        sys.exit(1)
    except Exception as e:
        print(f"\n오류가 발생했습니다: {str(e)}")
        logger.error(f"실행 중 오류 발생: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())




