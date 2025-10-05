import os
import io
import json
import uuid
import time
import logging
import requests
import pdfplumber
from typing import List, Dict, Optional, Tuple
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.http import models
from sentence_transformers import SentenceTransformer

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(levelname)s: %(message)s')
logger = logging.getLogger("indexer")

# 환경 변수 로드
load_dotenv()

CONFLUENCE_BASE_URL = os.getenv("CONFLUENCE_BASE_URL", "https://pjk900701.atlassian.net")
CONFLUENCE_USERNAME = os.getenv("CONFLUENCE_USERNAME")
CONFLUENCE_API_TOKEN = os.getenv("CONFLUENCE_API_TOKEN")
PARENT_PAGE_ID = os.getenv("PARENT_PAGE_ID", "11468801")
MAX_FILES = int(os.getenv("MAX_FILES", "1000"))  # 안전장치

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
QDRANT_COLLECTION = os.getenv("QDRANT_COLLECTION", "youngin")

# MeCab 설정 (confluence_streamer.py와 동일 경로)
# DLL 경로 추가 후 import
try:
    os.add_dll_directory(r"C:\mecab\bin")
except Exception:
    pass
import MeCab  # mecab dll 경로는 위에서 추가
try:
    TAGGER = MeCab.Tagger(r"-r C:/mecab/etc/mecabrc -d C:/mecab/share/mecab-ko-dic")
    logger.info("MeCab 초기화 성공!")
except Exception as e:
    logger.error(f"MeCab 초기화 실패: {e}")
    TAGGER = None

# 불용어 (요청 반영)
STOPWORDS = {
    '이', '가', '을', '를', '은', '는', '의', '에', '로', '으로', '와', '과', '도', '만', '부터', '까지',
    '에서', '에게', '한테', '에게서', '처럼', '같이', '만큼', '보다', '처럼',
    '것', '수', '때', '곳', '지', '자', '들', '등', '및', '또한', '그리고',
    '하지만', '그러나', '따라서', '그러므로', '또는', '혹은',
    '조례', '규칙', '법률', '시행', '공포', '일자', '번호', '부처', '소관',
    '목적', '정의', '적용', '범위', '책무', '사업자', '시장', '시의', '시가',
    '다음', '각호', '항목', '사항', '경우', '때에는', '이하', '이상', '이내',
    '또는', '및', '그', '밖에', '위하여', '따라', '의하여', '관하여',
    '용인', '개정', '전문', '서식', '별지'
}


def parse_filename_to_mst_id(filename: str) -> Optional[str]:
    name_without_ext = os.path.splitext(filename)[0]
    m = __import__('re').search(r'_(\d+)$', name_without_ext)
    if not m:
        return None
    return f"MST-{m.group(1)}"


def extract_metadata(text: str) -> Dict:
    lines = text.split('\n')
    metadata: Dict[str, Optional[str]] = {
        "city": "",
        "lawTitle": "",
        "department": "",
        "promulgation_date": "",
        "promulgation_number": "",
        "effective_date": "",
    }
    for line in lines:
        s = line.strip()
        if not s:
            continue
        if ('조례' in s or '규칙' in s) and not metadata['lawTitle']:
            if '용인시' in s:
                metadata['city'] = '용인시'
            elif '수원시' in s:
                metadata['city'] = '수원시'
            elif '성남시' in s:
                metadata['city'] = '성남시'
            metadata['lawTitle'] = s
        if '소관부처' in s and not metadata['department']:
            if ':' in s:
                metadata['department'] = s.split(':', 1)[1].strip()
    # 공포/시행 정보
    for line in lines:
        s = line.strip()
        if not s:
            continue
        if '공포일자' in s or '공포번호' in s or '시행일자' in s:
            if '|' in s:
                parts = [p.strip() for p in s.split('|')]
                for part in parts:
                    if '공포일자' in part and ':' in part:
                        metadata['promulgation_date'] = part.split(':', 1)[1].strip()
                    if '공포번호' in part and ':' in part:
                        metadata['promulgation_number'] = part.split(':', 1)[1].strip()
                    if '시행일자' in part and ':' in part:
                        metadata['effective_date'] = part.split(':', 1)[1].strip()
            else:
                if '공포일자' in s and ':' in s:
                    metadata['promulgation_date'] = s.split(':', 1)[1].strip()
                if '공포번호' in s and ':' in s:
                    metadata['promulgation_number'] = s.split(':', 1)[1].strip()
                if '시행일자' in s and ':' in s:
                    metadata['effective_date'] = s.split(':', 1)[1].strip()
    return metadata


