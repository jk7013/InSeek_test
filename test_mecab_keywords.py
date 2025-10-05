import os
import sys

# MeCab 설정
os.add_dll_directory(r"C:\mecab\bin")
import MeCab

from app.services.confluence_streamer import ConfluenceFolderStreamer

# 테스트 텍스트
test_text = """
용인시 자원의 절약과 재활용 촉진에 관한 조례
공포일자: 20141006 | 공포번호: 1394 | 시행일자: 20141006 | 소관부처: 자원순환과

제1조(목적) 이 조례는 「자원의 절약과 재활용촉진에 관한 법률」 및 같은 법 시행령 및 같은 법 시행규칙에서 위임된 사항과 그 시행에 필요한 사항을 규정함을 목적으로 한다.

제2조(시의 책무) ① 용인시장은 지역 특성을 고려하여 자원 절약, 재활용, 폐기물 발생 억제(자원재활용)를 촉진할 책무를 가진다. ② 시장은 자원재활용 촉진을 위해 재활용 가능 자원의 종류 및 범위 지정, 분리수거 체계 구축, 자원재활용 실행계획 수립 및 시행, 재활용 산업 육성, 재활용 사업자 지원, 법령 의무 이행 및 처분 적정성 검사 등의 사항을 조정해야 한다.

제3조(사업자의 책무) 사업자는 자원재활용을 촉진하기 위해 노력하고 시가 행하는 조치에 적극 협력해야 한다.
"""

print("=" * 60)
print("MeCab을 사용한 키워드 추출 테스트")
print("=" * 60)

# MeCab 직접 테스트
try:
    tagger = MeCab.Tagger(r"-r C:/mecab/etc/mecabrc -d C:/mecab/share/mecab-ko-dic")
    print("✅ MeCab 초기화 성공!")
    
    # 간단한 테스트
    test_sentence = "용인시 자원의 절약과 재활용 촉진에 관한 조례"
    parsed = tagger.parse(test_sentence)
    print(f"\n테스트 문장: {test_sentence}")
    print("MeCab 분석 결과:")
    print(parsed)
    
except Exception as e:
    print(f"❌ MeCab 초기화 실패: {e}")

print("\n" + "=" * 60)
print("ConfluenceFolderStreamer 테스트")
print("=" * 60)

# 스트리머 초기화 및 테스트
try:
    streamer = ConfluenceFolderStreamer()
    
    # 키워드 추출 테스트
    keywords = streamer.extract_keywords(test_text)
    print(f"\n추출된 키워드 ({len(keywords)}개):")
    for i, keyword in enumerate(keywords, 1):
        print(f"  {i:2d}. {keyword}")
    
    # 메타정보 추출 테스트
    metadata = streamer.extract_metadata(test_text)
    print(f"\n메타정보:")
    for key, value in metadata.items():
        print(f"  {key}: {value}")
    
    # 조단위 청킹 테스트
    chunks = streamer.chunk_by_articles(test_text)
    print(f"\n청킹 결과 ({len(chunks)}개 조문):")
    for i, chunk in enumerate(chunks, 1):
        print(f"  {i}. {chunk[:50]}...")
    
    print("\n✅ 모든 테스트 완료!")
    
except Exception as e:
    print(f"❌ 테스트 실패: {e}")
    import traceback
    traceback.print_exc()




