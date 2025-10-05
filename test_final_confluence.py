import os
import json
from app.services.confluence_streamer import ConfluenceFolderStreamer

# MeCab 설정
os.add_dll_directory(r"C:\mecab\bin")

def test_final_confluence_system():
    """최종 Confluence 시스템 테스트"""
    
    print("=" * 60)
    print("최종 Confluence 시스템 테스트")
    print("=" * 60)
    
    # ConfluenceFolderStreamer 초기화
    streamer = ConfluenceFolderStreamer()
    
    # 실제 페이지 ID
    page_id = "11436035"
    
    try:
        print(f"📁 페이지 ID {page_id} 처리 중...")
        
        # 폴더 처리
        results = streamer.process_folder(page_id)
        
        print(f"✅ 처리 완료! {len(results)}개 청크 생성")
        
        if results:
            # 결과 통계
            total_chunks = len(results)
            unique_laws = len(set(result['lawId'] for result in results))
            total_keywords = sum(len(result['keywords']) for result in results)
            
            print(f"\n📊 처리 통계:")
            print(f"  - 처리된 법령 수: {unique_laws}")
            print(f"  - 생성된 청크 수: {total_chunks}")
            print(f"  - 총 키워드 수: {total_keywords}")
            print(f"  - 평균 청크당 키워드: {total_keywords // total_chunks if total_chunks > 0 else 0}")
            
            # 각 청크 결과 출력
            print(f"\n📄 청크별 처리 결과:")
            for i, result in enumerate(results, 1):
                print(f"\n{i}. {result['lawTitle']}")
                print(f"   - Law ID: {result['lawId']}")
                print(f"   - Chunk ID: {result['chunkId']}")
                print(f"   - City: {result['city']}")
                print(f"   - Department: {result['department']}")
                print(f"   - Keywords: {len(result['keywords'])}개")
                print(f"   - Chunk: {result['chunk'][:150]}...")
            
            # JSON 파일로 저장
            output_file = f"final_confluence_result_{page_id}.json"
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            
            print(f"\n💾 결과가 {output_file}에 저장되었습니다.")
            
            # 첫 번째 청크 상세 출력
            print(f"\n📄 첫 번째 청크 상세:")
            print(json.dumps(results[0], ensure_ascii=False, indent=2))
        
        else:
            print("❌ 처리된 결과가 없습니다.")
        
    except Exception as e:
        print(f"❌ 전체 처리 오류: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_final_confluence_system()