def chunk_by_articles(text: str) -> List[str]:
    import re
    pattern = r'제\d+조\s*\([^)]+\)'
    matches = list(re.finditer(pattern, text))
    if not matches:
        return []
    chunks: List[str] = []
    for i, m in enumerate(matches):
        start = m.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        c = text[start:end].strip()
        if c:
            chunks.append(c)
    return chunks


def extract_article_info(chunk_text: str) -> Dict:
    import re
    m = re.search(r'제(\d+)조(?:의(\d+))?\s*\(([^)]+)\)', chunk_text)
    if m:
        return {
            "articleNumber": int(m.group(1)),
            "articleSubNumber": int(m.group(2)) if m.group(2) else None,
            "articleTitle": m.group(3)
        }
    return {"articleNumber": 0, "articleSubNumber": None, "articleTitle": "기타"}


def extract_keywords(text: str) -> List[str]:
    try:
        if TAGGER is None:
            raise RuntimeError("MeCab not initialized")
        parsed = TAGGER.parse(text)
        words: List[str] = []
        for line in parsed.split('\n'):
            if line == 'EOS' or not line:
                continue
            if '\t' not in line:
                continue
            w, pos = line.split('\t', 1)
            if any(p in pos for p in ['NNG', 'NNP', 'NNBC', 'NR', 'NP', 'MM', 'MAG', 'MAJ', 'IC']):
                if len(w) >= 2 and w not in STOPWORDS:
                    words.append(w)
        # 중복 제거 + 빈도 기반 정렬
        freq: Dict[str, int] = {}
        for w in words:
            freq[w] = freq.get(w, 0) + 1
        uniq = list(set(words))
        return sorted(uniq, key=lambda x: (freq[x], len(x)), reverse=True)
    except Exception:
        # 정규식 fallback
        import re
        kws = re.findall(r'[가-힣]{2,}', text)
        kws = [w for w in kws if w not in STOPWORDS]
        freq: Dict[str, int] = {}
        for w in kws:
            freq[w] = freq.get(w, 0) + 1
        uniq = list(set(kws))
        return sorted(uniq, key=lambda x: (freq[x], len(x)), reverse=True)


def format_chunk(metadata: Dict, chunk_text: str) -> str:
    header = [
        f"[지자체] : {metadata.get('city', '')}",
        f"[법령제목] : {metadata.get('lawTitle', '')}",
        f"[관리부처] : {metadata.get('department', '')}",
        ""
    ]
    return "\n".join(header) + "\n" + chunk_text.strip()


