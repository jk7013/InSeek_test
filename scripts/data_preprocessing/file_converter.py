"""
파일 형식 변환 스크립트

다양한 파일 형식 간의 변환을 담당합니다.
"""

import asyncio
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
import shutil

logger = logging.getLogger(__name__)


class FileConverter:
    """파일 형식 변환 클래스"""
    
    def __init__(self):
        """파일 변환기 초기화"""
        self.supported_formats = {
            'pdf': ['txt', 'docx'],
            'docx': ['txt', 'pdf'],
            'txt': ['docx', 'pdf'],
            'jpg': ['png', 'gif'],
            'jpeg': ['png', 'gif'],
            'png': ['jpg', 'gif'],
            'gif': ['jpg', 'png']
        }
        
        self.stats = {
            "converted_files": 0,
            "failed_files": 0,
            "total_processing_time": 0.0
        }
        
        logger.info("FileConverter 초기화 완료")
    
    async def convert_directory(
        self,
        input_dir: str,
        output_dir: str,
        target_format: str,
        file_patterns: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        디렉토리 내 파일들을 대상 형식으로 변환
        
        Args:
            input_dir: 입력 디렉토리 경로
            output_dir: 출력 디렉토리 경로
            target_format: 대상 파일 형식
            file_patterns: 변환할 파일 패턴 리스트
            
        Returns:
            변환 결과 딕셔너리
        """
        input_path = Path(input_dir)
        output_path = Path(output_dir)
        
        if not input_path.exists():
            raise ValueError(f"입력 디렉토리가 존재하지 않습니다: {input_dir}")
        
        # 출력 디렉토리 생성
        output_path.mkdir(parents=True, exist_ok=True)
        
        # 파일 목록 수집
        file_paths = self._collect_files(input_path, file_patterns)
        
        if not file_paths:
            logger.warning(f"변환할 파일이 없습니다: {input_dir}")
            return {
                "converted_files": 0,
                "failed_files": 0,
                "total_files": 0
            }
        
        logger.info(f"파일 변환 시작: {len(file_paths)}개 파일 → {target_format}")
        
        # 파일 변환 수행
        converted_files = 0
        failed_files = 0
        
        for file_path in file_paths:
            try:
                await self._convert_single_file(file_path, output_path, target_format)
                converted_files += 1
            except Exception as e:
                logger.error(f"파일 변환 실패: {file_path} - {str(e)}")
                failed_files += 1
        
        # 통계 업데이트
        self.stats["converted_files"] += converted_files
        self.stats["failed_files"] += failed_files
        
        result = {
            "converted_files": converted_files,
            "failed_files": failed_files,
            "total_files": len(file_paths),
            "target_format": target_format
        }
        
        logger.info(f"파일 변환 완료: {converted_files}/{len(file_paths)}개 파일 성공")
        return result
    
    async def convert_single_file(
        self,
        input_file: str,
        output_file: str,
        target_format: str
    ) -> bool:
        """
        단일 파일 변환
        
        Args:
            input_file: 입력 파일 경로
            output_file: 출력 파일 경로
            target_format: 대상 파일 형식
            
        Returns:
            변환 성공 여부
        """
        try:
            input_path = Path(input_file)
            output_path = Path(output_file)
            
            if not input_path.exists():
                raise ValueError(f"입력 파일이 존재하지 않습니다: {input_file}")
            
            # 출력 디렉토리 생성
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 파일 변환 수행
            await self._convert_single_file(input_path, output_path.parent, target_format)
            
            return True
            
        except Exception as e:
            logger.error(f"단일 파일 변환 실패: {input_file} - {str(e)}")
            return False
    
    def _collect_files(self, input_path: Path, file_patterns: Optional[List[str]]) -> List[Path]:
        """파일 목록 수집"""
        file_paths = []
        
        if file_patterns:
            for pattern in file_patterns:
                file_paths.extend(input_path.rglob(pattern))
        else:
            # 기본 패턴들
            default_patterns = ["*.pdf", "*.docx", "*.txt", "*.jpg", "*.jpeg", "*.png", "*.gif"]
            for pattern in default_patterns:
                file_paths.extend(input_path.rglob(pattern))
        
        # 중복 제거 및 정렬
        file_paths = sorted(list(set(file_paths)))
        
        return file_paths
    
    async def _convert_single_file(
        self, 
        file_path: Path, 
        output_dir: Path, 
        target_format: str
    ):
        """단일 파일 변환 수행"""
        source_format = file_path.suffix.lower().lstrip('.')
        
        # 지원하는 변환인지 확인
        if source_format not in self.supported_formats:
            raise ValueError(f"지원하지 않는 소스 형식: {source_format}")
        
        if target_format not in self.supported_formats[source_format]:
            raise ValueError(f"지원하지 않는 변환: {source_format} → {target_format}")
        
        # 출력 파일 경로 생성
        output_file = output_dir / f"{file_path.stem}.{target_format}"
        
        # 변환 수행
        if source_format == target_format:
            # 같은 형식이면 복사
            shutil.copy2(file_path, output_file)
        else:
            # 다른 형식이면 변환
            await self._perform_conversion(file_path, output_file, source_format, target_format)
    
    async def _perform_conversion(
        self, 
        input_file: Path, 
        output_file: Path, 
        source_format: str, 
        target_format: str
    ):
        """실제 파일 변환 수행"""
        try:
            if source_format == 'pdf' and target_format == 'txt':
                await self._pdf_to_txt(input_file, output_file)
            elif source_format == 'docx' and target_format == 'txt':
                await self._docx_to_txt(input_file, output_file)
            elif source_format == 'txt' and target_format == 'docx':
                await self._txt_to_docx(input_file, output_file)
            elif source_format in ['jpg', 'jpeg', 'png', 'gif'] and target_format in ['jpg', 'png', 'gif']:
                await self._convert_image(input_file, output_file, target_format)
            else:
                # 기본적으로 복사
                shutil.copy2(input_file, output_file)
                
        except Exception as e:
            logger.error(f"파일 변환 수행 실패: {input_file} - {str(e)}")
            raise
    
    async def _pdf_to_txt(self, input_file: Path, output_file: Path):
        """PDF를 TXT로 변환"""
        try:
            import PyPDF2
            
            with open(input_file, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(text)
                    
        except ImportError:
            logger.warning("PyPDF2가 설치되지 않았습니다. pip install PyPDF2")
            # 기본적으로 복사
            shutil.copy2(input_file, output_file)
        except Exception as e:
            logger.error(f"PDF to TXT 변환 실패: {str(e)}")
            raise
    
    async def _docx_to_txt(self, input_file: Path, output_file: Path):
        """DOCX를 TXT로 변환"""
        try:
            from docx import Document
            
            doc = Document(input_file)
            text = ""
            
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(text)
                
        except ImportError:
            logger.warning("python-docx가 설치되지 않았습니다. pip install python-docx")
            # 기본적으로 복사
            shutil.copy2(input_file, output_file)
        except Exception as e:
            logger.error(f"DOCX to TXT 변환 실패: {str(e)}")
            raise
    
    async def _txt_to_docx(self, input_file: Path, output_file: Path):
        """TXT를 DOCX로 변환"""
        try:
            from docx import Document
            
            with open(input_file, 'r', encoding='utf-8') as f:
                text = f.read()
            
            doc = Document()
            doc.add_paragraph(text)
            doc.save(output_file)
            
        except ImportError:
            logger.warning("python-docx가 설치되지 않았습니다. pip install python-docx")
            # 기본적으로 복사
            shutil.copy2(input_file, output_file)
        except Exception as e:
            logger.error(f"TXT to DOCX 변환 실패: {str(e)}")
            raise
    
    async def _convert_image(self, input_file: Path, output_file: Path, target_format: str):
        """이미지 형식 변환"""
        try:
            from PIL import Image
            
            with Image.open(input_file) as img:
                # RGB 모드로 변환 (JPEG 저장을 위해)
                if target_format == 'jpg' and img.mode in ('RGBA', 'LA'):
                    img = img.convert('RGB')
                
                img.save(output_file, format=target_format.upper())
                
        except ImportError:
            logger.warning("Pillow가 설치되지 않았습니다. pip install Pillow")
            # 기본적으로 복사
            shutil.copy2(input_file, output_file)
        except Exception as e:
            logger.error(f"이미지 변환 실패: {str(e)}")
            raise
    
    def get_supported_conversions(self) -> Dict[str, List[str]]:
        """지원하는 변환 목록 반환"""
        return self.supported_formats.copy()
    
    def get_stats(self) -> Dict[str, Any]:
        """변환 통계 반환"""
        return self.stats.copy()




