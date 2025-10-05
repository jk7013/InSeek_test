"""
PDF 전처리 프로세서

PDF 문서의 전처리를 담당합니다.
"""

import logging
from typing import Dict, List, Any, Optional
from pathlib import Path

try:
    import PyPDF2
    import pdfplumber
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

from ..utils import ProcessingConfig

logger = logging.getLogger(__name__)


class PDFProcessor:
    """PDF 전처리 프로세서"""
    
    def __init__(self, config: ProcessingConfig):
        """
        PDF 프로세서 초기화
        
        Args:
            config: 전처리 설정
        """
        self.config = config
        self.stats = {
            "processed_files": 0,
            "total_pages": 0,
            "total_characters": 0,
            "total_words": 0
        }
        
        if not PDF_AVAILABLE:
            logger.warning("PDF 처리 라이브러리가 설치되지 않았습니다. pip install PyPDF2 pdfplumber")
        
        logger.info("PDFProcessor 초기화 완료")
    
    async def process(self, file_path: Path) -> Dict[str, Any]:
        """
        PDF 파일 전처리
        
        Args:
            file_path: PDF 파일 경로
            
        Returns:
            전처리된 PDF 데이터
        """
        if not PDF_AVAILABLE:
            raise ImportError("PDF 처리 라이브러리가 설치되지 않았습니다.")
        
        logger.info(f"PDF 파일 처리 시작: {file_path}")
        
        try:
            # PDF 텍스트 추출
            text_content = await self._extract_text(file_path)
            
            # 메타데이터 추출
            metadata = await self._extract_metadata(file_path)
            
            # 페이지별 텍스트 추출
            page_texts = await self._extract_page_texts(file_path)
            
            # 통계 계산
            stats = self._calculate_stats(text_content, page_texts)
            
            result = {
                "text": text_content,
                "pages": page_texts,
                "metadata": metadata,
                "stats": stats
            }
            
            # 통계 업데이트
            self.stats["processed_files"] += 1
            self.stats["total_pages"] += len(page_texts)
            self.stats["total_characters"] += len(text_content)
            self.stats["total_words"] += len(text_content.split())
            
            logger.info(f"PDF 파일 처리 완료: {file_path} (페이지: {len(page_texts)})")
            return result
            
        except Exception as e:
            logger.error(f"PDF 파일 처리 실패: {file_path} - {str(e)}")
            raise
    
    async def _extract_text(self, file_path: Path) -> str:
        """PDF에서 텍스트 추출"""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                
                return text.strip()
        except Exception as e:
            logger.error(f"PDF 텍스트 추출 실패: {str(e)}")
            raise
    
    async def _extract_metadata(self, file_path: Path) -> Dict[str, Any]:
        """PDF 메타데이터 추출"""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                metadata = pdf_reader.metadata
                
                if metadata:
                    return {
                        "title": metadata.get("/Title", ""),
                        "author": metadata.get("/Author", ""),
                        "subject": metadata.get("/Subject", ""),
                        "creator": metadata.get("/Creator", ""),
                        "producer": metadata.get("/Producer", ""),
                        "creation_date": metadata.get("/CreationDate", ""),
                        "modification_date": metadata.get("/ModDate", ""),
                        "page_count": len(pdf_reader.pages)
                    }
                else:
                    return {"page_count": len(pdf_reader.pages)}
        except Exception as e:
            logger.error(f"PDF 메타데이터 추출 실패: {str(e)}")
            return {"page_count": 0}
    
    async def _extract_page_texts(self, file_path: Path) -> List[Dict[str, Any]]:
        """페이지별 텍스트 추출"""
        try:
            page_texts = []
            
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    text = page.extract_text()
                    
                    page_data = {
                        "page_number": page_num,
                        "text": text or "",
                        "char_count": len(text) if text else 0,
                        "word_count": len(text.split()) if text else 0
                    }
                    
                    page_texts.append(page_data)
            
            return page_texts
        except Exception as e:
            logger.error(f"PDF 페이지별 텍스트 추출 실패: {str(e)}")
            return []
    
    def _calculate_stats(self, text_content: str, page_texts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """통계 계산"""
        total_chars = len(text_content)
        total_words = len(text_content.split())
        total_pages = len(page_texts)
        
        # 페이지별 통계
        page_stats = []
        for page in page_texts:
            page_stats.append({
                "page_number": page["page_number"],
                "char_count": page["char_count"],
                "word_count": page["word_count"]
            })
        
        return {
            "total_pages": total_pages,
            "total_characters": total_chars,
            "total_words": total_words,
            "average_chars_per_page": total_chars / total_pages if total_pages > 0 else 0,
            "average_words_per_page": total_words / total_pages if total_pages > 0 else 0,
            "page_stats": page_stats
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """처리 통계 반환"""
        return self.stats.copy()




