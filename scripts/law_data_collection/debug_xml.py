from xml_to_pdf_converter import LawXMLToPDFConverter
import xml.etree.ElementTree as ET

def debug_xml():
    converter = LawXMLToPDFConverter()
    
    # 테스트용 URL
    test_url = "https://www.law.go.kr/DRF/lawService.do?OC=yex38144&target=ordin&MST=1668701&type=XML"
    
    print("XML 디버깅 시작...")
    
    # XML 데이터 가져오기
    xml_content = converter.fetch_xml_data(test_url)
    if xml_content:
        print(f"XML 데이터 길이: {len(xml_content)}")
        print("XML 내용 미리보기:")
        print(xml_content[:500])
        print("\n" + "="*50 + "\n")
        
        # XML 파싱
        root = converter.parse_xml(xml_content)
        if root:
            print(f"XML 루트 태그: {root.tag}")
            print("직계 자식 태그들:")
            for child in root:
                print(f"  - {child.tag}: {child.text[:100] if child.text else 'None'}")
            
            print("\n" + "="*50 + "\n")
            
            # 자치법규기본정보 태그 자세히 보기
            basic_info = root.find('.//자치법규기본정보')
            if basic_info is not None:
                print("자치법규기본정보 태그 발견")
                print("자치법규기본정보의 자식 태그들:")
                for child in basic_info:
                    print(f"  - {child.tag}: {child.text if child.text else 'None'}")
                    
                    # 법령명 태그가 있는지 확인
                    if child.tag == '법령명':
                        print(f"    *** 법령명 발견: {child.text} ***")
            else:
                print("자치법규기본정보 태그를 찾을 수 없습니다.")
                
                # 다른 가능한 태그들 확인
                possible_tags = ['법령명', '제목', 'title', 'name']
                for tag in possible_tags:
                    found = root.find(f'.//{tag}')
                    if found is not None:
                        print(f"태그 '{tag}' 발견: {found.text}")
            
            print("\n" + "="*50 + "\n")
            
            # 전체 XML에서 법령명 패턴 찾기
            xml_text = ET.tostring(root, encoding='unicode')
            if '법령명' in xml_text:
                print("XML에 '법령명' 텍스트가 포함되어 있습니다.")
                # 법령명 주변 텍스트 찾기
                import re
                pattern = r'<법령명[^>]*>(.*?)</법령명>'
                matches = re.findall(pattern, xml_text)
                if matches:
                    print(f"법령명 태그 내용: {matches}")
                else:
                    print("법령명 태그를 찾을 수 없습니다.")
            else:
                print("XML에 '법령명' 텍스트가 없습니다.")
        else:
            print("XML 파싱 실패")
    else:
        print("XML 데이터를 가져올 수 없습니다.")

if __name__ == "__main__":
    debug_xml()



