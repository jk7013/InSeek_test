from xml_to_pdf_converter import LawXMLToPDFConverter

def test_single_ordinance():
    converter = LawXMLToPDFConverter()
    
    # 테스트용 URL (용인시 조례 하나만)
    test_url = "https://www.law.go.kr/DRF/lawService.do?OC=yex38144&target=ordin&MST=1668701&type=XML"
    
    print("테스트 시작...")
    
    # XML 데이터 가져오기
    xml_content = converter.fetch_xml_data(test_url)
    if xml_content:
        print(f"XML 데이터 길이: {len(xml_content)}")
        
        # XML 파싱
        root = converter.parse_xml(xml_content)
        if root:
            print(f"XML 파싱 성공: {root.tag}")
            
            # 법령 정보 추출
            law_info = converter.extract_law_info(root)
            print(f"추출된 정보: {law_info.keys()}")
            
            if law_info.get('법령명'):
                print(f"법령명: {law_info['법령명']}")
                
                # PDF 생성 (MST 번호 포함)
                safe_name = law_info['법령명'].replace('/', '-').replace('\\', '-').replace(':', '-')
                if law_info.get('MST번호'):
                    output_filename = f"test_{safe_name}_{law_info['MST번호']}.pdf"
                else:
                    output_filename = f"test_{safe_name}.pdf"
                converter.create_pdf(law_info, output_filename)
                print(f"PDF 생성 완료: {output_filename}")
            else:
                print("법령명을 찾을 수 없습니다.")
        else:
            print("XML 파싱 실패")
    else:
        print("XML 데이터를 가져올 수 없습니다.")

if __name__ == "__main__":
    test_single_ordinance()



