"""
배치 데이터 전처리 스크립트

대용량 데이터의 배치 전처리를 수행합니다.
"""

import asyncio
import logging
import time
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import json

# 상위 디렉토리의 app 모듈 import를 위한 경로 설정
import sys
sys.path.append(str(Path(__file__).parent.parent.parent))

from app.data_processing import DataPreprocessor, ProcessingConfig
from app.data_processing.utils import ProcessingResult, ProcessingStatus, BatchProcessingResult

logger = logging.getLogger(__name__)


class BatchProcessor:
    """배치 데이터 전처리 클래스"""
    
    def __init__(self, config: Optional[ProcessingConfig] = None):
        """
        배치 프로세서 초기화
        
        Args:
            config: 전처리 설정 (기본값 사용시 None)
        """
        self.config = config or ProcessingConfig()
        self.preprocessor = DataPreprocessor(self.config)
        self.stats = {
            "total_batches": 0,
            "total_files": 0,
            "total_processing_time": 0.0,
            "start_time": None,
            "end_time": None
        }
        
        logger.info("BatchProcessor 초기화 완료")
    
    async def process_directory(
        self, 
        input_dir: str, 
        output_dir: str,
        file_patterns: Optional[List[str]] = None,
        recursive: bool = True
    ) -> BatchProcessingResult:
        """
        디렉토리 내 모든 파일을 배치 처리
        
        Args:
            input_dir: 입력 디렉토리 경로
            output_dir: 출력 디렉토리 경로
            file_patterns: 처리할 파일 패턴 리스트 (예: ["*.pdf", "*.docx"])
            recursive: 하위 디렉토리 재귀 처리 여부
            
        Returns:
            배치 처리 결과
        """
        input_path = Path(input_dir)
        output_path = Path(output_dir)
        
        if not input_path.exists():
            raise ValueError(f"입력 디렉토리가 존재하지 않습니다: {input_dir}")
        
        # 출력 디렉토리 생성
        output_path.mkdir(parents=True, exist_ok=True)
        
        # 파일 목록 수집
        file_paths = self._collect_files(input_path, file_patterns, recursive)
        
        if not file_paths:
            logger.warning(f"처리할 파일이 없습니다: {input_dir}")
            return BatchProcessingResult(
                total_files=0,
                processed_files=0,
                failed_files=0,
                results=[],
                total_processing_time=0.0
            )
        
        logger.info(f"배치 처리 시작: {len(file_paths)}개 파일")
        
        # 배치 처리 수행
        start_time = time.time()
        self.stats["start_time"] = datetime.now()
        
        results = await self._process_files_batch(file_paths, output_path)
        
        end_time = time.time()
        self.stats["end_time"] = datetime.now()
        self.stats["total_processing_time"] = end_time - start_time
        self.stats["total_files"] += len(file_paths)
        self.stats["total_batches"] += 1
        
        # 결과 통계 계산
        processed_files = len([r for r in results if r.status == ProcessingStatus.COMPLETED])
        failed_files = len([r for r in results if r.status == ProcessingStatus.FAILED])
        
        batch_result = BatchProcessingResult(
            total_files=len(file_paths),
            processed_files=processed_files,
            failed_files=failed_files,
            results=results,
            total_processing_time=self.stats["total_processing_time"]
        )
        
        # 결과 저장
        await self._save_batch_results(batch_result, output_path)
        
        logger.info(f"배치 처리 완료: {processed_files}/{len(file_paths)}개 파일 성공")
        return batch_result
    
    async def process_file_list(
        self, 
        file_paths: List[str], 
        output_dir: str
    ) -> BatchProcessingResult:
        """
        파일 리스트를 배치 처리
        
        Args:
            file_paths: 처리할 파일 경로 리스트
            output_dir: 출력 디렉토리 경로
            
        Returns:
            배치 처리 결과
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"파일 리스트 배치 처리 시작: {len(file_paths)}개 파일")
        
        start_time = time.time()
        self.stats["start_time"] = datetime.now()
        
        results = await self._process_files_batch(file_paths, output_path)
        
        end_time = time.time()
        self.stats["end_time"] = datetime.now()
        self.stats["total_processing_time"] = end_time - start_time
        self.stats["total_files"] += len(file_paths)
        self.stats["total_batches"] += 1
        
        # 결과 통계 계산
        processed_files = len([r for r in results if r.status == ProcessingStatus.COMPLETED])
        failed_files = len([r for r in results if r.status == ProcessingStatus.FAILED])
        
        batch_result = BatchProcessingResult(
            total_files=len(file_paths),
            processed_files=processed_files,
            failed_files=failed_files,
            results=results,
            total_processing_time=self.stats["total_processing_time"]
        )
        
        # 결과 저장
        await self._save_batch_results(batch_result, output_path)
        
        logger.info(f"파일 리스트 배치 처리 완료: {processed_files}/{len(file_paths)}개 파일 성공")
        return batch_result
    
    def _collect_files(
        self, 
        input_path: Path, 
        file_patterns: Optional[List[str]], 
        recursive: bool
    ) -> List[Path]:
        """파일 목록 수집"""
        file_paths = []
        
        if file_patterns:
            for pattern in file_patterns:
                if recursive:
                    file_paths.extend(input_path.rglob(pattern))
                else:
                    file_paths.extend(input_path.glob(pattern))
        else:
            # 기본 패턴들
            default_patterns = ["*.pdf", "*.docx", "*.txt", "*.jpg", "*.jpeg", "*.png"]
            for pattern in default_patterns:
                if recursive:
                    file_paths.extend(input_path.rglob(pattern))
                else:
                    file_paths.extend(input_path.glob(pattern))
        
        # 중복 제거 및 정렬
        file_paths = sorted(list(set(file_paths)))
        
        return file_paths
    
    async def _process_files_batch(
        self, 
        file_paths: List[str], 
        output_path: Path
    ) -> List[ProcessingResult]:
        """파일들을 배치로 처리"""
        results = []
        
        # 동시 처리 수 제한
        semaphore = asyncio.Semaphore(self.config.max_workers)
        
        async def process_single_file(file_path: str) -> ProcessingResult:
            async with semaphore:
                start_time = time.time()
                
                try:
                    # 파일 처리
                    result_data = await self.preprocessor.process_document(file_path)
                    
                    # 결과 저장
                    output_file = output_path / f"{Path(file_path).stem}_processed.json"
                    with open(output_file, 'w', encoding='utf-8') as f:
                        json.dump(result_data, f, ensure_ascii=False, indent=2)
                    
                    processing_time = time.time() - start_time
                    
                    return ProcessingResult(
                        status=ProcessingStatus.COMPLETED,
                        file_path=file_path,
                        file_type=result_data["metadata"]["file_type"],
                        result=result_data,
                        error=None,
                        processing_time=processing_time,
                        metadata={
                            "output_file": str(output_file),
                            "file_size": result_data["metadata"]["file_size"]
                        }
                    )
                    
                except Exception as e:
                    processing_time = time.time() - start_time
                    logger.error(f"파일 처리 실패: {file_path} - {str(e)}")
                    
                    return ProcessingResult(
                        status=ProcessingStatus.FAILED,
                        file_path=file_path,
                        file_type=Path(file_path).suffix.lower().lstrip('.'),
                        result=None,
                        error=str(e),
                        processing_time=processing_time,
                        metadata=None
                    )
        
        # 모든 파일을 동시에 처리
        tasks = [process_single_file(str(file_path)) for file_path in file_paths]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 예외 처리
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed_results.append(ProcessingResult(
                    status=ProcessingStatus.FAILED,
                    file_path=str(file_paths[i]),
                    file_type=Path(file_paths[i]).suffix.lower().lstrip('.'),
                    result=None,
                    error=str(result),
                    processing_time=0.0,
                    metadata=None
                ))
            else:
                processed_results.append(result)
        
        return processed_results
    
    async def _save_batch_results(
        self, 
        batch_result: BatchProcessingResult, 
        output_path: Path
    ):
        """배치 처리 결과 저장"""
        try:
            # 결과 요약 저장
            summary_file = output_path / f"batch_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(summary_file, 'w', encoding='utf-8') as f:
                json.dump(batch_result.dict(), f, ensure_ascii=False, indent=2)
            
            # 로그 파일 저장
            log_file = output_path / f"batch_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            with open(log_file, 'w', encoding='utf-8') as f:
                f.write(f"배치 처리 완료\n")
                f.write(f"총 파일 수: {batch_result.total_files}\n")
                f.write(f"처리된 파일 수: {batch_result.processed_files}\n")
                f.write(f"실패한 파일 수: {batch_result.failed_files}\n")
                f.write(f"총 처리 시간: {batch_result.total_processing_time:.2f}초\n")
                f.write(f"평균 처리 시간: {batch_result.total_processing_time / batch_result.total_files:.2f}초/파일\n")
            
            logger.info(f"배치 처리 결과 저장 완료: {summary_file}")
            
        except Exception as e:
            logger.error(f"배치 처리 결과 저장 실패: {str(e)}")
    
    def get_stats(self) -> Dict[str, Any]:
        """처리 통계 반환"""
        return self.stats.copy()


async def main():
    """메인 실행 함수"""
    import argparse
    
    parser = argparse.ArgumentParser(description="배치 데이터 전처리 스크립트")
    parser.add_argument("--input", "-i", required=True, help="입력 디렉토리 경로")
    parser.add_argument("--output", "-o", required=True, help="출력 디렉토리 경로")
    parser.add_argument("--patterns", "-p", nargs="+", help="파일 패턴 리스트")
    parser.add_argument("--recursive", "-r", action="store_true", help="하위 디렉토리 재귀 처리")
    parser.add_argument("--workers", "-w", type=int, default=4, help="동시 처리 수")
    
    args = parser.parse_args()
    
    # 설정 생성
    config = ProcessingConfig(max_workers=args.workers)
    
    # 배치 프로세서 생성
    processor = BatchProcessor(config)
    
    # 배치 처리 수행
    result = await processor.process_directory(
        input_dir=args.input,
        output_dir=args.output,
        file_patterns=args.patterns,
        recursive=args.recursive
    )
    
    # 결과 출력
    print(f"\n=== 배치 처리 완료 ===")
    print(f"총 파일 수: {result.total_files}")
    print(f"처리된 파일 수: {result.processed_files}")
    print(f"실패한 파일 수: {result.failed_files}")
    print(f"성공률: {result.processed_files / result.total_files * 100:.1f}%")
    print(f"총 처리 시간: {result.total_processing_time:.2f}초")
    print(f"평균 처리 시간: {result.total_processing_time / result.total_files:.2f}초/파일")


if __name__ == "__main__":
    asyncio.run(main())