def list_all_pdf_attachments(parent_page_id: str, auth: Tuple[str, str]) -> List[Dict]:
    headers = {"Accept": "application/json"}
    base = CONFLUENCE_BASE_URL.rstrip('/')
    timeout = 30

    def safe_get(url: str, desc: str, max_retries: int = 3):
        for attempt in range(1, max_retries + 1):
            try:
                r = requests.get(url, headers=headers, auth=auth, timeout=timeout)
                if r.status_code == 200:
                    return r
                logger.warning(f"{desc} 실패(status {r.status_code}) 재시도 {attempt}/{max_retries}")
            except requests.exceptions.RequestException as e:
                logger.warning(f"{desc} 예외: {e} 재시도 {attempt}/{max_retries}")
            time.sleep(min(2 ** attempt, 8))
        raise RuntimeError(f"{desc} 최종 실패: {url}")

    # 1) 자식 페이지 페이지네이션
    all_pages: List[Dict] = []
    start = 0
    limit = 200
    while True:
        url = f"{base}/wiki/rest/api/content/{parent_page_id}/child/page?start={start}&limit={limit}"
        try:
            r = safe_get(url, "하위 페이지 조회")
        except RuntimeError as e:
            logger.error(str(e))
            break
        data = r.json()
        pages = data.get("results", [])
        all_pages.extend(pages)
        if len(pages) < limit:
            break
        start += limit
        logger.info(f"페이지 수집 중... 현재 {len(all_pages)}개")

    logger.info(f"총 {len(all_pages)}개 페이지 발견")

    # 2) 각 페이지의 PDF 첨부 조회 (페이지네이션)
    pdf_files: List[Dict] = []
    for page in all_pages:
        page_id = page.get('id')
        page_title = page.get('title')
        att_start = 0
        att_limit = 50
        while True:
            att_url = f"{base}/wiki/rest/api/content/{page_id}/child/attachment?start={att_start}&limit={att_limit}"
            try:
                att_r = safe_get(att_url, f"첨부 조회(page {page_id}, start {att_start})")
            except RuntimeError as e:
                logger.error(str(e))
                break
            att_data = att_r.json()
            atts = att_data.get('results', [])
            for a in atts:
                title = a.get('title', '')
                if title.lower().endswith('.pdf'):
                    download_url = f"{base}/wiki{a['_links']['download']}"
                    pdf_files.append({
                        'page_id': page_id,
                        'page_title': page_title,
                        'title': title,
                        'download_url': download_url,
                    })
                    if len(pdf_files) >= MAX_FILES:
                        logger.info(f"최대 파일 수 {MAX_FILES} 도달")
                        return pdf_files
            if len(atts) < att_limit:
                break
            att_start += att_limit
        if len(pdf_files) % 50 == 0 and len(pdf_files) > 0:
            logger.info(f"PDF 파일 수집 중... 현재 {len(pdf_files)}개")

    logger.info(f"총 {len(pdf_files)}개 PDF 첨부 발견")
    return pdf_files


def stream_pdf_text(download_url: str, auth: Tuple[str, str]) -> Optional[str]:
    try:
        with requests.get(download_url, auth=auth, stream=True, timeout=60) as r:
            if r.status_code != 200:
                logger.error(f"PDF 접근 실패: {r.status_code}")
                return None
            with pdfplumber.open(io.BytesIO(r.content)) as pdf:
                text = []
                for p in pdf.pages:
                    t = p.extract_text() or ""
                    text.append(t)
                return "\n\n".join(text)
    except Exception as e:
        logger.error(f"PDF 텍스트 추출 실패: {e}")
        return None


def ensure_collection(client: QdrantClient, name: str, size: int = 768):
    try:
        info = client.get_collection(name)
        # 존재하면 스킵
        return
    except Exception:
        logger.info(f"컬렉션 {name} 이(가) 없어서 생성합니다.")
        client.recreate_collection(
            collection_name=name,
            vectors_config=models.VectorParams(size=size, distance=models.Distance.COSINE),
            optimizers_config=models.OptimizersConfigDiff(
                default_segment_number=2
            )
        )
        # 색인 필드 구성 (필터용)
        client.create_payload_index(name, field_name="keywords", field_schema=models.PayloadSchemaType.keyword)
        client.create_payload_index(name, field_name="city", field_schema=models.PayloadSchemaType.keyword)
        client.create_payload_index(name, field_name="lawTitle", field_schema=models.PayloadSchemaType.keyword)
        client.create_payload_index(name, field_name="articleNumber", field_schema=models.PayloadSchemaType.integer)
        client.create_payload_index(name, field_name="articleTitle", field_schema=models.PayloadSchemaType.keyword)
        client.create_payload_index(name, field_name="department", field_schema=models.PayloadSchemaType.keyword)


