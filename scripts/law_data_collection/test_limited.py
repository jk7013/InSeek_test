from xml_to_pdf_converter import LawXMLToPDFConverter

def test_limited_ordinances():
    converter = LawXMLToPDFConverter()
    
    # 용인시 조례 목록 URL
    yongin_ordinance_list_url = "https://www.law.go.kr/DRF/lawSearch.do?OC=yex38144&target=ordin&query=%EC%9A%A9%EC%9D%B8%EC%8B%9C&type=HTML"
    
    print("제한된 수의 조례 다운로드 테스트 시작...")
    
    # 첫 번째 페이지에서 전체 페이지 수 확인
    first_page_html = converter.fetch_html_data(yongin_ordinance_list_url)
    if not first_page_html:
        print("첫 번째 페이지를 가져올 수 없습니다.")
        return
    
    total_pages = converter.get_total_pages(first_page_html)
    print(f"전체 페이지 수: {total_pages}페이지")
    
    # 첫 번째 페이지만 처리 (20개 조례)
    print("\n=== 1페이지 처리 중... ===")
    
    # 페이지 HTML 가져오기
    html_content = converter.fetch_html_data(yongin_ordinance_list_url)
    if not html_content:
        print("1페이지를 가져올 수 없습니다.")
        return
    
    # 조례 목록 파싱
    page_ordinances = converter.parse_ordinance_list(html_content)
    print(f"1페이지에서 {len(page_ordinances)}개의 조례를 찾았습니다.")
    
    # 처음 3개만 처리 (테스트용)
    test_ordinances = page_ordinances[:3]
    print(f"테스트용으로 {len(test_ordinances)}개 조례를 처리합니다.")
    
    # 각 조례 다운로드
    success_count = 0
    for i, ordinance in enumerate(test_ordinances, 1):
        print(f"\n[{i}/{len(test_ordinances)}] {ordinance['name']} 처리 중...")
        
        try:
            # 조례 상세 정보 가져오기
            xml_content = converter.fetch_ordinance_detail(ordinance['link'])
            if xml_content:
                # XML 파싱
                root = converter.parse_xml(xml_content)
                if root:
                    # 법령 정보 추출
                    law_info = converter.extract_law_info(root)
                    
                    # 파일명 생성
                    import re
                    from datetime import datetime
                    safe_name = re.sub(r'[<>:"/\\|?*]', '_', ordinance['name'])
                    output_filename = f"test_{safe_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
                    
                    # PDF 생성
                    converter.create_pdf(law_info, output_filename)
                    success_count += 1
                    print(f"✓ {ordinance['name']} 다운로드 완료")
                else:
                    print(f"✗ {ordinance['name']} XML 파싱 실패")
            else:
                print(f"✗ {ordinance['name']} 상세 정보 가져오기 실패")
            
            # 서버 부하 방지를 위한 딜레이
            import time
            time.sleep(1)
            
        except Exception as e:
            print(f"✗ {ordinance['name']} 처리 중 오류: {e}")
            continue
    
    print(f"\n테스트 완료! 성공: {success_count}/{len(test_ordinances)}")

if __name__ == "__main__":
    test_limited_ordinances()



