"""
데이터 검증 스크립트

데이터의 유효성을 검증하는 스크립트입니다.
"""

import asyncio
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
import json

logger = logging.getLogger(__name__)


class DataValidator:
    """데이터 검증 클래스"""
    
    def __init__(self):
        """데이터 검증기 초기화"""
        self.validation_rules = {
            "file_size_max": 100 * 1024 * 1024,  # 100MB
            "file_size_min": 1,  # 1 byte
            "allowed_extensions": [".pdf", ".docx", ".txt", ".jpg", ".jpeg", ".png", ".gif"],
            "text_min_length": 10,
            "text_max_length": 1000000,
            "image_min_width": 10,
            "image_min_height": 10,
            "image_max_width": 10000,
            "image_max_height": 10000
        }
        
        self.stats = {
            "validated_files": 0,
            "valid_files": 0,
            "invalid_files": 0,
            "total_processing_time": 0.0
        }
        
        logger.info("DataValidator 초기화 완료")
    
    async def validate_directory(
        self,
        input_dir: str,
        validation_rules: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        디렉토리 내 파일들을 검증
        
        Args:
            input_dir: 입력 디렉토리 경로
            validation_rules: 검증 규칙 (기본값 사용시 None)
            
        Returns:
            검증 결과 딕셔너리
        """
        input_path = Path(input_dir)
        
        if not input_path.exists():
            raise ValueError(f"입력 디렉토리가 존재하지 않습니다: {input_dir}")
        
        # 검증 규칙 적용
        if validation_rules:
            self.validation_rules.update(validation_rules)
        
        # 파일 목록 수집
        file_paths = self._collect_files(input_path)
        
        if not file_paths:
            logger.warning(f"검증할 파일이 없습니다: {input_dir}")
            return {
                "total_files": 0,
                "valid_files": 0,
                "invalid_files": 0,
                "validation_results": []
            }
        
        logger.info(f"데이터 검증 시작: {len(file_paths)}개 파일")
        
        # 파일 검증 수행
        validation_results = []
        valid_files = 0
        invalid_files = 0
        
        for file_path in file_paths:
            try:
                result = await self._validate_single_file(file_path)
                validation_results.append(result)
                
                if result["is_valid"]:
                    valid_files += 1
                else:
                    invalid_files += 1
                    
            except Exception as e:
                logger.error(f"파일 검증 실패: {file_path} - {str(e)}")
                validation_results.append({
                    "file_path": str(file_path),
                    "is_valid": False,
                    "errors": [f"검증 중 오류 발생: {str(e)}"],
                    "warnings": []
                })
                invalid_files += 1
        
        # 통계 업데이트
        self.stats["validated_files"] += len(file_paths)
        self.stats["valid_files"] += valid_files
        self.stats["invalid_files"] += invalid_files
        
        result = {
            "total_files": len(file_paths),
            "valid_files": valid_files,
            "invalid_files": invalid_files,
            "validation_results": validation_results
        }
        
        logger.info(f"데이터 검증 완료: {valid_files}/{len(file_paths)}개 파일 유효")
        return result
    
    async def validate_single_file(
        self,
        file_path: str,
        validation_rules: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        단일 파일 검증
        
        Args:
            file_path: 검증할 파일 경로
            validation_rules: 검증 규칙 (기본값 사용시 None)
            
        Returns:
            검증 결과 딕셔너리
        """
        try:
            file_path_obj = Path(file_path)
            
            if not file_path_obj.exists():
                raise ValueError(f"파일이 존재하지 않습니다: {file_path}")
            
            # 검증 규칙 적용
            if validation_rules:
                self.validation_rules.update(validation_rules)
            
            result = await self._validate_single_file(file_path_obj)
            
            return result
            
        except Exception as e:
            logger.error(f"단일 파일 검증 실패: {file_path} - {str(e)}")
            return {
                "file_path": file_path,
                "is_valid": False,
                "errors": [f"검증 중 오류 발생: {str(e)}"],
                "warnings": []
            }
    
    def _collect_files(self, input_path: Path) -> List[Path]:
        """파일 목록 수집"""
        file_paths = []
        
        # 허용된 확장자만 수집
        for ext in self.validation_rules["allowed_extensions"]:
            file_paths.extend(input_path.rglob(f"*{ext}"))
        
        # 중복 제거 및 정렬
        file_paths = sorted(list(set(file_paths)))
        
        return file_paths
    
    async def _validate_single_file(self, file_path: Path) -> Dict[str, Any]:
        """단일 파일 검증 수행"""
        errors = []
        warnings = []
        
        # 1. 파일 크기 검증
        file_size = file_path.stat().st_size
        if file_size < self.validation_rules["file_size_min"]:
            errors.append(f"파일 크기가 너무 작습니다: {file_size} bytes")
        elif file_size > self.validation_rules["file_size_max"]:
            errors.append(f"파일 크기가 너무 큽니다: {file_size} bytes")
        
        # 2. 파일 확장자 검증
        file_ext = file_path.suffix.lower()
        if file_ext not in self.validation_rules["allowed_extensions"]:
            errors.append(f"지원하지 않는 파일 형식: {file_ext}")
        
        # 3. 파일 형식별 검증
        if file_ext == ".txt":
            await self._validate_text_file(file_path, errors, warnings)
        elif file_ext in [".jpg", ".jpeg", ".png", ".gif"]:
            await self._validate_image_file(file_path, errors, warnings)
        elif file_ext == ".pdf":
            await self._validate_pdf_file(file_path, errors, warnings)
        elif file_ext == ".docx":
            await self._validate_docx_file(file_path, errors, warnings)
        
        # 4. 파일 읽기 가능성 검증
        try:
            with open(file_path, 'rb') as f:
                f.read(1024)  # 첫 1KB 읽기 테스트
        except Exception as e:
            errors.append(f"파일 읽기 실패: {str(e)}")
        
        # 검증 결과 생성
        is_valid = len(errors) == 0
        
        result = {
            "file_path": str(file_path),
            "file_name": file_path.name,
            "file_size": file_size,
            "file_extension": file_ext,
            "is_valid": is_valid,
            "errors": errors,
            "warnings": warnings
        }
        
        return result
    
    async def _validate_text_file(self, file_path: Path, errors: List[str], warnings: List[str]):
        """텍스트 파일 검증"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
            
            # 텍스트 길이 검증
            text_length = len(text)
            if text_length < self.validation_rules["text_min_length"]:
                errors.append(f"텍스트가 너무 짧습니다: {text_length} 문자")
            elif text_length > self.validation_rules["text_max_length"]:
                errors.append(f"텍스트가 너무 깁니다: {text_length} 문자")
            
            # 빈 파일 검증
            if text.strip() == "":
                warnings.append("파일이 비어있습니다")
            
            # 인코딩 검증
            try:
                text.encode('utf-8')
            except UnicodeEncodeError:
                errors.append("UTF-8 인코딩 오류")
                
        except UnicodeDecodeError:
            errors.append("텍스트 파일 인코딩 오류")
        except Exception as e:
            errors.append(f"텍스트 파일 검증 실패: {str(e)}")
    
    async def _validate_image_file(self, file_path: Path, errors: List[str], warnings: List[str]):
        """이미지 파일 검증"""
        try:
            from PIL import Image
            
            with Image.open(file_path) as img:
                width, height = img.size
                
                # 이미지 크기 검증
                if width < self.validation_rules["image_min_width"]:
                    errors.append(f"이미지 너비가 너무 작습니다: {width}px")
                elif width > self.validation_rules["image_max_width"]:
                    errors.append(f"이미지 너비가 너무 큽니다: {width}px")
                
                if height < self.validation_rules["image_min_height"]:
                    errors.append(f"이미지 높이가 너무 작습니다: {height}px")
                elif height > self.validation_rules["image_max_height"]:
                    errors.append(f"이미지 높이가 너무 큽니다: {height}px")
                
                # 이미지 모드 검증
                if img.mode not in ['RGB', 'RGBA', 'L', 'P']:
                    warnings.append(f"비표준 이미지 모드: {img.mode}")
                
        except ImportError:
            warnings.append("Pillow가 설치되지 않아 이미지 검증을 건너뜁니다")
        except Exception as e:
            errors.append(f"이미지 파일 검증 실패: {str(e)}")
    
    async def _validate_pdf_file(self, file_path: Path, errors: List[str], warnings: List[str]):
        """PDF 파일 검증"""
        try:
            import PyPDF2
            
            with open(file_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                
                # 페이지 수 검증
                page_count = len(pdf_reader.pages)
                if page_count == 0:
                    errors.append("PDF 파일에 페이지가 없습니다")
                elif page_count > 1000:
                    warnings.append(f"PDF 파일의 페이지 수가 많습니다: {page_count}페이지")
                
                # 텍스트 추출 가능성 검증
                text_content = ""
                for page in pdf_reader.pages:
                    text_content += page.extract_text()
                
                if len(text_content.strip()) == 0:
                    warnings.append("PDF 파일에서 텍스트를 추출할 수 없습니다")
                
        except ImportError:
            warnings.append("PyPDF2가 설치되지 않아 PDF 검증을 건너뜁니다")
        except Exception as e:
            errors.append(f"PDF 파일 검증 실패: {str(e)}")
    
    async def _validate_docx_file(self, file_path: Path, errors: List[str], warnings: List[str]):
        """DOCX 파일 검증"""
        try:
            from docx import Document
            
            doc = Document(file_path)
            
            # 문서 구조 검증
            if len(doc.paragraphs) == 0:
                warnings.append("DOCX 파일에 단락이 없습니다")
            
            # 텍스트 내용 검증
            text_content = ""
            for paragraph in doc.paragraphs:
                text_content += paragraph.text
            
            if len(text_content.strip()) == 0:
                warnings.append("DOCX 파일에 텍스트 내용이 없습니다")
            
            # 테이블 검증
            if len(doc.tables) > 0:
                warnings.append(f"DOCX 파일에 {len(doc.tables)}개의 테이블이 있습니다")
            
        except ImportError:
            warnings.append("python-docx가 설치되지 않아 DOCX 검증을 건너뜁니다")
        except Exception as e:
            errors.append(f"DOCX 파일 검증 실패: {str(e)}")
    
    def get_validation_rules(self) -> Dict[str, Any]:
        """현재 검증 규칙 반환"""
        return self.validation_rules.copy()
    
    def set_validation_rules(self, rules: Dict[str, Any]):
        """검증 규칙 설정"""
        self.validation_rules.update(rules)
        logger.info(f"검증 규칙 업데이트: {rules}")
    
    def get_stats(self) -> Dict[str, Any]:
        """검증 통계 반환"""
        return self.stats.copy()