def main():
    # 결정적 UUID 생성을 위한 네임스페이스 (고정)
    NAMESPACE = uuid.UUID("11111111-2222-3333-4444-555555555555")

    # Qdrant
    client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
    ensure_collection(client, QDRANT_COLLECTION, 768)

    # 임베딩 모델
    model = SentenceTransformer("BM-K/KoSimCSE-roberta")

    auth = (CONFLUENCE_USERNAME, CONFLUENCE_API_TOKEN)
    pdfs = list_all_pdf_attachments(PARENT_PAGE_ID, auth)
    logger.info(f"처리 시작: 총 {len(pdfs)}개 PDF")

    batch_points: List[models.PointStruct] = []
    batch_size = 16
    total_chunks = 0

    def upsert_with_retry(points_batch):
        last_exc = None
        for attempt in range(1, 4):
            try:
                client.upsert(collection_name=QDRANT_COLLECTION, points=points_batch)
                return True
            except Exception as e:
                logger.warning(f"업서트 실패 재시도 {attempt}/3: {e}")
                last_exc = e
                time.sleep(min(2 ** attempt, 8))
        if last_exc:
            raise last_exc
        raise RuntimeError("업서트 실패(원인 미상)")

    for idx, pdf in enumerate(pdfs, 1):
        title = pdf['title']
        download_url = pdf['download_url']
        mst_id = parse_filename_to_mst_id(title)
        if not mst_id:
            logger.warning(f"MST ID 추출 실패, 건너뜀: {title}")
            continue

        text = stream_pdf_text(download_url, auth)
        if not text:
            logger.warning(f"텍스트 추출 실패, 건너뜀: {title}")
            continue

        meta = extract_metadata(text)
        chunks = chunk_by_articles(text)
        if not chunks:
            logger.warning(f"조문 미검출, 건너뜀: {title}")
            continue

        for seq, article in enumerate(chunks):
            # 조문 정보
            art = extract_article_info(article)

            # 청크 포맷
            formatted_chunk = format_chunk(meta, article)

            # 키워드(조문별, 중복 제거)
            keywords = extract_keywords(article)

            # 임베딩
            vector = model.encode(formatted_chunk).tolist()

            payload = {
                "city": meta.get("city", ""),
                "lawTitle": meta.get("lawTitle", ""),
                "keywords": keywords,
                "lawId": mst_id,
                "chunkId": f"{mst_id}_{seq}",
                "department": meta.get("department", ""),
                "promulgation_date": meta.get("promulgation_date", ""),
                "promulgation_number": meta.get("promulgation_number", ""),
                "effective_date": meta.get("effective_date", ""),
                "articleNumber": art["articleNumber"],
                "articleSubNumber": art["articleSubNumber"],
                "articleTitle": art["articleTitle"],
                "chunk": formatted_chunk,
            }

            # 청크ID 기반 결정적 UUID (재시작 시 중복 없이 덮어쓰기)
            point_id = str(uuid.uuid5(NAMESPACE, payload["chunkId"]))

            point = models.PointStruct(
                id=point_id,
                vector=vector,
                payload=payload
            )
            batch_points.append(point)
            total_chunks += 1

            if len(batch_points) >= batch_size:
                upsert_with_retry(batch_points)
                logger.info(f"업로드: {len(batch_points)} 청크 (누적 {total_chunks})")
                batch_points = []

        if idx % 10 == 0:
            logger.info(f"진행 상황: {idx}/{len(pdfs)} PDF 처리")

    if batch_points:
        upsert_with_retry(batch_points)
        logger.info(f"업로드: {len(batch_points)} 청크 (누적 {total_chunks})")

    logger.info(f"완료! 총 색인 청크 수: {total_chunks}")


if __name__ == "__main__":
    main()
