import requests
import xml.etree.ElementTree as ET
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import re
from datetime import datetime
from bs4 import BeautifulSoup
import time
import os

class LawXMLToPDFConverter:
    def __init__(self):
        # 한글 폰트 등록 (맑은 고딕 우선 사용)
        try:
            # Windows의 맑은 고딕 폰트 사용 (한글 지원 우수)
            pdfmetrics.registerFont(TTFont('MalgunGothic', 'C:/Windows/Fonts/malgun.ttf'))
            self.font_name = 'MalgunGothic'
            print("한글 폰트 등록 성공: MalgunGothic (맑은 고딕)")
        except Exception as e:
            try:
                # 대안: 나눔고딕
                pdfmetrics.registerFont(TTFont('NanumGothic', 'C:/Windows/Fonts/NanumGothic.ttf'))
                self.font_name = 'NanumGothic'
                print("한글 폰트 등록 성공: NanumGothic (나눔고딕)")
            except:
                try:
                    # macOS의 경우
                    pdfmetrics.registerFont(TTFont('AppleGothic', '/System/Library/Fonts/AppleGothic.ttf'))
                    self.font_name = 'AppleGothic'
                    print("한글 폰트 등록 성공: AppleGothic")
                except:
                    # 폰트를 찾을 수 없는 경우 기본 폰트 사용
                    print("한글 폰트를 찾을 수 없습니다. 기본 폰트를 사용합니다.")
                    print("한글이 제대로 표시되지 않을 수 있습니다.")
                    self.font_name = 'Helvetica'
        
        self.setup_styles()
    
    def setup_styles(self):
        """PDF 스타일 설정"""
        self.styles = getSampleStyleSheet()
        
        # 제목 스타일 (1번 사진처럼 명확하고 강조)
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=20,
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName=self.font_name,
            textColor='black',
            spaceBefore=20
        )
        
        # 조문 제목 스타일
        self.article_title_style = ParagraphStyle(
            'ArticleTitle',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceBefore=12,
            spaceAfter=6,
            fontName=self.font_name
        )
        
        # 본문 스타일
        self.body_style = ParagraphStyle(
            'CustomBody',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=6,
            fontName=self.font_name,
            leading=14
        )
        
        # 메타정보 스타일 (1번 사진처럼 명확하게)
        self.meta_style = ParagraphStyle(
            'MetaInfo',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=8,
            fontName=self.font_name,
            textColor='black',
            alignment=TA_LEFT
        )
    
    def fetch_html_data(self, url):
        """HTML 데이터를 URL에서 가져오기"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            response = requests.get(url, headers=headers)
            response.encoding = 'utf-8'
            
            if response.status_code == 200:
                return response.text
            else:
                print(f"HTTP 에러: {response.status_code}")
                return None
        except Exception as e:
            print(f"HTML 데이터 가져오기 실패: {e}")
            return None
    
    def fetch_ordinance_detail(self, detail_url):
        """조례 상세 페이지에서 XML 데이터 가져오기"""
        try:
            # HTML 페이지에서 XML 링크 찾기
            html_content = self.fetch_html_data(detail_url)
            if not html_content:
                return None
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # XML 링크 찾기 (보통 페이지에 XML 버튼이나 링크가 있음)
            xml_link = None
            
            # 방법 1: XML 버튼 찾기
            xml_button = soup.find('a', string=re.compile(r'XML', re.IGNORECASE))
            if xml_button:
                xml_link = xml_button.get('href')
            
            # 방법 2: URL 패턴으로 XML 링크 생성
            if not xml_link:
                # URL에서 type=HTML을 type=XML로 변경
                xml_link = detail_url.replace('type=HTML', 'type=XML')
            
            if xml_link:
                print(f"XML 링크: {xml_link}")
                return self.fetch_xml_data(xml_link)
            else:
                print("XML 링크를 찾을 수 없습니다.")
                return None
                
        except Exception as e:
            print(f"조례 상세 정보 가져오기 실패: {e}")
            return None
    
    def get_total_pages(self, html_content):
        """전체 페이지 수 확인"""
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 디버깅: HTML 구조 확인
        print("HTML 구조 분석 중...")
        
        # 총 건수 확인 - 다양한 방법으로 시도
        total_count = None
        
        # 방법 1: "총 X건" 패턴 찾기 (더 넓은 범위로 검색)
        total_count_text = soup.find(string=re.compile(r'총\s*\d+건'))
        if total_count_text:
            total_count = int(re.search(r'총\s*(\d+)건', total_count_text).group(1))
            print(f"방법 1로 총 조례 수 찾음: {total_count}건")
        
        # 방법 1-1: 더 정확한 패턴으로 찾기
        if not total_count:
            # 전체 텍스트에서 "총709건" 같은 패턴 찾기
            full_text = soup.get_text()
            total_match = re.search(r'총(\d+)건', full_text)
            if total_match:
                total_count = int(total_match.group(1))
                print(f"방법 1-1로 총 조례 수 찾음: {total_count}건")
        
        # 방법 2: 페이지네이션에서 마지막 페이지 번호 찾기
        if not total_count:
            # 다양한 페이지네이션 클래스 시도
            pagination_selectors = [
                'div.pagination', 'ul.pagination', 'div.page', 'ul.page',
                'div[class*="page"]', 'ul[class*="page"]', 'div[class*="paging"]', 'ul[class*="paging"]'
            ]
            
            for selector in pagination_selectors:
                pagination = soup.select(selector)
                if pagination:
                    print(f"페이지네이션 발견: {selector}")
                    page_links = pagination[0].find_all('a')
                    if page_links:
                        last_page = 1
                        for link in page_links:
                            try:
                                page_text = link.get_text(strip=True)
                                if page_text.isdigit():
                                    page_num = int(page_text)
                                    if page_num > last_page:
                                        last_page = page_num
                            except:
                                continue
                        total_count = last_page * 20  # 페이지당 20개
                        print(f"방법 2로 총 조례 수 추정: {total_count}건 (마지막 페이지: {last_page})")
                        break
        
        # 방법 3: 전체 텍스트에서 패턴 찾기 (더 정확한 패턴)
        if not total_count:
            full_text = soup.get_text()
            print("전체 텍스트에서 패턴 검색 중...")
            print("텍스트 미리보기:", full_text[:500])
            
            # 다양한 패턴 시도
            patterns = [
                r'총\s*(\d+)\s*건',
                r'(\d+)\s*건\s*전체',
                r'전체\s*(\d+)\s*건',
                r'검색결과\s*(\d+)\s*건',
                r'(\d+)\s*건\s*검색'
            ]
            
            for pattern in patterns:
                match = re.search(pattern, full_text)
                if match:
                    total_count = int(match.group(1))
                    print(f"방법 3으로 총 조례 수 찾음: {total_count}건 (패턴: {pattern})")
                    break
        
        # 방법 4: 테이블 행 수로 추정 (현재 페이지만)
        if not total_count:
            table = soup.find('table')
            if table:
                rows = table.find_all('tr')[1:]  # 헤더 제외
                total_count = len(rows)
                print(f"방법 4로 총 조례 수 추정: {total_count}건 (현재 페이지 행 수)")
        
        # 방법 5: 하드코딩된 값 사용 (임시)
        if not total_count:
            # 이미지에서 확인된 709건을 하드코딩
            total_count = 709
            print(f"방법 5로 총 조례 수 설정: {total_count}건 (하드코딩)")
        
        if total_count:
            print(f"총 조례 수: {total_count}건")
            
            # 페이지당 20개씩 표시되므로 전체 페이지 수 계산
            total_pages = (total_count + 19) // 20  # 올림 나눗셈
            print(f"전체 페이지 수: {total_pages}페이지")
            return total_pages
        
        print("총 건수를 찾을 수 없어 기본값 1페이지를 사용합니다.")
        return 1  # 기본값
    
    def download_all_ordinances(self, list_url, output_dir="용인시_조례"):
        """용인시 조례 목록 전체 다운로드"""
        print(f"용인시 조례 목록 다운로드 시작: {list_url}")
        
        # 출력 디렉토리 생성
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            print(f"출력 디렉토리 생성: {output_dir}")
        
        # 첫 번째 페이지에서 전체 페이지 수 확인
        first_page_html = self.fetch_html_data(list_url)
        if not first_page_html:
            print("첫 번째 페이지를 가져올 수 없습니다.")
            return
        
        total_pages = self.get_total_pages(first_page_html)
        
        # 모든 페이지의 조례 목록 수집
        all_ordinances = []
        
        for page in range(1, total_pages + 1):
            print(f"\n=== {page}페이지 처리 중... ===")
            
            # 페이지 URL 생성
            if page == 1:
                page_url = list_url
            else:
                # URL에 페이지 파라미터 추가
                if '?' in list_url:
                    page_url = f"{list_url}&page={page}"
                else:
                    page_url = f"{list_url}?page={page}"
            
            # 페이지 HTML 가져오기
            html_content = self.fetch_html_data(page_url)
            if not html_content:
                print(f"{page}페이지를 가져올 수 없습니다.")
                continue
            
            # 조례 목록 파싱
            page_ordinances = self.parse_ordinance_list(html_content)
            print(f"{page}페이지에서 {len(page_ordinances)}개의 조례를 찾았습니다.")
            
            all_ordinances.extend(page_ordinances)
            
            # 서버 부하 방지를 위한 딜레이
            time.sleep(1)
        
        print(f"\n총 {len(all_ordinances)}개의 조례를 찾았습니다.")
        
        # 각 조례 다운로드
        success_count = 0
        for i, ordinance in enumerate(all_ordinances, 1):
            print(f"\n[{i}/{len(all_ordinances)}] {ordinance['name']} 처리 중...")
            
            try:
                # 조례 상세 정보 가져오기
                xml_content = self.fetch_ordinance_detail(ordinance['link'])
                if xml_content:
                    # XML 파싱
                    root = self.parse_xml(xml_content)
                    if root:
                        # 법령 정보 추출
                        law_info = self.extract_law_info(root)
                        
                        # 파일명 생성 (법령명_MST번호 형식)
                        safe_name = re.sub(r'[<>:"/\\|?*]', '_', ordinance['name'])
                        
                        # MST 번호가 있으면 파일명에 포함
                        if law_info.get('MST번호'):
                            output_filename = os.path.join(output_dir, f"{safe_name}_{law_info['MST번호']}.pdf")
                        else:
                            # MST 번호가 없으면 기존 방식 사용
                            output_filename = os.path.join(output_dir, f"{safe_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")
                        
                        # PDF 생성
                        self.create_pdf(law_info, output_filename)
                        success_count += 1
                        print(f"✓ {ordinance['name']} 다운로드 완료")
                    else:
                        print(f"✗ {ordinance['name']} XML 파싱 실패")
                else:
                    print(f"✗ {ordinance['name']} 상세 정보 가져오기 실패")
                
                # 서버 부하 방지를 위한 딜레이
                time.sleep(1)
                
            except Exception as e:
                print(f"✗ {ordinance['name']} 처리 중 오류: {e}")
                continue
        
        print(f"\n다운로드 완료! 성공: {success_count}/{len(all_ordinances)}")
    
    def fetch_xml_data(self, url):
        """XML 데이터를 URL에서 가져오기"""
        try:
            response = requests.get(url)
            response.encoding = 'utf-8'
            
            if response.status_code == 200:
                return response.text
            else:
                print(f"HTTP 에러: {response.status_code}")
                return None
        except Exception as e:
            print(f"XML 데이터 가져오기 실패: {e}")
            return None
    
    def fetch_law_detail(self, detail_link):
        """법령 상세 내용 가져오기"""
        try:
            # 상대 경로를 절대 URL로 변환
            if detail_link.startswith('/'):
                base_url = "http://www.law.go.kr"
                full_url = base_url + detail_link
            else:
                full_url = detail_link
            
            print(f"상세 내용 가져오는 중: {full_url}")
            response = requests.get(full_url)
            response.encoding = 'utf-8'
            
            if response.status_code == 200:
                return response.text
            else:
                print(f"상세 내용 HTTP 에러: {response.status_code}")
                return None
        except Exception as e:
            print(f"상세 내용 가져오기 실패: {e}")
            return None
    
    def parse_ordinance_list(self, html_content):
        """용인시 조례 목록 파싱"""
        soup = BeautifulSoup(html_content, 'html.parser')
        ordinances = []
        
        # 테이블에서 조례 목록 추출
        table = soup.find('table')
        if table:
            rows = table.find_all('tr')[1:]  # 헤더 제외
            for row in rows:
                cells = row.find_all('td')
                if len(cells) >= 2:
                    ordinance_info = {}
                    
                    # 조례명과 링크 추출
                    name_cell = cells[1]  # 두 번째 열이 조례명
                    link = name_cell.find('a')
                    if link:
                        ordinance_info['name'] = link.get_text(strip=True)
                        ordinance_info['link'] = link.get('href')
                        if ordinance_info['link'].startswith('/'):
                            ordinance_info['link'] = 'http://www.law.go.kr' + ordinance_info['link']
                        
                        # 공포일자, 시행일 등 추가 정보
                        if len(cells) >= 6:
                            ordinance_info['promulgation_date'] = cells[5].get_text(strip=True)  # 공포일자
                            ordinance_info['enforcement_date'] = cells[6].get_text(strip=True)  # 시행일
                        
                        ordinances.append(ordinance_info)
        
        return ordinances
    
    def parse_xml(self, xml_content):
        """XML 내용 파싱"""
        try:
            root = ET.fromstring(xml_content)
            return root
        except ET.ParseError as e:
            print(f"XML 파싱 에러: {e}")
            return None
    
    def clean_text(self, text):
        """텍스트 정리 (HTML 태그 제거 등)"""
        if text is None:
            return ""
        
        # HTML 태그 제거
        text = re.sub(r'<[^>]+>', '', text)
        # 연속된 공백 정리
        text = re.sub(r'\s+', ' ', text)
        # 앞뒤 공백 제거
        text = text.strip()
        
        return text
    
    def extract_law_info(self, root):
        """법령 정보 추출"""
        law_info = {}
        
        # 디버깅: XML 구조 출력
        print("XML 루트 태그:", root.tag)
        print("직계 자식 태그들:")
        for child in root:
            print(f"  - {child.tag}: {child.text[:50] if child.text else 'None'}")
        
        # MST 번호 추출 (법령정보센터 고유 식별자)
        mst_number = root.findtext('.//자치법규일련번호', '')
        if not mst_number:
            mst_number = root.findtext('.//MST', '')
        if not mst_number:
            # 다른 가능한 태그들에서 MST 번호 찾기
            mst_number = root.findtext('.//법령번호', '')
        if not mst_number:
            mst_number = root.findtext('.//법령ID', '')
        if not mst_number:
            mst_number = root.findtext('.//ID', '')
        
        if mst_number:
            law_info['MST번호'] = mst_number
            print(f"MST 번호 찾음: {mst_number}")
        else:
            law_info['MST번호'] = ''
            print("MST 번호를 찾을 수 없습니다.")
        
        # 자치법규기본정보에서 기본 정보 추출
        basic_info = root.find('.//자치법규기본정보')
        if basic_info is not None:
            print("자치법규기본정보 태그 발견")
            # 자치법규명 태그 사용 (법령명 대신)
            law_info['법령명'] = self.clean_text(basic_info.findtext('자치법규명', ''))
            law_info['공포일자'] = basic_info.findtext('공포일자', '')
            law_info['공포번호'] = basic_info.findtext('공포번호', '')
            law_info['시행일자'] = basic_info.findtext('시행일자', '')
            law_info['소관부처'] = basic_info.findtext('담당부서명', '')  # 담당부서명 사용
        else:
            # 기본정보 태그가 없는 경우 다른 방법 시도
            print("자치법규기본정보 태그를 찾을 수 없습니다. 다른 구조를 시도합니다.")
            
            # 자치법규명 직접 찾기
            law_name = root.findtext('.//자치법규명', '')
            if law_name:
                law_info['법령명'] = self.clean_text(law_name)
                print(f"법령명 찾음: {law_info['법령명']}")
            
            # 공포일자 등 찾기
            law_info['공포일자'] = root.findtext('.//공포일자', '')
            law_info['공포번호'] = root.findtext('.//공포번호', '')
            law_info['시행일자'] = root.findtext('.//시행일자', '')
            law_info['소관부처'] = root.findtext('.//담당부서명', '')
        
        # 조문 정보 추출 - 자치법규의 경우 다른 구조 사용
        articles = []
        
        # 방법 1: 조문 태그 안의 조 태그에서 추출
        print("조문 태그 안의 조 태그 검색 중...")
        for article in root.findall('.//조문/조'):
            article_info = {}
            
            # 조문번호 처리 (앞의 0 제거)
            raw_number = article.findtext('조문번호', '')
            if raw_number:
                # 000100 -> 1, 000200 -> 2 등으로 변환
                try:
                    article_info['조문번호'] = str(int(raw_number) // 100)
                except:
                    article_info['조문번호'] = raw_number
            else:
                article_info['조문번호'] = ''
            
            # 조제목과 조내용 결합
            조제목 = self.clean_text(article.findtext('조제목', ''))
            조내용 = self.clean_text(article.findtext('조내용', ''))
            
            # 조제목이 있으면 조문내용에 포함
            if 조제목:
                article_info['조문제목'] = 조제목
                if 조내용:
                    article_info['조문내용'] = f"{조내용}"
                else:
                    article_info['조문내용'] = 조제목
            else:
                article_info['조문제목'] = ''
                article_info['조문내용'] = 조내용
            
            # 항 정보
            paragraphs = []
            for para in article.findall('.//항'):
                para_info = {}
                para_info['항번호'] = para.findtext('항번호', '')
                para_info['항내용'] = self.clean_text(para.findtext('항내용', ''))
                paragraphs.append(para_info)
            
            article_info['항목'] = paragraphs
            articles.append(article_info)
        
        print(f"조문 태그 안의 조 태그에서 {len(articles)}개 조문 발견")
        
        # 방법 2: 조문 태그에서 직접 추출 (기존 방식)
        if not articles:
            print("조문 태그 검색 중...")
            for article in root.findall('.//조문'):
                article_info = {}
                article_info['조문번호'] = article.findtext('조문번호', '')
                article_info['조문제목'] = self.clean_text(article.findtext('조문제목', ''))
                article_info['조문내용'] = self.clean_text(article.findtext('조문내용', ''))
                
                # 항 정보
                paragraphs = []
                for para in article.findall('.//항'):
                    para_info = {}
                    para_info['항번호'] = para.findtext('항번호', '')
                    para_info['항내용'] = self.clean_text(para.findtext('항내용', ''))
                    paragraphs.append(para_info)
                
                article_info['항목'] = paragraphs
                articles.append(article_info)
            
            print(f"조문 태그에서 {len(articles)}개 조문 발견")
        
        # 방법 3: 조문단위 태그에서 추출
        if not articles:
            print("조문단위 태그 검색 중...")
            for article in root.findall('.//조문단위'):
                article_info = {}
                article_info['조문번호'] = article.findtext('조문번호', '')
                article_info['조문제목'] = self.clean_text(article.findtext('조문제목', ''))
                article_info['조문내용'] = self.clean_text(article.findtext('조문내용', ''))
                
                # 항 정보
                paragraphs = []
                for para in article.findall('.//항'):
                    para_info = {}
                    para_info['항번호'] = para.findtext('항번호', '')
                    para_info['항내용'] = self.clean_text(para.findtext('항내용', ''))
                    paragraphs.append(para_info)
                
                article_info['항목'] = paragraphs
                articles.append(article_info)
            
            print(f"조문단위 태그에서 {len(articles)}개 조문 발견")
        
        # 방법 4: 본문상세링크가 있는지 확인하여 상세 내용 가져오기
        if not articles:
            print("조문 태그를 찾을 수 없습니다. 본문상세링크를 확인합니다.")
            # 본문상세링크가 있는지 확인
            detail_link = root.findtext('.//본문상세링크', '')
            if detail_link:
                print(f"본문상세링크 발견: {detail_link}")
                
                # 상세 내용 가져오기
                detail_content = self.fetch_law_detail(detail_link)
                if detail_content:
                    print("상세 내용 파싱 중...")
                    print(f"상세 내용 길이: {len(detail_content)}")
                    
                    detail_root = self.parse_xml(detail_content)
                    if detail_root:
                        print(f"상세 내용 루트 태그: {detail_root.tag}")
                        print("상세 내용 직계 자식 태그들:")
                        for child in detail_root:
                            print(f"  - {child.tag}: {child.text[:100] if child.text else 'None'}")
                        
                        # 상세 내용에서 조문 정보 추출 시도
                        detail_articles = self.extract_articles_from_detail(detail_root)
                        if detail_articles:
                            articles = detail_articles
                            print(f"상세 내용에서 {len(articles)}개 조문을 찾았습니다.")
                        else:
                            print("상세 내용에서도 조문을 찾을 수 없습니다.")
                            
                            # 본문상세링크가 있는지 확인
                            detail_detail_link = detail_root.findtext('.//본문상세링크', '')
                            if detail_detail_link:
                                print(f"본문상세링크 발견: {detail_detail_link}")
                                
                                # 실제 조문 내용 가져오기
                                article_content = self.fetch_law_detail(detail_detail_link)
                                if article_content:
                                    print("조문 내용 파싱 중...")
                                    print(f"조문 내용 길이: {len(article_content)}")
                                    
                                    article_root = self.parse_xml(article_content)
                                    if article_root:
                                        print(f"조문 내용 루트 태그: {article_root.tag}")
                                        print("조문 내용 직계 자식 태그들:")
                                        for child in article_root:
                                            print(f"  - {child.tag}: {child.text[:100] if child.text else 'None'}")
                                        
                                        # 조문 내용에서 실제 조문 추출
                                        final_articles = self.extract_articles_from_detail(article_root)
                                        if final_articles:
                                            articles = final_articles
                                            print(f"조문 내용에서 {len(articles)}개 조문을 찾았습니다.")
                                        else:
                                            print("조문 내용에서도 조문을 찾을 수 없습니다.")
                                    else:
                                        print("조문 내용 파싱에 실패했습니다.")
                    else:
                        print("상세 내용 파싱에 실패했습니다.")
        
        # 방법 5: HTML 내용에서 조문 추출 시도
        if not articles:
            print("XML에서 조문을 찾을 수 없습니다. HTML 내용에서 추출을 시도합니다.")
            # HTML 내용을 직접 파싱하여 조문 추출
            html_articles = self.extract_articles_from_html(root)
            if html_articles:
                articles = html_articles
                print(f"HTML 내용에서 {len(articles)}개 조문을 찾았습니다.")
        
        # 방법 6: XML 전체 내용에서 조문 패턴 찾기
        if not articles:
            print("XML 전체 내용에서 조문 패턴을 찾습니다.")
            xml_text = ET.tostring(root, encoding='unicode')
            print(f"XML 전체 내용 길이: {len(xml_text)}")
            print("XML 내용 미리보기:")
            print(xml_text[:1000])
            
            # 조문 패턴 찾기 (제X조, 제X조의X 등)
            import re
            article_pattern = re.compile(r'제(\d+)조[의\s]*(.*?)(?=제\d+조|$)')
            matches = article_pattern.findall(xml_text)
            
            for i, match in enumerate(matches):
                article_info = {}
                article_info['조문번호'] = match[0]
                article_info['조문제목'] = self.clean_text(match[1][:100])
                article_info['조문내용'] = self.clean_text(match[1])
                articles.append(article_info)
            
            print(f"XML 패턴에서 {len(articles)}개 조문을 찾았습니다.")
        
        law_info['조문'] = articles
        
        return law_info

    def extract_articles_from_detail(self, root):
        """상세 내용에서 조문 정보 추출"""
        articles = []
        
        # 다양한 가능한 태그들 시도
        possible_tags = [
            './/조문단위',
            './/조문',
            './/article',
            './/section',
            './/div[@class="article"]',
            './/div[@class="section"]'
        ]
        
        for tag in possible_tags:
            found_articles = root.findall(tag)
            if found_articles:
                print(f"태그 '{tag}'에서 {len(found_articles)}개 항목 발견")
                for article in found_articles:
                    article_info = {}
                    article_info['조문번호'] = article.findtext('조문번호', '') or article.findtext('번호', '') or article.get('id', '')
                    article_info['조문제목'] = self.clean_text(article.findtext('조문제목', '') or article.findtext('제목', ''))
                    article_info['조문내용'] = self.clean_text(article.findtext('조문내용', '') or article.findtext('내용', '') or article.text or '')
                    
                    if article_info['조문내용']:  # 내용이 있는 경우만 추가
                        articles.append(article_info)
                
                if articles:
                    break
        
        return articles

    def extract_articles_from_html(self, root):
        """HTML 내용에서 조문 정보 추출"""
        articles = []
        
        # HTML 내용이 있는 태그 찾기
        html_content = root.findtext('.//HTML내용', '')
        if not html_content:
            # 다른 가능한 태그들 시도
            possible_html_tags = ['.//본문내용', './/내용', './/text', './/body']
            for tag in possible_html_tags:
                html_content = root.findtext(tag, '')
                if html_content:
                    break
        
        if html_content:
            print(f"HTML 내용 발견, 길이: {len(html_content)}")
            print("HTML 내용 미리보기:")
            print(html_content[:500])
            
            # BeautifulSoup으로 HTML 파싱
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # 조문 패턴 찾기 (제X조, 제X조의X 등)
            import re
            article_pattern = re.compile(r'제(\d+)조[의\s]*(.*?)(?=제\d+조|$)')
            matches = article_pattern.findall(html_content)
            
            for match in matches:
                article_info = {}
                article_info['조문번호'] = match[0]
                article_info['조문제목'] = self.clean_text(match[1])
                article_info['조문내용'] = self.clean_text(match[1])
                articles.append(article_info)
            
            if not articles:
                # 다른 방법: div나 p 태그에서 조문 찾기
                for div in soup.find_all(['div', 'p']):
                    text = div.get_text(strip=True)
                    if '조' in text and len(text) > 10:
                        article_info = {}
                        article_info['조문번호'] = '1'  # 기본값
                        article_info['조문제목'] = text[:50]
                        article_info['조문내용'] = text
                        articles.append(article_info)
        
        return articles
    
    def create_pdf(self, law_info, output_filename):
        """PDF 생성"""
        # 폰트 서브셋팅 비활성화로 한글 안정성 향상
        doc = SimpleDocTemplate(output_filename, pagesize=A4,
                              rightMargin=72, leftMargin=72,
                              topMargin=72, bottomMargin=18)
        
        content = []
        
        # 제목 (1번 사진처럼 명확하게)
        if law_info.get('법령명'):
            title = Paragraph(law_info['법령명'], self.title_style)
            content.append(title)
            content.append(Spacer(1, 20))
        
        # 메타 정보 (1번 사진처럼 구조화)
        if law_info.get('공포일자') or law_info.get('공포번호') or law_info.get('시행일자'):
            # 공포 정보를 별도로 표시
            if law_info.get('공포일자'):
                promulgation_info = f"공포일자: {law_info['공포일자']}"
                if law_info.get('공포번호'):
                    promulgation_info += f" | 공포번호: {law_info['공포번호']}"
                promulgation_para = Paragraph(promulgation_info, self.meta_style)
                content.append(promulgation_para)
            
            # 시행 정보를 별도로 표시
            if law_info.get('시행일자'):
                enforcement_info = f"시행일자: {law_info['시행일자']}"
                enforcement_para = Paragraph(enforcement_info, self.meta_style)
                content.append(enforcement_para)
            
            # 소관부처 정보
            if law_info.get('소관부처'):
                department_info = f"소관부처: {law_info['소관부처']}"
                department_para = Paragraph(department_info, self.meta_style)
                content.append(department_para)
            
            content.append(Spacer(1, 25))
        
        # 조문 내용
        if law_info.get('조문'):
            for article in law_info['조문']:
                # 조문 제목
                if article.get('조문번호') or article.get('조문제목'):
                    article_title = f"제{article.get('조문번호', '')}조"
                    if article.get('조문제목'):
                        article_title += f" ({article['조문제목']})"
                    
                    title_para = Paragraph(article_title, self.article_title_style)
                    content.append(title_para)
                
                # 조문 내용
                if article.get('조문내용'):
                    article_content = Paragraph(article['조문내용'], self.body_style)
                    content.append(article_content)
                
                # 항목 내용
                for para in article.get('항목', []):
                    if para.get('항내용'):
                        para_text = f"{para.get('항번호', '')}. {para['항내용']}"
                        para_content = Paragraph(para_text, self.body_style)
                        content.append(para_content)
                
                content.append(Spacer(1, 12))
        else:
            # 조문이 없는 경우 안내 메시지
            no_content_msg = Paragraph("이 법령의 조문 내용을 가져올 수 없습니다. 법령의 상세 내용을 확인하려면 본문상세링크를 사용하세요.", self.body_style)
            content.append(no_content_msg)
        
        # PDF 빌드
        try:
            doc.build(content)
            print(f"PDF 파일이 생성되었습니다: {output_filename}")
            print(f"사용된 폰트: {self.font_name}")
        except Exception as e:
            print(f"PDF 생성 중 오류 발생: {e}")
            # 폰트 관련 오류인 경우 기본 폰트로 재시도
            if "font" in str(e).lower():
                print("폰트 오류 발생. 기본 폰트로 재시도합니다.")
                self.font_name = 'Helvetica'
                self.setup_styles()
                try:
                    doc.build(content)
                    print(f"기본 폰트로 PDF 생성 성공: {output_filename}")
                except Exception as e2:
                    print(f"기본 폰트로도 PDF 생성 실패: {e2}")

def main():
    # 사용 예제
    converter = LawXMLToPDFConverter()
    
    # 용인시 조례 목록 URL
    yongin_ordinance_list_url = "https://www.law.go.kr/DRF/lawSearch.do?OC=yex38144&target=ordin&query=%EC%9A%A9%EC%9D%B8%EC%8B%9C&type=HTML"
    
    # 용인시 조례 전체 다운로드
    converter.download_all_ordinances(yongin_ordinance_list_url, "용인시_조례")
    
    print("용인시 조례 다운로드 완료!")

if __name__ == "__main__":
    main()