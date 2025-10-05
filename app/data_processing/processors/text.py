"""
텍스트 처리기
"""

import re
from typing import Dict, Any, Optional
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class TextProcessor:
    """텍스트 파일 처리기"""
    
    def __init__(self, config):
        self.config = config
    
    async def process(self, file_path: Path) -> Dict[str, Any]:
        """텍스트 파일 처리"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
            
            return await self.process_text(text)
        except Exception as e:
            logger.error(f"텍스트 파일 처리 실패: {file_path} - {str(e)}")
            raise
    
    async def process_text(self, text: str) -> Dict[str, Any]:
        """텍스트 처리"""
        # 기본 텍스트 정리
        processed_text = self._clean_text(text)
        
        return {
            "text": processed_text,
            "original_length": len(text),
            "processed_length": len(processed_text),
            "type": "text"
        }
    
    def _clean_text(self, text: str) -> str:
        """텍스트 정리"""
        # 공백 정규화
        if self.config.normalize_whitespace:
            text = re.sub(r'\s+', ' ', text)
        
        # 특수문자 제거
        if self.config.remove_special_chars:
            text = re.sub(r'[^\w\s가-힣]', '', text)
        
        return text.strip()
    
    def get_stats(self) -> Dict[str, Any]:
        """처리기 통계"""
        return {
            "type": "text",
            "config": {
                "max_text_length": self.config.max_text_length,
                "min_text_length": self.config.min_text_length,
                "remove_special_chars": self.config.remove_special_chars,
                "normalize_whitespace": self.config.normalize_whitespace
            }
        }
