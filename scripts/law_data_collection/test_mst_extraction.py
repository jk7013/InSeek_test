from xml_to_pdf_converter import LawXMLToPDFConverter
import xml.etree.ElementTree as ET

def test_mst_extraction():
    converter = LawXMLToPDFConverter()
    
    # 테스트용 URL (MST 번호가 포함된 URL)
    test_url = "https://www.law.go.kr/DRF/lawService.do?OC=yex38144&target=ordin&MST=1668701&type=XML"
    
    print("MST 번호 추출 테스트 시작...")
    print(f"테스트 URL: {test_url}")
    print("="*60)
    
    # XML 데이터 가져오기
    xml_content = converter.fetch_xml_data(test_url)
    if xml_content:
        print(f"XML 데이터 길이: {len(xml_content)}")
        print("XML 내용 미리보기:")
        print(xml_content[:500])
        print("\n" + "="*60)
        
        # XML 파싱
        root = converter.parse_xml(xml_content)
        if root:
            print(f"XML 루트 태그: {root.tag}")
            print("직계 자식 태그들:")
            for child in root:
                print(f"  - {child.tag}: {child.text[:100] if child.text else 'None'}")
            
            print("\n" + "="*30 + " MST 번호 추출 테스트 " + "="*30)
            
            # MST 번호 추출 시도
            mst_number = root.findtext('.//MST', '')
            if not mst_number:
                mst_number = root.findtext('.//법령번호', '')
            if not mst_number:
                mst_number = root.findtext('.//법령ID', '')
            if not mst_number:
                mst_number = root.findtext('.//ID', '')
            
            if mst_number:
                print(f"✅ MST 번호 찾음: {mst_number}")
            else:
                print("❌ MST 번호를 찾을 수 없습니다.")
                
                # XML 전체에서 MST 관련 태그 찾기
                xml_text = ET.tostring(root, encoding='unicode')
                print("XML에서 MST 관련 태그 검색 중...")
                import re
                mst_patterns = [
                    r'<MST[^>]*>(.*?)</MST>',
                    r'<법령번호[^>]*>(.*?)</법령번호>',
                    r'<법령ID[^>]*>(.*?)</법령ID>',
                    r'<ID[^>]*>(.*?)</ID>'
                ]
                
                for pattern in mst_patterns:
                    matches = re.findall(pattern, xml_text)
                    if matches:
                        print(f"패턴 '{pattern}'에서 발견: {matches}")
            
            # 법령 정보 추출 테스트
            print("\n" + "="*30 + " 법령 정보 추출 테스트 " + "="*30)
            law_info = converter.extract_law_info(root)
            
            print("추출된 법령 정보:")
            for key, value in law_info.items():
                if key != '조문':  # 조문은 너무 길어서 제외
                    print(f"  - {key}: {value}")
            
            # 파일명 생성 테스트
            print("\n" + "="*30 + " 파일명 생성 테스트 " + "="*30)
            if law_info.get('법령명'):
                safe_name = law_info['법령명'].replace('/', '-').replace('\\', '-').replace(':', '-')
                if law_info.get('MST번호'):
                    filename = f"{safe_name}_{law_info['MST번호']}.pdf"
                    print(f"✅ 생성된 파일명: {filename}")
                else:
                    filename = f"{safe_name}_MST없음.pdf"
                    print(f"⚠️ MST 번호 없음: {filename}")
            else:
                print("❌ 법령명을 찾을 수 없습니다.")
            
        else:
            print("XML 파싱 실패")
    else:
        print("XML 데이터를 가져올 수 없습니다.")

if __name__ == "__main__":
    test_mst_extraction()
