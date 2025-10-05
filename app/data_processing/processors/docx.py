"""
DOCX 전처리 프로세서

DOCX 문서의 전처리를 담당합니다.
"""

import logging
from typing import Dict, List, Any, Optional
from pathlib import Path

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

from ..utils import ProcessingConfig

logger = logging.getLogger(__name__)


class DOCXProcessor:
    """DOCX 전처리 프로세서"""
    
    def __init__(self, config: ProcessingConfig):
        """
        DOCX 프로세서 초기화
        
        Args:
            config: 전처리 설정
        """
        self.config = config
        self.stats = {
            "processed_files": 0,
            "total_paragraphs": 0,
            "total_tables": 0,
            "total_characters": 0,
            "total_words": 0
        }
        
        if not DOCX_AVAILABLE:
            logger.warning("DOCX 처리 라이브러리가 설치되지 않았습니다. pip install python-docx")
        
        logger.info("DOCXProcessor 초기화 완료")
    
    async def process(self, file_path: Path) -> Dict[str, Any]:
        """
        DOCX 파일 전처리
        
        Args:
            file_path: DOCX 파일 경로
            
        Returns:
            전처리된 DOCX 데이터
        """
        if not DOCX_AVAILABLE:
            raise ImportError("DOCX 처리 라이브러리가 설치되지 않았습니다.")
        
        logger.info(f"DOCX 파일 처리 시작: {file_path}")
        
        try:
            # DOCX 문서 열기
            doc = Document(file_path)
            
            # 텍스트 추출
            text_content = await self._extract_text(doc)
            
            # 단락별 텍스트 추출
            paragraphs = await self._extract_paragraphs(doc)
            
            # 테이블 추출
            tables = await self._extract_tables(doc)
            
            # 메타데이터 추출
            metadata = await self._extract_metadata(doc)
            
            # 통계 계산
            stats = self._calculate_stats(text_content, paragraphs, tables)
            
            result = {
                "text": text_content,
                "paragraphs": paragraphs,
                "tables": tables,
                "metadata": metadata,
                "stats": stats
            }
            
            # 통계 업데이트
            self.stats["processed_files"] += 1
            self.stats["total_paragraphs"] += len(paragraphs)
            self.stats["total_tables"] += len(tables)
            self.stats["total_characters"] += len(text_content)
            self.stats["total_words"] += len(text_content.split())
            
            logger.info(f"DOCX 파일 처리 완료: {file_path} (단락: {len(paragraphs)}, 테이블: {len(tables)})")
            return result
            
        except Exception as e:
            logger.error(f"DOCX 파일 처리 실패: {file_path} - {str(e)}")
            raise
    
    async def _extract_text(self, doc: Document) -> str:
        """DOCX에서 전체 텍스트 추출"""
        try:
            text_parts = []
            
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_parts.append(paragraph.text)
            
            return "\n".join(text_parts)
        except Exception as e:
            logger.error(f"DOCX 텍스트 추출 실패: {str(e)}")
            raise
    
    async def _extract_paragraphs(self, doc: Document) -> List[Dict[str, Any]]:
        """단락별 텍스트 추출"""
        try:
            paragraphs = []
            
            for i, paragraph in enumerate(doc.paragraphs):
                if paragraph.text.strip():
                    para_data = {
                        "index": i,
                        "text": paragraph.text,
                        "style": paragraph.style.name if paragraph.style else "Normal",
                        "char_count": len(paragraph.text),
                        "word_count": len(paragraph.text.split())
                    }
                    paragraphs.append(para_data)
            
            return paragraphs
        except Exception as e:
            logger.error(f"DOCX 단락 추출 실패: {str(e)}")
            return []
    
    async def _extract_tables(self, doc: Document) -> List[Dict[str, Any]]:
        """테이블 추출"""
        try:
            tables = []
            
            for table_idx, table in enumerate(doc.tables):
                table_data = {
                    "index": table_idx,
                    "rows": [],
                    "row_count": len(table.rows),
                    "col_count": len(table.columns) if table.rows else 0
                }
                
                for row_idx, row in enumerate(table.rows):
                    row_data = {
                        "index": row_idx,
                        "cells": []
                    }
                    
                    for cell_idx, cell in enumerate(row.cells):
                        cell_data = {
                            "index": cell_idx,
                            "text": cell.text.strip(),
                            "char_count": len(cell.text.strip())
                        }
                        row_data["cells"].append(cell_data)
                    
                    table_data["rows"].append(row_data)
                
                tables.append(table_data)
            
            return tables
        except Exception as e:
            logger.error(f"DOCX 테이블 추출 실패: {str(e)}")
            return []
    
    async def _extract_metadata(self, doc: Document) -> Dict[str, Any]:
        """DOCX 메타데이터 추출"""
        try:
            core_props = doc.core_properties
            
            return {
                "title": core_props.title or "",
                "author": core_props.author or "",
                "subject": core_props.subject or "",
                "keywords": core_props.keywords or "",
                "comments": core_props.comments or "",
                "created": core_props.created.isoformat() if core_props.created else "",
                "modified": core_props.modified.isoformat() if core_props.modified else "",
                "last_modified_by": core_props.last_modified_by or "",
                "revision": core_props.revision or 0,
                "version": core_props.version or ""
            }
        except Exception as e:
            logger.error(f"DOCX 메타데이터 추출 실패: {str(e)}")
            return {}
    
    def _calculate_stats(self, text_content: str, paragraphs: List[Dict[str, Any]], tables: List[Dict[str, Any]]) -> Dict[str, Any]:
        """통계 계산"""
        total_chars = len(text_content)
        total_words = len(text_content.split())
        total_paragraphs = len(paragraphs)
        total_tables = len(tables)
        
        # 단락별 통계
        para_stats = []
        for para in paragraphs:
            para_stats.append({
                "index": para["index"],
                "style": para["style"],
                "char_count": para["char_count"],
                "word_count": para["word_count"]
            })
        
        # 테이블별 통계
        table_stats = []
        for table in tables:
            table_stats.append({
                "index": table["index"],
                "row_count": table["row_count"],
                "col_count": table["col_count"]
            })
        
        return {
            "total_paragraphs": total_paragraphs,
            "total_tables": total_tables,
            "total_characters": total_chars,
            "total_words": total_words,
            "average_chars_per_paragraph": total_chars / total_paragraphs if total_paragraphs > 0 else 0,
            "average_words_per_paragraph": total_words / total_paragraphs if total_paragraphs > 0 else 0,
            "paragraph_stats": para_stats,
            "table_stats": table_stats
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """처리 통계 반환"""
        return self.stats.copy()




