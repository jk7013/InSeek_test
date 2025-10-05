import os
import sys
import json
from app.services.confluence_streamer import ConfluenceFolderStreamer

# MeCab 설정
os.add_dll_directory(r"C:\mecab\bin")

def test_local_pdf_processing():
    """로컬 PDF 파일로 처리 테스트"""
    
    print("=" * 60)
    print("로컬 PDF 파일 처리 테스트")
    print("=" * 60)
    
    # 스트리머 초기화
    streamer = ConfluenceFolderStreamer()
    
    # 테스트용 PDF 파일 경로 (실제 파일이 있다면 경로를 수정하세요)
    test_pdf_path = "test_document.pdf"
    
    # 테스트용 텍스트 (실제 PDF가 없을 경우)
    test_text = """
용인시 자원의 절약과 재활용 촉진에 관한 조례
공포일자: 20141006 | 공포번호: 1394 | 시행일자: 20141006 | 소관부처: 자원순환과

제1조(목적) 이 조례는 「자원의 절약과 재활용촉진에 관한 법률」 및 같은 법 시행령 및 같은 법 시행규칙에서 위임된 사항과 그 시행에 필요한 사항을 규정함을 목적으로 한다.

제2조(시의 책무) ① 용인시장은 지역 특성을 고려하여 자원 절약, 재활용, 폐기물 발생 억제(자원재활용)를 촉진할 책무를 가진다. ② 시장은 자원재활용 촉진을 위해 재활용 가능 자원의 종류 및 범위 지정, 분리수거 체계 구축, 자원재활용 실행계획 수립 및 시행, 재활용 산업 육성, 재활용 사업자 지원, 법령 의무 이행 및 처분 적정성 검사 등의 사항을 조정해야 한다.

제3조(사업자의 책무) 사업자는 자원재활용을 촉진하기 위해 노력하고 시가 행하는 조치에 적극 협력해야 한다.

제4조(재활용 가능자원의 종류) ① 시장은 재활용 가능자원의 종류를 다음 각 호와 같이 지정한다. 1. 종이류 2. 금속류 3. 플라스틱류 4. 유리류 5. 기타 시장이 재활용이 가능하다고 인정하는 자원

제5조(분리수거체계 구축) ① 시장은 재활용 가능자원의 효율적인 수거를 위하여 분리수거체계를 구축하여야 한다. ② 시장은 분리수거체계 구축에 필요한 장비와 인력을 확보하여야 한다.
"""
    
    try:
        print("📄 테스트 텍스트 처리 중...")
        print(f"   텍스트 길이: {len(test_text)}자")
        
        # MST ID 추출 (가상 파일명)
        test_filename = "용인시_자원의_절약과_재활용_촉진에_관한_조례_1394.pdf"
        mst_id = streamer.parse_filename_to_mst_id(test_filename)
        print(f"🆔 MST ID: {mst_id}")
        
        # 메타정보 추출
        print("\n📋 메타정보 추출 중...")
        metadata = streamer.extract_metadata(test_text)
        print("메타정보:")
        for key, value in metadata.items():
            print(f"  {key}: {value}")
        
        # 조단위 청킹
        print("\n✂️ 조단위 청킹 중...")
        chunks = streamer.chunk_by_articles(test_text)
        print(f"✅ {len(chunks)}개 조문으로 청킹 완료")
        
        for i, chunk in enumerate(chunks, 1):
            print(f"  {i}. {chunk[:50]}...")
        
        # 키워드 추출
        print("\n🔍 키워드 추출 중...")
        keywords = streamer.extract_keywords(test_text)
        print(f"✅ {len(keywords)}개 키워드 추출 완료")
        
        for i, keyword in enumerate(keywords, 1):
            print(f"  {i:2d}. {keyword}")
        
        # 최종 JSON 생성
        print("\n📝 최종 JSON 생성 중...")
        results = []
        
        for i, chunk in enumerate(chunks):
            result = {
                "city": metadata.get("city", ""),
                "lawTitle": metadata.get("lawTitle", ""),
                "keywords": keywords,
                "lawId": mst_id,
                "chunkId": f"{mst_id}_{i}",
                "department": metadata.get("department", ""),
                "chunk": chunk
            }
            results.append(result)
        
        # 결과 출력
        print(f"\n🎉 처리 완료! {len(results)}개 청크 생성")
        
        # 첫 번째 청크 출력
        if results:
            print("\n📄 첫 번째 청크:")
            print(json.dumps(results[0], ensure_ascii=False, indent=2))
        
        # 전체 결과를 파일로 저장
        output_file = f"local_test_result_{mst_id}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        print(f"\n💾 결과가 {output_file}에 저장되었습니다.")
        
        # 통계 출력
        print(f"\n📊 처리 통계:")
        print(f"  - 총 조문 수: {len(chunks)}")
        print(f"  - 추출된 키워드 수: {len(keywords)}")
        print(f"  - 생성된 청크 수: {len(results)}")
        print(f"  - 평균 청크 길이: {sum(len(chunk) for chunk in chunks) // len(chunks)}자")
        
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_local_pdf_processing()
