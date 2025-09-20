"""
데이터 전처리 유틸리티

공통 유틸리티 함수와 클래스들을 포함합니다.
"""

import logging
from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field
from enum import Enum

logger = logging.getLogger(__name__)


class ProcessingStatus(str, Enum):
    """처리 상태 열거형"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class DataValidationError(Exception):
    """데이터 검증 오류"""
    pass


class ProcessingConfig(BaseModel):
    """전처리 설정 클래스"""
    
    # 텍스트 처리 설정
    max_text_length: int = Field(default=1000000, description="최대 텍스트 길이")
    min_text_length: int = Field(default=10, description="최소 텍스트 길이")
    remove_special_chars: bool = Field(default=True, description="특수문자 제거 여부")
    normalize_whitespace: bool = Field(default=True, description="공백 정규화 여부")
    
    # PDF 처리 설정
    extract_images: bool = Field(default=False, description="PDF 이미지 추출 여부")
    extract_tables: bool = Field(default=True, description="PDF 테이블 추출 여부")
    max_pages: int = Field(default=1000, description="최대 페이지 수")
    
    # DOCX 처리 설정
    extract_styles: bool = Field(default=True, description="스타일 정보 추출 여부")
    extract_tables: bool = Field(default=True, description="테이블 추출 여부")
    extract_metadata: bool = Field(default=True, description="메타데이터 추출 여부")
    
    # 이미지 처리 설정
    enable_ocr: bool = Field(default=True, description="OCR 활성화 여부")
    ocr_language: str = Field(default="kor+eng", description="OCR 언어 설정")
    max_image_size: int = Field(default=5000000, description="최대 이미지 크기 (바이트)")
    thumbnail_size: tuple = Field(default=(300, 300), description="썸네일 크기")
    
    # 일반 설정
    enable_logging: bool = Field(default=True, description="로깅 활성화 여부")
    log_level: str = Field(default="INFO", description="로그 레벨")
    max_workers: int = Field(default=4, description="최대 워커 수")
    timeout: int = Field(default=300, description="처리 타임아웃 (초)")
    
    class Config:
        """Pydantic 설정"""
        use_enum_values = True
        validate_assignment = True


class ProcessingResult(BaseModel):
    """처리 결과 클래스"""
    
    status: ProcessingStatus = Field(description="처리 상태")
    file_path: str = Field(description="파일 경로")
    file_type: str = Field(description="파일 타입")
    result: Optional[Dict[str, Any]] = Field(default=None, description="처리 결과")
    error: Optional[str] = Field(default=None, description="오류 메시지")
    processing_time: float = Field(description="처리 시간 (초)")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="메타데이터")
    
    class Config:
        """Pydantic 설정"""
        use_enum_values = True


class BatchProcessingResult(BaseModel):
    """배치 처리 결과 클래스"""
    
    total_files: int = Field(description="총 파일 수")
    processed_files: int = Field(description="처리된 파일 수")
    failed_files: int = Field(description="실패한 파일 수")
    results: List[ProcessingResult] = Field(description="처리 결과 리스트")
    total_processing_time: float = Field(description="총 처리 시간 (초)")
    
    class Config:
        """Pydantic 설정"""
        use_enum_values = True


def validate_file_path(file_path: str) -> bool:
    """
    파일 경로 검증
    
    Args:
        file_path: 검증할 파일 경로
        
    Returns:
        유효한 경로인지 여부
    """
    try:
        from pathlib import Path
        path = Path(file_path)
        return path.exists() and path.is_file()
    except Exception:
        return False


def validate_file_type(file_path: str, allowed_types: List[str]) -> bool:
    """
    파일 타입 검증
    
    Args:
        file_path: 검증할 파일 경로
        allowed_types: 허용된 파일 타입 리스트
        
    Returns:
        허용된 타입인지 여부
    """
    try:
        from pathlib import Path
        path = Path(file_path)
        file_type = path.suffix.lower().lstrip('.')
        return file_type in allowed_types
    except Exception:
        return False


def get_file_type(file_path: str) -> str:
    """
    파일 타입 추출
    
    Args:
        file_path: 파일 경로
        
    Returns:
        파일 타입 (확장자)
    """
    try:
        from pathlib import Path
        path = Path(file_path)
        return path.suffix.lower().lstrip('.')
    except Exception:
        return "unknown"


def format_file_size(size_bytes: int) -> str:
    """
    파일 크기 포맷팅
    
    Args:
        size_bytes: 바이트 크기
        
    Returns:
        포맷된 크기 문자열
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"


def sanitize_filename(filename: str) -> str:
    """
    파일명 정리 (안전한 문자만 유지)
    
    Args:
        filename: 정리할 파일명
        
    Returns:
        정리된 파일명
    """
    import re
    
    # 안전하지 않은 문자 제거
    safe_filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # 연속된 언더스코어 정리
    safe_filename = re.sub(r'_+', '_', safe_filename)
    
    # 앞뒤 공백 및 언더스코어 제거
    safe_filename = safe_filename.strip(' _')
    
    return safe_filename or "unnamed_file"


def create_processing_logger(name: str, level: str = "INFO") -> logging.Logger:
    """
    전처리용 로거 생성
    
    Args:
        name: 로거 이름
        level: 로그 레벨
        
    Returns:
        설정된 로거
    """
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    
    logger.setLevel(getattr(logging, level.upper()))
    return logger


def calculate_processing_stats(results: List[ProcessingResult]) -> Dict[str, Any]:
    """
    처리 통계 계산
    
    Args:
        results: 처리 결과 리스트
        
    Returns:
        통계 정보 딕셔너리
    """
    total_files = len(results)
    completed_files = len([r for r in results if r.status == ProcessingStatus.COMPLETED])
    failed_files = len([r for r in results if r.status == ProcessingStatus.FAILED])
    
    total_time = sum(r.processing_time for r in results)
    avg_time = total_time / total_files if total_files > 0 else 0
    
    file_types = {}
    for result in results:
        file_type = result.file_type
        if file_type not in file_types:
            file_types[file_type] = {"total": 0, "completed": 0, "failed": 0}
        
        file_types[file_type]["total"] += 1
        if result.status == ProcessingStatus.COMPLETED:
            file_types[file_type]["completed"] += 1
        elif result.status == ProcessingStatus.FAILED:
            file_types[file_type]["failed"] += 1
    
    return {
        "total_files": total_files,
        "completed_files": completed_files,
        "failed_files": failed_files,
        "success_rate": (completed_files / total_files * 100) if total_files > 0 else 0,
        "total_processing_time": total_time,
        "average_processing_time": avg_time,
        "file_types": file_types
    }
