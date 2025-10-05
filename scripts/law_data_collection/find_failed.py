from xml_to_pdf_converter import LawXMLToPDFConverter

def find_failed_ordinance():
    converter = LawXMLToPDFConverter()
    
    # 용인시 조례 목록 URL
    yongin_ordinance_list_url = "https://www.law.go.kr/DRF/lawSearch.do?OC=yex38144&target=ordin&query=%EC%9A%A9%EC%9D%B8%EC%8B%9C&type=HTML"
    
    print("실패한 조례 찾기 시작...")
    
    # 첫 번째 페이지에서 전체 페이지 수 확인
    first_page_html = converter.fetch_html_data(yongin_ordinance_list_url)
    if not first_page_html:
        print("첫 번째 페이지를 가져올 수 없습니다.")
        return
    
    total_pages = converter.get_total_pages(first_page_html)
    print(f"전체 페이지 수: {total_pages}페이지")
    
    # 모든 페이지의 조례 목록 수집
    all_ordinances = []
    
    for page in range(1, total_pages + 1):
        print(f"\n=== {page}페이지 처리 중... ===")
        
        # 페이지 URL 생성
        if page == 1:
            page_url = yongin_ordinance_list_url
        else:
            if '?' in yongin_ordinance_list_url:
                page_url = f"{yongin_ordinance_list_url}&page={page}"
            else:
                page_url = f"{yongin_ordinance_list_url}?page={page}"
        
        # 페이지 HTML 가져오기
        html_content = converter.fetch_html_data(page_url)
        if not html_content:
            print(f"{page}페이지를 가져올 수 없습니다.")
            continue
        
        # 조례 목록 파싱
        page_ordinances = converter.parse_ordinance_list(html_content)
        print(f"{page}페이지에서 {len(page_ordinances)}개의 조례를 찾았습니다.")
        
        all_ordinances.extend(page_ordinances)
        
        # 서버 부하 방지를 위한 딜레이
        import time
        time.sleep(1)
    
    print(f"\n총 {len(all_ordinances)}개의 조례를 찾았습니다.")
    
    # 기존에 생성된 PDF 파일 목록 확인
    import os
    existing_pdfs = []
    pdf_dir = "용인시_조례"
    if os.path.exists(pdf_dir):
        for file in os.listdir(pdf_dir):
            if file.endswith('.pdf'):
                # 파일명에서 조례명 추출 (타임스탬프 제거)
                ordinance_name = file.split('_2025')[0]
                existing_pdfs.append(ordinance_name)
    
    print(f"기존 PDF 파일 수: {len(existing_pdfs)}개")
    
    # 실패한 조례 찾기
    failed_ordinances = []
    for ordinance in all_ordinances:
        ordinance_name = ordinance['name']
        if ordinance_name not in existing_pdfs:
            failed_ordinances.append(ordinance)
    
    print(f"\n실패한 조례 수: {len(failed_ordinances)}개")
    
    if failed_ordinances:
        print("\n실패한 조례 목록:")
        for i, ordinance in enumerate(failed_ordinances, 1):
            print(f"{i}. {ordinance['name']}")
            print(f"   링크: {ordinance['link']}")
            print()
        
        # 첫 번째 실패한 조례를 개별적으로 처리해보기
        if failed_ordinances:
            print(f"\n첫 번째 실패한 조례 처리 시도: {failed_ordinances[0]['name']}")
            try:
                xml_content = converter.fetch_ordinance_detail(failed_ordinances[0]['link'])
                if xml_content:
                    root = converter.parse_xml(xml_content)
                    if root:
                        law_info = converter.extract_law_info(root)
                        if law_info.get('법령명'):
                            print(f"법령명: {law_info['법령명']}")
                            print("이 조례는 정상적으로 처리될 수 있습니다.")
                        else:
                            print("법령명을 찾을 수 없습니다.")
                    else:
                        print("XML 파싱에 실패했습니다.")
                else:
                    print("XML 데이터를 가져올 수 없습니다.")
            except Exception as e:
                print(f"처리 중 오류 발생: {e}")
    else:
        print("모든 조례가 성공적으로 처리되었습니다!")

if __name__ == "__main__":
    find_failed_ordinance()


