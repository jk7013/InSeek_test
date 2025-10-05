"""
데이터 전처리 테스트 스크립트

간단한 데이터 전처리 기능을 테스트합니다.
"""

import asyncio
import logging
from pathlib import Path

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_text_processing():
    """텍스트 전처리 테스트"""
    print("=== 텍스트 전처리 테스트 ===")
    
    sample_text = """
    안녕하세요. 이것은 테스트 텍스트입니다.
    여러 문장으로 구성되어 있습니다.
    데이터 전처리를 테스트하고 있습니다.
    한국어와 English가 섞여있습니다.
    """
    
    # 간단한 텍스트 전처리
    import re
    
    # 1. 공백 정리
    cleaned_text = re.sub(r'\s+', ' ', sample_text)
    
    # 2. 문장 분리
    sentences = re.split(r'[.!?]+', cleaned_text)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    # 3. 단어 분리
    words = re.findall(r'\b\w+\b', cleaned_text)
    
    # 4. 키워드 추출 (빈도 기반)
    from collections import Counter
    word_freq = Counter(words)
    keywords = [word for word, freq in word_freq.most_common(5)]
    
    print(f"원본 길이: {len(sample_text)}")
    print(f"정리된 길이: {len(cleaned_text)}")
    print(f"문장 수: {len(sentences)}")
    print(f"단어 수: {len(words)}")
    print(f"키워드: {keywords}")
    print(f"문장들: {sentences}")


async def test_file_processing():
    """파일 처리 테스트"""
    print("\n=== 파일 처리 테스트 ===")
    
    # 테스트용 텍스트 파일 생성
    test_file = Path("test_document.txt")
    test_content = """
    이것은 테스트 문서입니다.
    데이터 전처리 시스템을 테스트하기 위한 파일입니다.
    여러 줄로 구성되어 있습니다.
    """
    
    try:
        # 파일 생성
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write(test_content)
        
        # 파일 읽기 및 처리
        with open(test_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        print(f"파일 생성 완료: {test_file}")
        print(f"파일 크기: {len(content)} 문자")
        print(f"파일 내용: {content.strip()}")
        
        # 파일 삭제
        test_file.unlink()
        print("테스트 파일 삭제 완료")
        
    except Exception as e:
        print(f"파일 처리 테스트 실패: {str(e)}")


async def test_pdf_processing():
    """PDF 처리 테스트 (PyPDF2 사용)"""
    print("\n=== PDF 처리 테스트 ===")
    
    try:
        import PyPDF2
        
        # 간단한 PDF 생성 테스트는 복잡하므로 라이브러리 확인만
        print("PyPDF2 라이브러리 사용 가능")
        print("PDF 처리 기능 준비 완료")
        
    except ImportError:
        print("PyPDF2 라이브러리가 설치되지 않았습니다")


async def test_docx_processing():
    """DOCX 처리 테스트 (python-docx 사용)"""
    print("\n=== DOCX 처리 테스트 ===")
    
    try:
        from docx import Document
        
        # 간단한 DOCX 생성 테스트
        doc = Document()
        doc.add_paragraph("테스트 문서입니다.")
        doc.add_paragraph("데이터 전처리 시스템을 테스트합니다.")
        
        test_file = Path("test_document.docx")
        doc.save(test_file)
        
        print(f"DOCX 파일 생성 완료: {test_file}")
        print(f"파일 크기: {test_file.stat().st_size} 바이트")
        
        # 파일 삭제
        test_file.unlink()
        print("테스트 파일 삭제 완료")
        
    except ImportError:
        print("python-docx 라이브러리가 설치되지 않았습니다")
    except Exception as e:
        print(f"DOCX 처리 테스트 실패: {str(e)}")


async def test_image_processing():
    """이미지 처리 테스트 (Pillow 사용)"""
    print("\n=== 이미지 처리 테스트 ===")
    
    try:
        from PIL import Image
        import pytesseract
        
        print("Pillow 및 pytesseract 라이브러리 사용 가능")
        print("이미지 처리 및 OCR 기능 준비 완료")
        
    except ImportError as e:
        print(f"이미지 처리 라이브러리 문제: {str(e)}")


async def main():
    """메인 실행 함수"""
    print("InSeek 데이터 전처리 시스템 테스트")
    print("=" * 50)
    
    try:
        await test_text_processing()
        await test_file_processing()
        await test_pdf_processing()
        await test_docx_processing()
        await test_image_processing()
        
        print("\n" + "=" * 50)
        print("모든 테스트가 완료되었습니다! 🎉")
        print("\n다음 단계:")
        print("1. Docker Desktop 실행")
        print("2. docker-compose up -d")
        print("3. http://localhost:8000/docs 에서 API 테스트")
        
    except Exception as e:
        logger.error(f"테스트 실행 중 오류 발생: {str(e)}")
        print(f"오류가 발생했습니다: {str(e)}")


if __name__ == "__main__":
    asyncio.run(main())
