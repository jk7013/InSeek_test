"""
데이터 전처리 API 엔드포인트

실시간 데이터 전처리를 위한 API 엔드포인트들을 제공합니다.
"""

import logging
from typing import List, Optional, Union
from fastapi import APIRouter, HTTPException, UploadFile, File, Form, BackgroundTasks
from fastapi.responses import JSONResponse
from pathlib import Path
import tempfile
import os
import time

from ...data_processing import DataPreprocessor, ProcessingConfig, DataValidationError
from ...data_processing.utils import ProcessingResult, ProcessingStatus, BatchProcessingResult
from ...core.config import get_settings

logger = logging.getLogger(__name__)
router = APIRouter()
settings = get_settings()

# 전역 전처리기 인스턴스
preprocessor = None


def get_preprocessor() -> DataPreprocessor:
    """전처리기 인스턴스 반환 (싱글톤 패턴)"""
    global preprocessor
    if preprocessor is None:
        config = ProcessingConfig(
            max_text_length=settings.MAX_FILE_SIZE,
            max_workers=settings.MAX_WORKERS,
            timeout=settings.WORKFLOW_MAX_DURATION
        )
        preprocessor = DataPreprocessor(config)
    return preprocessor


@router.post("/documents/upload", summary="문서 업로드 및 전처리")
async def upload_and_process_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    file_type: Optional[str] = Form(None)
):
    """
    문서를 업로드하고 전처리를 수행합니다.
    
    - **file**: 업로드할 파일
    - **file_type**: 파일 타입 (자동 감지시 생략 가능)
    """
    try:
        # 파일 검증
        if not file.filename:
            raise HTTPException(status_code=400, detail="파일명이 없습니다.")
        
        # 임시 파일로 저장
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name
        
        try:
            # 전처리 수행
            processor = get_preprocessor()
            result = await processor.process_document(temp_file_path, file_type)
            
            # 백그라운드에서 임시 파일 삭제
            background_tasks.add_task(os.unlink, temp_file_path)
            
            return JSONResponse(
                status_code=200,
                content={
                    "message": "문서 전처리 완료",
                    "file_name": file.filename,
                    "file_type": result["metadata"]["file_type"],
                    "file_size": result["metadata"]["file_size"],
                    "processed_at": result["metadata"]["processed_at"],
                    "result": result
                }
            )
            
        except Exception as e:
            # 오류 발생시 임시 파일 삭제
            background_tasks.add_task(os.unlink, temp_file_path)
            raise e
            
    except DataValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"문서 업로드 및 전처리 실패: {str(e)}")
        raise HTTPException(status_code=500, detail=f"문서 전처리 실패: {str(e)}")


@router.post("/text/process", summary="텍스트 전처리")
async def process_text(
    text: str = Form(...),
    source: Optional[str] = Form(None)
):
    """
    텍스트를 전처리합니다.
    
    - **text**: 전처리할 텍스트
    - **source**: 텍스트 출처 (선택사항)
    """
    try:
        processor = get_preprocessor()
        result = await processor.process_text(text, source)
        
        return JSONResponse(
            status_code=200,
            content={
                "message": "텍스트 전처리 완료",
                "source": source,
                "original_length": result["metadata"]["original_length"],
                "processed_length": len(result["text"]),
                "processed_at": result["metadata"]["processed_at"],
                "result": result
            }
        )
        
    except DataValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"텍스트 전처리 실패: {str(e)}")
        raise HTTPException(status_code=500, detail=f"텍스트 전처리 실패: {str(e)}")


