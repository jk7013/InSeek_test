import os
import sys
import json
from app.services.confluence_streamer import ConfluenceFolderStreamer

# MeCab 설정
os.add_dll_directory(r"C:\mecab\bin")

def test_single_confluence_page():
    """Confluence 폴더에서 게시물 한 개만 처리 테스트"""
    
    print("=" * 60)
    print("Confluence 단일 게시물 처리 테스트")
    print("=" * 60)
    
    # 스트리머 초기화
    streamer = ConfluenceFolderStreamer()
    
    # 폴더 ID
    folder_id = "11468801"
    
    try:
        # 폴더 내 페이지 조회
        print(f"📁 폴더 ID {folder_id}에서 페이지 조회 중...")
        pages = streamer.get_folder_pages(folder_id)
        
        if not pages:
            print("❌ 페이지를 찾을 수 없습니다.")
            return
        
        print(f"✅ {len(pages)}개 페이지 발견")
        
        # 첫 번째 페이지 선택
        first_page = pages[0]
        print(f"\n📄 첫 번째 페이지: {first_page['title']}")
        print(f"   페이지 ID: {first_page['id']}")
        print(f"   첨부파일 수: {len(first_page['attachments'])}")
        
        # 첨부파일이 있는지 확인
        if not first_page['attachments']:
            print("❌ 첨부파일이 없습니다.")
            return
        
        # 첫 번째 PDF 첨부파일 처리
        first_attachment = first_page['attachments'][0]
        print(f"\n📎 처리할 첨부파일: {first_attachment['title']}")
        
        # PDF 텍스트 추출
        print("📖 PDF 텍스트 추출 중...")
        text = streamer.stream_pdf_content(first_attachment['download_url'])
        
        if not text:
            print("❌ PDF 텍스트 추출 실패")
            return
        
        print(f"✅ 텍스트 추출 완료 ({len(text)}자)")
        print(f"   텍스트 미리보기: {text[:200]}...")
        
        # MST ID 추출
        mst_id = streamer.parse_filename_to_mst_id(first_attachment['title'])
        print(f"\n🆔 MST ID: {mst_id}")
        
        # 메타정보 추출
        print("\n📋 메타정보 추출 중...")
        metadata = streamer.extract_metadata(text)
        print("메타정보:")
        for key, value in metadata.items():
            print(f"  {key}: {value}")
        
        # 조단위 청킹
        print("\n✂️ 조단위 청킹 중...")
        chunks = streamer.chunk_by_articles(text)
        print(f"✅ {len(chunks)}개 조문으로 청킹 완료")
        
        # 키워드 추출
        print("\n🔍 키워드 추출 중...")
        keywords = streamer.extract_keywords(text)
        print(f"✅ {len(keywords)}개 키워드 추출 완료")
        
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
        output_file = f"confluence_test_result_{mst_id}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        print(f"\n💾 결과가 {output_file}에 저장되었습니다.")
        
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_single_confluence_page()
