"""
국가법령센터 데이터 수집 서비스
국가법령센터 API를 통해 법령 데이터를 수집하고 PDF를 다운로드합니다.
"""

import asyncio
import aiohttp
import aiofiles
import os
import json
import logging
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class LawDataService:
    """국가법령센터 데이터 수집 서비스"""
    
    def __init__(self, download_dir: str = "./data/laws"):
        self.download_dir = Path(download_dir)
        self.download_dir.mkdir(parents=True, exist_ok=True)
        
        # 국가법령센터 API 기본 설정
        self.base_url = "https://www.law.go.kr/DRF/lawSearch.do"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
    
    async def search_laws(self, keyword: str, page: int = 1, size: int = 20) -> List[Dict]:
        """법령 검색"""
        try:
            params = {
                "OC": "",  # 기관코드
                "target": "law",  # 검색대상: 법령
                "type": "HTML",  # 응답형식
                "query": keyword,  # 검색어
                "page": page,
                "size": size
            }
            
            async with aiohttp.ClientSession(headers=self.headers) as session:
                async with session.get(self.base_url, params=params) as response:
                    if response.status == 200:
                        data = await response.text()
                        return self._parse_search_results(data)
                    else:
                        logger.error(f"검색 실패: {response.status}")
                        return []
                        
        except Exception as e:
            logger.error(f"법령 검색 중 오류: {e}")
            return []
    
    async def get_law_detail(self, law_id: str) -> Optional[Dict]:
        """법령 상세 정보 조회"""
        try:
            params = {
                "OC": "",
                "target": "law",
                "type": "HTML",
                "ID": law_id
            }
            
            async with aiohttp.ClientSession(headers=self.headers) as session:
                async with session.get(self.base_url, params=params) as response:
                    if response.status == 200:
                        data = await response.text()
                        return self._parse_law_detail(data)
                    else:
                        logger.error(f"법령 상세 조회 실패: {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"법령 상세 조회 중 오류: {e}")
            return None
    
    async def download_law_pdf(self, law_id: str, law_name: str) -> Optional[str]:
        """법령 PDF 다운로드"""
        try:
            # PDF 다운로드 URL 생성
            pdf_url = f"https://www.law.go.kr/DRF/lawDownload.do?OC=&target=law&ID={law_id}&type=PDF"
            
            # 파일명 생성 (특수문자 제거)
            safe_name = "".join(c for c in law_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
            filename = f"{law_id}_{safe_name}.pdf"
            filepath = self.download_dir / filename
            
            async with aiohttp.ClientSession(headers=self.headers) as session:
                async with session.get(pdf_url) as response:
                    if response.status == 200:
                        async with aiofiles.open(filepath, 'wb') as f:
                            await f.write(await response.read())
                        
                        logger.info(f"PDF 다운로드 완료: {filename}")
                        return str(filepath)
                    else:
                        logger.error(f"PDF 다운로드 실패: {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"PDF 다운로드 중 오류: {e}")
            return None
    
    async def batch_download_laws(self, keywords: List[str], max_per_keyword: int = 10) -> List[str]:
        """키워드별로 법령을 일괄 다운로드"""
        downloaded_files = []
        
        for keyword in keywords:
            logger.info(f"키워드 '{keyword}' 검색 시작")
            
            # 검색 결과 조회
            laws = await self.search_laws(keyword, size=max_per_keyword)
            
            for law in laws[:max_per_keyword]:
                if law.get('id') and law.get('name'):
                    filepath = await self.download_law_pdf(law['id'], law['name'])
                    if filepath:
                        downloaded_files.append({
                            'keyword': keyword,
                            'law_id': law['id'],
                            'law_name': law['name'],
                            'filepath': filepath,
                            'download_time': datetime.now().isoformat()
                        })
            
            # API 호출 간격 조절
            await asyncio.sleep(1)
        
        # 다운로드 결과 저장
        result_file = self.download_dir / "download_history.json"
        async with aiofiles.open(result_file, 'w', encoding='utf-8') as f:
            await f.write(json.dumps(downloaded_files, ensure_ascii=False, indent=2))
        
        return downloaded_files
    
    def _parse_search_results(self, html_content: str) -> List[Dict]:
        """검색 결과 HTML 파싱"""
        # 실제 구현에서는 BeautifulSoup 등을 사용하여 HTML 파싱
        # 여기서는 간단한 예시 구조만 제공
        laws = []
        
        # HTML 파싱 로직 구현 필요
        # 예시 데이터 구조
        laws.append({
            'id': 'sample_law_id',
            'name': '샘플 법령명',
            'category': '행정규칙',
            'department': '행정안전부',
            'status': '시행'
        })
        
        return laws
    
    def _parse_law_detail(self, html_content: str) -> Optional[Dict]:
        """법령 상세 정보 HTML 파싱"""
        # 실제 구현에서는 BeautifulSoup 등을 사용하여 HTML 파싱
        # 여기서는 간단한 예시 구조만 제공
        
        return {
            'id': 'sample_law_id',
            'name': '샘플 법령명',
            'category': '행정규칙',
            'department': '행정안전부',
            'status': '시행',
            'content': '법령 내용...',
            'attachments': []
        }
    
    def get_downloaded_files(self) -> List[Dict]:
        """다운로드된 파일 목록 조회"""
        try:
            result_file = self.download_dir / "download_history.json"
            if result_file.exists():
                with open(result_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return []
        except Exception as e:
            logger.error(f"다운로드 히스토리 조회 중 오류: {e}")
            return []
    
    def cleanup_old_files(self, days: int = 30):
        """오래된 파일 정리"""
        try:
            cutoff_time = datetime.now().timestamp() - (days * 24 * 60 * 60)
            
            for file_path in self.download_dir.glob("*.pdf"):
                if file_path.stat().st_mtime < cutoff_time:
                    file_path.unlink()
                    logger.info(f"오래된 파일 삭제: {file_path.name}")
                    
        except Exception as e:
            logger.error(f"파일 정리 중 오류: {e}")


# 사용 예시
async def main():
    service = LawDataService()
    
    # 법령 검색
    laws = await service.search_laws("지방자치")
    print(f"검색 결과: {len(laws)}건")
    
    # PDF 다운로드
    keywords = ["지방자치", "행정규칙", "지방공무원"]
    downloaded = await service.batch_download_laws(keywords, max_per_keyword=5)
    print(f"다운로드 완료: {len(downloaded)}건")


if __name__ == "__main__":
    asyncio.run(main())