@router.post("/documents/batch-upload", summary="배치 문서 업로드 및 전처리")
async def batch_upload_and_process_documents(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...)
):
    """
    여러 문서를 업로드하고 배치 전처리를 수행합니다.
    
    - **files**: 업로드할 파일 리스트
    """
    try:
        if not files:
            raise HTTPException(status_code=400, detail="업로드할 파일이 없습니다.")
        
        # 임시 파일들 저장
        temp_files = []
        file_types = []
        
        for file in files:
            if not file.filename:
                continue
                
            with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as temp_file:
                content = await file.read()
                temp_file.write(content)
                temp_files.append(temp_file.name)
                file_types.append(None)  # 자동 감지
        
        try:
            # 배치 전처리 수행
            processor = get_preprocessor()
            results = await processor.batch_process(temp_files, file_types)
            
            # 백그라운드에서 임시 파일들 삭제
            for temp_file in temp_files:
                background_tasks.add_task(os.unlink, temp_file)
            
            # 통계 계산
            total_files = len(results)
            completed_files = len([r for r in results if "error" not in r])
            failed_files = total_files - completed_files
            
            return JSONResponse(
                status_code=200,
                content={
                    "message": "배치 문서 전처리 완료",
                    "total_files": total_files,
                    "completed_files": completed_files,
                    "failed_files": failed_files,
                    "success_rate": (completed_files / total_files * 100) if total_files > 0 else 0,
                    "results": results
                }
            )
            
        except Exception as e:
            # 오류 발생시 임시 파일들 삭제
            for temp_file in temp_files:
                background_tasks.add_task(os.unlink, temp_file)
            raise e
            
    except DataValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"배치 문서 전처리 실패: {str(e)}")
        raise HTTPException(status_code=500, detail=f"배치 문서 전처리 실패: {str(e)}")


@router.get("/supported-formats", summary="지원하는 파일 포맷 조회")
async def get_supported_formats():
    """지원하는 파일 포맷 리스트를 반환합니다."""
    try:
        processor = get_preprocessor()
        formats = processor.get_supported_formats()
        
        return JSONResponse(
            status_code=200,
            content={
                "supported_formats": formats,
                "total_count": len(formats)
            }
        )
        
    except Exception as e:
        logger.error(f"지원 포맷 조회 실패: {str(e)}")
        raise HTTPException(status_code=500, detail=f"지원 포맷 조회 실패: {str(e)}")


@router.get("/processing-stats", summary="전처리 통계 조회")
async def get_processing_stats():
    """전처리 통계 정보를 반환합니다."""
    try:
        processor = get_preprocessor()
        stats = processor.get_processing_stats()
        
        return JSONResponse(
            status_code=200,
            content={
                "message": "전처리 통계 조회 완료",
                "stats": stats
            }
        )
        
    except Exception as e:
        logger.error(f"전처리 통계 조회 실패: {str(e)}")
        raise HTTPException(status_code=500, detail=f"전처리 통계 조회 실패: {str(e)}")


@router.post("/documents/validate", summary="문서 검증")
async def validate_document(
    file: UploadFile = File(...)
):
    """
    문서의 유효성을 검증합니다.
    
    - **file**: 검증할 파일
    """
    try:
        if not file.filename:
            raise HTTPException(status_code=400, detail="파일명이 없습니다.")
        
        # 파일 타입 검증
        processor = get_preprocessor()
        supported_formats = processor.get_supported_formats()
        
        file_type = Path(file.filename).suffix.lower().lstrip('.')
        is_valid_type = file_type in supported_formats
        
        # 파일 크기 검증
        content = await file.read()
        file_size = len(content)
        is_valid_size = file_size <= settings.MAX_FILE_SIZE
        
        return JSONResponse(
            status_code=200,
            content={
                "message": "문서 검증 완료",
                "file_name": file.filename,
                "file_type": file_type,
                "file_size": file_size,
                "is_valid_type": is_valid_type,
                "is_valid_size": is_valid_size,
                "is_valid": is_valid_type and is_valid_size,
                "max_file_size": settings.MAX_FILE_SIZE,
                "supported_formats": supported_formats
            }
        )
        
    except Exception as e:
        logger.error(f"문서 검증 실패: {str(e)}")
        raise HTTPException(status_code=500, detail=f"문서 검증 실패: {str(e)}")


@router.post("/documents/cleanup", summary="임시 파일 정리")
async def cleanup_temp_files():
    """임시 파일들을 정리합니다."""
    try:
        # 임시 디렉토리 정리
        temp_dir = tempfile.gettempdir()
        cleaned_files = 0
        
        for file_path in Path(temp_dir).glob("tmp*"):
            try:
                if file_path.is_file():
                    file_path.unlink()
                    cleaned_files += 1
            except Exception:
                continue
        
        return JSONResponse(
            status_code=200,
            content={
                "message": "임시 파일 정리 완료",
                "cleaned_files": cleaned_files
            }
        )
        
    except Exception as e:
        logger.error(f"임시 파일 정리 실패: {str(e)}")
        raise HTTPException(status_code=500, detail=f"임시 파일 정리 실패: {str(e)}")




