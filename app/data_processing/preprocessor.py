"""
메인 데이터 전처리 클래스

실시간 데이터 전처리를 위한 메인 클래스입니다.
"""

from typing import Dict, List, Optional, Union, Any
from pathlib import Path
import logging
from datetime import datetime

from .processors.text import TextProcessor
from .processors.pdf import PDFProcessor
from .processors.docx import DOCXProcessor
from .processors.image import ImageProcessor
from .utils import DataValidationError, ProcessingConfig

logger = logging.getLogger(__name__)


class DataPreprocessor:
    """데이터 전처리 메인 클래스"""
    
    def __init__(self, config: Optional[ProcessingConfig] = None):
        """
        데이터 전처리기 초기화
        
        Args:
            config: 전처리 설정 (기본값 사용시 None)
        """
        self.config = config or ProcessingConfig()
        self.text_processor = TextProcessor(self.config)
        self.pdf_processor = PDFProcessor(self.config)
        self.docx_processor = DOCXProcessor(self.config)
        self.image_processor = ImageProcessor(self.config)
        
        logger.info("DataPreprocessor 초기화 완료")
    
    async def process_document(
        self, 
        file_path: Union[str, Path], 
        file_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        문서 전처리
        
        Args:
            file_path: 파일 경로
            file_type: 파일 타입 (자동 감지시 None)
            
        Returns:
            전처리된 데이터 딕셔너리
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise DataValidationError(f"파일이 존재하지 않습니다: {file_path}")
        
        # 파일 타입 자동 감지
        if file_type is None:
            file_type = self._detect_file_type(file_path)
        
        logger.info(f"문서 전처리 시작: {file_path} (타입: {file_type})")
        
        try:
            # 파일 타입별 처리
            if file_type == "pdf":
                result = await self.pdf_processor.process(file_path)
            elif file_type == "docx":
                result = await self.docx_processor.process(file_path)
            elif file_type in ["jpg", "jpeg", "png", "gif"]:
                result = await self.image_processor.process(file_path)
            elif file_type == "txt":
                result = await self.text_processor.process(file_path)
            else:
                raise DataValidationError(f"지원하지 않는 파일 타입: {file_type}")
            
            # 메타데이터 추가
            result["metadata"] = {
                "file_name": file_path.name,
                "file_type": file_type,
                "file_size": file_path.stat().st_size,
                "processed_at": datetime.now().isoformat(),
                "processor_version": "1.0.0"
            }
            
            logger.info(f"문서 전처리 완료: {file_path}")
            return result
            
        except Exception as e:
            logger.error(f"문서 전처리 실패: {file_path} - {str(e)}")
            raise DataValidationError(f"문서 전처리 실패: {str(e)}")
    
    async def process_text(self, text: str, source: Optional[str] = None) -> Dict[str, Any]:
        """
        텍스트 전처리
        
        Args:
            text: 전처리할 텍스트
            source: 텍스트 출처 (선택사항)
            
        Returns:
            전처리된 텍스트 데이터
        """
        logger.info(f"텍스트 전처리 시작 (길이: {len(text)})")
        
        try:
            result = await self.text_processor.process_text(text)
            
            # 메타데이터 추가
            result["metadata"] = {
                "source": source or "unknown",
                "original_length": len(text),
                "processed_at": datetime.now().isoformat(),
                "processor_version": "1.0.0"
            }
            
            logger.info(f"텍스트 전처리 완료 (길이: {len(result['text'])})")
            return result
            
        except Exception as e:
            logger.error(f"텍스트 전처리 실패: {str(e)}")
            raise DataValidationError(f"텍스트 전처리 실패: {str(e)}")
    
    async def batch_process(
        self, 
        file_paths: List[Union[str, Path]], 
        file_types: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        배치 문서 전처리
        
        Args:
            file_paths: 파일 경로 리스트
            file_types: 파일 타입 리스트 (자동 감지시 None)
            
        Returns:
            전처리된 데이터 리스트
        """
        logger.info(f"배치 전처리 시작: {len(file_paths)}개 파일")
        
        results = []
        file_types = file_types or [None] * len(file_paths)
        
        for file_path, file_type in zip(file_paths, file_types):
            try:
                result = await self.process_document(file_path, file_type)
                results.append(result)
            except Exception as e:
                logger.error(f"배치 전처리 실패: {file_path} - {str(e)}")
                results.append({
                    "error": str(e),
                    "file_path": str(file_path),
                    "metadata": {
                        "file_name": Path(file_path).name,
                        "processed_at": datetime.now().isoformat(),
                        "status": "failed"
                    }
                })
        
        logger.info(f"배치 전처리 완료: {len(results)}개 결과")
        return results
    
    def _detect_file_type(self, file_path: Path) -> str:
        """파일 타입 자동 감지"""
        suffix = file_path.suffix.lower().lstrip('.')
        
        supported_types = {
            'pdf': 'pdf',
            'docx': 'docx',
            'doc': 'docx',
            'txt': 'txt',
            'jpg': 'jpg',
            'jpeg': 'jpg',
            'png': 'png',
            'gif': 'gif'
        }
        
        return supported_types.get(suffix, 'unknown')
    
    def get_supported_formats(self) -> List[str]:
        """지원하는 파일 포맷 리스트 반환"""
        return ['pdf', 'docx', 'txt', 'jpg', 'jpeg', 'png', 'gif']
    
    def get_processing_stats(self) -> Dict[str, Any]:
        """전처리 통계 정보 반환"""
        return {
            "supported_formats": self.get_supported_formats(),
            "config": self.config.dict() if hasattr(self.config, 'dict') else str(self.config),
            "processors": {
                "text": self.text_processor.get_stats(),
                "pdf": self.pdf_processor.get_stats(),
                "docx": self.docx_processor.get_stats(),
                "image": self.image_processor.get_stats()
            }
        }
