from xml_to_pdf_converter import LawXMLToPDFConverter
from datetime import datetime
import re
import os

def fix_failed_ordinance():
    converter = LawXMLToPDFConverter()
    
    # 실패한 조례 정보
    failed_ordinance = {
        'name': '용인시의회 공무원 후생복지에 관한 조례',
        'link': 'http://www.law.go.kr/DRF/lawService.do?OC=yex38144&target=ordin&MST=1668745&type=HTML'
    }
    
    print(f"실패한 조례 수정 시작: {failed_ordinance['name']}")
    
    try:
        # 조례 상세 정보 가져오기
        xml_content = converter.fetch_ordinance_detail(failed_ordinance['link'])
        if xml_content:
            print("XML 데이터 가져오기 성공")
            
            # XML 파싱
            root = converter.parse_xml(xml_content)
            if root:
                print("XML 파싱 성공")
                
                # 법령 정보 추출
                law_info = converter.extract_law_info(root)
                if law_info.get('법령명'):
                    print(f"법령명: {law_info['법령명']}")
                    
                    # 파일명 생성
                    safe_name = re.sub(r'[<>:"/\\|?*]', '_', failed_ordinance['name'])
                    output_filename = os.path.join("용인시_조례", f"{safe_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")
                    
                    # PDF 생성
                    converter.create_pdf(law_info, output_filename)
                    print(f"✓ PDF 생성 완료: {output_filename}")
                    
                    # 최종 확인
                    if os.path.exists(output_filename):
                        print(f"파일이 성공적으로 생성되었습니다: {output_filename}")
                        print(f"파일 크기: {os.path.getsize(output_filename)} bytes")
                    else:
                        print("파일 생성에 실패했습니다.")
                else:
                    print("법령명을 찾을 수 없습니다.")
            else:
                print("XML 파싱에 실패했습니다.")
        else:
            print("XML 데이터를 가져올 수 없습니다.")
            
    except Exception as e:
        print(f"처리 중 오류 발생: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    fix_failed_ordinance()

