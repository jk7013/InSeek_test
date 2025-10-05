import os
import requests
import io
import logging
import re
from typing import List, Dict, Optional
from dotenv import load_dotenv
import pdfplumber

# MeCab 설정
os.add_dll_directory(r"C:\mecab\bin")
import MeCab

# 환경변수 로드
load_dotenv()

logger = logging.getLogger(__name__)

class ConfluenceFolderStreamer:
    """Confluence 폴더에서 PDF 파일들을 스트리밍으로 다운로드하고 처리"""
    
    def __init__(self):
        self.base_url = "https://pjk900701.atlassian.net"
        self.username = os.getenv("CONFLUENCE_USERNAME")
        self.api_token = os.getenv("CONFLUENCE_API_TOKEN")
        self.auth = (self.username, self.api_token)
        
        # MeCab 초기화
        try:
            self.tagger = MeCab.Tagger(r"-r C:/mecab/etc/mecabrc -d C:/mecab/share/mecab-ko-dic")
            logger.info("MeCab 초기화 성공!")
        except Exception as e:
            logger.error(f"MeCab 초기화 실패: {e}")
            self.tagger = None
    
    def get_folder_pages(self, folder_id: str) -> List[Dict]:
        """폴더 내 모든 페이지 조회"""
        # 폴더 ID로 페이지 조회
        url = f"{self.base_url}/wiki/rest/api/content/{folder_id}/child/page"
        params = {
            "expand": "children.attachment",
            "limit": 100
        }
        
        try:
            response = requests.get(url, auth=self.auth, params=params)
            response.raise_for_status()
            data = response.json()
            
            pages = []
            for page in data.get("results", []):
                if page.get("type") == "page":
                    pages.append({
                        "id": page["id"],
                        "title": page["title"],
                        "attachments": self._get_page_attachments(page["id"])
                    })
            
            # 페이지가 없으면 폴더 ID가 페이지 ID인 경우로 간주
            if not pages:
                logger.info(f"하위 페이지가 없음. 폴더 ID {folder_id}를 페이지 ID로 간주하여 직접 조회")
                raise Exception("No child pages found, treating as page ID")
            
            return pages
        except Exception as e:
            logger.info(f"폴더 페이지 조회 실패 또는 페이지 없음: {e}")
            # 폴더 ID가 페이지 ID인 경우 직접 조회
            try:
                url = f"{self.base_url}/wiki/rest/api/content/{folder_id}"
                params = {"expand": "space,version"}
                response = requests.get(url, auth=self.auth, params=params)
                response.raise_for_status()
                page = response.json()
                
                logger.info(f"페이지 직접 조회 성공: {page.get('title', 'Unknown')}")
                
                return [{
                    "id": page["id"],
                    "title": page["title"],
                    "attachments": self._get_page_attachments(page["id"])
                }]
            except Exception as e2:
                logger.error(f"페이지 직접 조회도 실패: {e2}")
                return []
    
    def _get_page_attachments(self, page_id: str) -> List[Dict]:
        """페이지의 첨부파일 조회"""
        url = f"{self.base_url}/wiki/rest/api/content/{page_id}/child/attachment"
        params = {"expand": "version"}
        
        try:
            response = requests.get(url, auth=self.auth, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            attachments = []
            for attachment in data.get("results", []):
                if attachment["title"].lower().endswith('.pdf'):
                    # 올바른 다운로드 URL 사용
                    download_url = f"{self.base_url}{attachment['_links']['download']}"
                    attachments.append({
                        "id": attachment["id"],
                        "title": attachment["title"],
                        "download_url": download_url
                    })
                    logger.info(f"첨부파일 발견: {attachment['title']}")
                    logger.info(f"다운로드 URL: {download_url}")
            
            logger.info(f"페이지 {page_id}에서 {len(attachments)}개 PDF 첨부파일 발견")
            return attachments
        except Exception as e:
            logger.error(f"첨부파일 조회 실패: {e}")
            return []
    
    def stream_pdf_content(self, download_url: str) -> Optional[str]:
        """PDF 파일을 스트리밍으로 다운로드하고 텍스트 추출"""
        try:
            logger.info(f"PDF 다운로드 시도: {download_url}")
            response = requests.get(download_url, auth=self.auth, stream=True, timeout=30)
            logger.info(f"PDF 다운로드 응답: {response.status_code}")
            response.raise_for_status()
            
            # PDF 텍스트 추출
            with pdfplumber.open(io.BytesIO(response.content)) as pdf:
                text = ""
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                
                logger.info(f"PDF 텍스트 추출 완료: {len(text)}자")
                return text
        except Exception as e:
            logger.error(f"PDF 스트리밍 실패: {e}")
            return None
    
    def parse_filename_to_mst_id(self, filename: str) -> Optional[str]:
        """파일명에서 MST ID 추출"""
        import re
        name_without_ext = os.path.splitext(filename)[0]
        match = re.search(r'_(\d+)$', name_without_ext)
        if match:
            number = match.group(1)
            return f"MST-{number}"
        return None
    
    def extract_metadata(self, text: str) -> Dict:
        """PDF 텍스트에서 메타정보 추출"""
        lines = text.split('\n')
        metadata = {}
        
        # 제목 추출 (첫 번째 줄에서)
        for line in lines:
            line = line.strip()
            if line and ('조례' in line or '규칙' in line):
                # 지자체명 추출
                if '용인시' in line:
                    metadata['city'] = '용인시'
                elif '수원시' in line:
                    metadata['city'] = '수원시'
                elif '성남시' in line:
                    metadata['city'] = '성남시'
                
                metadata['lawTitle'] = line
                break
        
        # 메타데이터 라인 찾기
        for i, line in enumerate(lines):
            line = line.strip()
            
            # 소관부처 추출
            if '소관부처' in line:
                # "소관부처: 자원순환과" 형태
                if ':' in line:
                    metadata['department'] = line.split(':')[1].strip()
                # "소관부처" 다음 줄에 있는 경우
                elif i + 1 < len(lines):
                    metadata['department'] = lines[i + 1].strip()
            
            # 공포일자, 공포번호, 시행일자 추출
            if '공포일자' in line or '공포번호' in line or '시행일자' in line:
                # "|"로 구분된 형태
                if '|' in line:
                    parts = line.split('|')
                    for part in parts:
                        part = part.strip()
                        if '공포일자' in part and ':' in part:
                            metadata['promulgation_date'] = part.split(':')[1].strip()
                        elif '공포번호' in part and ':' in part:
                            metadata['promulgation_number'] = part.split(':')[1].strip()
                        elif '시행일자' in part and ':' in part:
                            metadata['effective_date'] = part.split(':')[1].strip()
                # 개별 라인 형태
                else:
                    if '공포일자' in line and ':' in line:
                        metadata['promulgation_date'] = line.split(':')[1].strip()
                    elif '공포번호' in line and ':' in line:
                        metadata['promulgation_number'] = line.split(':')[1].strip()
                    elif '시행일자' in line and ':' in line:
                        metadata['effective_date'] = line.split(':')[1].strip()
        
        return metadata
    
    def chunk_by_articles(self, text: str) -> List[str]:
        """조단위로 청킹"""
        import re
        
        # 본문 시작점 찾기 (제1조부터)
        article_pattern = r'제\d+조\s*\([^)]+\)'
        matches = list(re.finditer(article_pattern, text))
        
        if not matches:
            return [text]  # 조문이 없으면 전체 텍스트 반환
        
        chunks = []
        for i, match in enumerate(matches):
            start_pos = match.start()
            
            # 다음 조문의 시작 위치 찾기
            if i + 1 < len(matches):
                end_pos = matches[i + 1].start()
            else:
                end_pos = len(text)
            
            chunk = text[start_pos:end_pos].strip()
            if chunk:
                chunks.append(chunk)
        
        return chunks
    
    def extract_keywords(self, text: str) -> List[str]:
        """하이브리드 검색용 키워드 추출 (중복 허용, 유니그램 토큰)"""
        try:
            if not self.tagger:
                logger.warning("MeCab이 초기화되지 않음. 정규식 방법 사용")
                return self._extract_keywords_regex(text)
            
            # MeCab으로 형태소 분석
            parsed = self.tagger.parse(text)
            lines = parsed.strip().split('\n')
            
            # 의미있는 단어만 추출 (명사, 형용사, 부사 등)
            all_words = []
            for line in lines:
                if line == 'EOS':
                    break
                
                parts = line.split('\t')
                if len(parts) >= 2:
                    word = parts[0]
                    morph_info = parts[1]
                    
                    # 품사 정보에서 의미있는 단어만 추출
                    # 명사, 형용사, 부사, 관형사, 감탄사 (동사 완전 제외)
                    if any(pos in morph_info for pos in ['NNG', 'NNP', 'NNBC', 'NR', 'NP', 'MM', 'MAG', 'MAJ', 'IC']):
                        # 2글자 이상인 단어만 선택 (유니그램 = 1개 토큰)
                        if len(word) >= 2:
                            all_words.append(word)
            
            # 불용어 제거
            stopwords = {
                # 조사, 어미
                '이', '가', '을', '를', '은', '는', '의', '에', '로', '으로', '와', '과', '도', '만', '부터', '까지',
                '에서', '에게', '한테', '에게서', '처럼', '같이', '만큼', '보다', '처럼',
                # 의미없는 단어
                '것', '수', '때', '곳', '지', '자', '들', '등', '및', '또한', '그리고',
                '하지만', '그러나', '따라서', '그러므로', '또는', '혹은',
                # 법령 관련 일반 용어
                '조례', '규칙', '법률', '시행', '공포', '일자', '번호', '부처', '소관',
                '목적', '정의', '적용', '범위', '책무', '사업자', '시장', '시의', '시가',
                '다음', '각호', '항목', '사항', '경우', '때에는', '이하', '이상', '이내',
                '또는', '및', '그', '밖에', '위하여', '따라', '의하여', '관하여'
            }
            
            # 불용어가 아닌 단어만 필터링
            filtered_words = [word for word in all_words if word not in stopwords]
            
            # 중복 허용하여 모든 키워드 반환 (빈도순으로 정렬)
            word_count = {}
            for word in filtered_words:
                word_count[word] = word_count.get(word, 0) + 1
            
            # 빈도순으로 정렬 (빈도가 같으면 길이순)
            sorted_keywords = sorted(filtered_words, 
                                   key=lambda x: (word_count[x], len(x)), 
                                   reverse=True)
            
            return sorted_keywords
            
        except Exception as e:
            logger.error(f"MeCab 키워드 추출 실패: {e}")
            # MeCab 실패 시 정규식 방법으로 fallback
            return self._extract_keywords_regex(text)
    
    def _extract_keywords_regex(self, text: str) -> List[str]:
        """정규식 기반 키워드 추출 (하이브리드 검색용, fallback)"""
        try:
            # 한글 2글자 이상 단어 추출 (유니그램 = 1개 토큰)
            korean_words = re.findall(r'[가-힣]{2,}', text)
            
            # 불용어 제거
            stopwords = {
                # 조사, 어미
                '이', '가', '을', '를', '은', '는', '의', '에', '로', '으로', '와', '과', '도', '만', '부터', '까지',
                '에서', '에게', '한테', '에게서', '처럼', '같이', '만큼', '보다', '처럼',
                # 의미없는 단어
                '것', '수', '때', '곳', '지', '자', '들', '등', '및', '또한', '그리고',
                '하지만', '그러나', '따라서', '그러므로', '또는', '혹은',
                # 법령 관련 일반 용어
                '조례', '규칙', '법률', '시행', '공포', '일자', '번호', '부처', '소관',
                '목적', '정의', '적용', '범위', '책무', '사업자', '시장', '시의', '시가',
                '다음', '각호', '항목', '사항', '경우', '때에는', '이하', '이상', '이내',
                '또는', '및', '그', '밖에', '위하여', '따라', '의하여', '관하여'
            }
            
            # 2글자 이상이고 불용어가 아닌 단어만 필터링
            keywords = [word for word in korean_words 
                       if len(word) >= 2 and word not in stopwords]
            
            # 단어 빈도 계산
            word_count = {}
            for word in keywords:
                word_count[word] = word_count.get(word, 0) + 1
            
            # 중복 허용하여 모든 키워드 반환 (빈도순으로 정렬)
            return sorted(keywords, 
                         key=lambda x: (word_count[x], len(x)), 
                         reverse=True)
        except Exception as e:
            logger.error(f"정규식 키워드 추출 실패: {e}")
            return []
    
    def process_folder(self, folder_id: str) -> List[Dict]:
        """폴더 전체 처리"""
        pages = self.get_folder_pages(folder_id)
        results = []
        
        for page in pages:
            for attachment in page["attachments"]:
                logger.info(f"처리 중: {attachment['title']}")
                
                # PDF 텍스트 추출
                text = self.stream_pdf_content(attachment["download_url"])
                if not text:
                    continue
                
                # MST ID 추출
                mst_id = self.parse_filename_to_mst_id(attachment["title"])
                if not mst_id:
                    continue
                
                # 메타정보 추출
                metadata = self.extract_metadata(text)
                
                # 조단위 청킹
                chunks = self.chunk_by_articles(text)
                
                # 키워드 추출
                keywords = self.extract_keywords(text)
                
                # 최종 JSON 생성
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
        
        return results

# 테스트 함수
def test_confluence_streamer():
    """Confluence 스트리머 테스트"""
    streamer = ConfluenceFolderStreamer()
    
    # 파일명 파싱 테스트
    test_filename = "용인시효행 장려 및 지원에 관한 조례_1347810.pdf"
    mst_id = streamer.parse_filename_to_mst_id(test_filename)
    print(f"파일명: {test_filename}")
    print(f"MST ID: {mst_id}")
    
    if mst_id:
        chunk_ids = [f"{mst_id}_{i}" for i in range(3)]
        print(f"청크 IDs: {chunk_ids}")

if __name__ == "__main__":
    test_confluence_streamer()
