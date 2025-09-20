"""
이미지 전처리 프로세서

이미지 파일의 전처리를 담당합니다.
"""

import logging
from typing import Dict, List, Any, Optional
from pathlib import Path

try:
    from PIL import Image
    import pytesseract
    IMAGE_AVAILABLE = True
except ImportError:
    IMAGE_AVAILABLE = False

from ..utils import ProcessingConfig

logger = logging.getLogger(__name__)


class ImageProcessor:
    """이미지 전처리 프로세서"""
    
    def __init__(self, config: ProcessingConfig):
        """
        이미지 프로세서 초기화
        
        Args:
            config: 전처리 설정
        """
        self.config = config
        self.stats = {
            "processed_files": 0,
            "total_images": 0,
            "total_characters": 0,
            "total_words": 0
        }
        
        if not IMAGE_AVAILABLE:
            logger.warning("이미지 처리 라이브러리가 설치되지 않았습니다. pip install Pillow pytesseract")
        
        logger.info("ImageProcessor 초기화 완료")
    
    async def process(self, file_path: Path) -> Dict[str, Any]:
        """
        이미지 파일 전처리
        
        Args:
            file_path: 이미지 파일 경로
            
        Returns:
            전처리된 이미지 데이터
        """
        if not IMAGE_AVAILABLE:
            raise ImportError("이미지 처리 라이브러리가 설치되지 않았습니다.")
        
        logger.info(f"이미지 파일 처리 시작: {file_path}")
        
        try:
            # 이미지 열기
            image = Image.open(file_path)
            
            # 이미지 메타데이터 추출
            metadata = await self._extract_image_metadata(image, file_path)
            
            # OCR 텍스트 추출
            ocr_text = await self._extract_ocr_text(image)
            
            # 이미지 전처리 (크기 조정, 필터링 등)
            processed_image = await self._preprocess_image(image)
            
            # 통계 계산
            stats = self._calculate_stats(metadata, ocr_text)
            
            result = {
                "text": ocr_text,
                "metadata": metadata,
                "processed_image": processed_image,
                "stats": stats
            }
            
            # 통계 업데이트
            self.stats["processed_files"] += 1
            self.stats["total_images"] += 1
            self.stats["total_characters"] += len(ocr_text)
            self.stats["total_words"] += len(ocr_text.split())
            
            logger.info(f"이미지 파일 처리 완료: {file_path} (크기: {metadata['width']}x{metadata['height']})")
            return result
            
        except Exception as e:
            logger.error(f"이미지 파일 처리 실패: {file_path} - {str(e)}")
            raise
    
    async def _extract_image_metadata(self, image: Image.Image, file_path: Path) -> Dict[str, Any]:
        """이미지 메타데이터 추출"""
        try:
            metadata = {
                "file_name": file_path.name,
                "file_size": file_path.stat().st_size,
                "format": image.format,
                "mode": image.mode,
                "width": image.width,
                "height": image.height,
                "has_transparency": image.mode in ('RGBA', 'LA') or 'transparency' in image.info
            }
            
            # EXIF 데이터 추출 (있는 경우)
            if hasattr(image, '_getexif') and image._getexif():
                exif = image._getexif()
                if exif:
                    metadata["exif"] = {
                        "orientation": exif.get(274, 1),
                        "datetime": exif.get(306, ""),
                        "make": exif.get(271, ""),
                        "model": exif.get(272, "")
                    }
            
            return metadata
        except Exception as e:
            logger.error(f"이미지 메타데이터 추출 실패: {str(e)}")
            return {}
    
    async def _extract_ocr_text(self, image: Image.Image) -> str:
        """OCR을 사용한 텍스트 추출"""
        try:
            # 이미지 전처리 (OCR 정확도 향상)
            processed_image = await self._prepare_for_ocr(image)
            
            # OCR 텍스트 추출
            text = pytesseract.image_to_string(processed_image, lang='kor+eng')
            
            return text.strip()
        except Exception as e:
            logger.error(f"OCR 텍스트 추출 실패: {str(e)}")
            return ""
    
    async def _prepare_for_ocr(self, image: Image.Image) -> Image.Image:
        """OCR을 위한 이미지 전처리"""
        try:
            # 그레이스케일 변환
            if image.mode != 'L':
                image = image.convert('L')
            
            # 크기 조정 (너무 작으면 확대)
            width, height = image.size
            if width < 300 or height < 300:
                scale_factor = max(300 / width, 300 / height)
                new_size = (int(width * scale_factor), int(height * scale_factor))
                image = image.resize(new_size, Image.Resampling.LANCZOS)
            
            return image
        except Exception as e:
            logger.error(f"OCR 이미지 전처리 실패: {str(e)}")
            return image
    
    async def _preprocess_image(self, image: Image.Image) -> Dict[str, Any]:
        """이미지 전처리 (크기 조정, 필터링 등)"""
        try:
            # 원본 이미지 정보
            original_size = image.size
            
            # 썸네일 생성
            thumbnail = image.copy()
            thumbnail.thumbnail((300, 300), Image.Resampling.LANCZOS)
            
            # 전처리된 이미지 정보
            processed_info = {
                "original_size": original_size,
                "thumbnail_size": thumbnail.size,
                "format": image.format,
                "mode": image.mode
            }
            
            return processed_info
        except Exception as e:
            logger.error(f"이미지 전처리 실패: {str(e)}")
            return {}
    
    def _calculate_stats(self, metadata: Dict[str, Any], ocr_text: str) -> Dict[str, Any]:
        """통계 계산"""
        return {
            "image_width": metadata.get("width", 0),
            "image_height": metadata.get("height", 0),
            "image_size": metadata.get("file_size", 0),
            "text_length": len(ocr_text),
            "word_count": len(ocr_text.split()),
            "has_text": len(ocr_text.strip()) > 0,
            "format": metadata.get("format", "unknown")
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """처리 통계 반환"""
        return self.stats.copy()




