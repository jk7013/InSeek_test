"""
통합 문서 청킹 시스템

다양한 문서 유형과 파일 형식을 처리할 수 있는 통합 청킹 시스템입니다.
"""

import re
import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional, Union
from dataclasses import dataclass
from enum import Enum


class DocumentType(str, Enum):
    """문서 유형 열거형"""
    LEGAL_ORDINANCE = "legal_ordinance"  # 조례
    IMPLEMENTATION_RULES = "implementation_rules"  # 시행규칙
    REGULATION = "regulation"  # 규칙
    NOTICE = "notice"  # 공고
    MANUAL = "manual"  # 매뉴얼
    REPORT = "report"  # 보고서
    OTHER = "other"  # 기타


class ChunkingMethod(str, Enum):
    """청킹 방법 열거형"""
    ARTICLE_BASED = "article_based"  # 조/조항 단위
    PARAGRAPH_BASED = "paragraph_based"  # 항 단위
    SENTENCE_BASED = "sentence_based"  # 문장 단위
    FIXED_SIZE = "fixed_size"  # 고정 크기
    SEMANTIC = "semantic"  # 의미 단위


@dataclass
class ChunkInfo:
    """청크 정보 클래스"""
    chunk_id: str
    document_id: str
    document_type: DocumentType
    article_number: Optional[str]
    title: str
    content: str
    word_count: int
    char_count: int
    chunking_method: ChunkingMethod
    metadata: Dict[str, Any]


class UnifiedDocumentChunker:
    """통합 문서 청킹 클래스"""
    
    def __init__(self):
        """청킹기 초기화"""
        self.logger = logging.getLogger(__name__)
        
        # 다양한 문서 패턴 정의
        self.patterns = {
            DocumentType.LEGAL_ORDINANCE: {
                "article": r'제(\d+)조\s*\(([^)]+)\)',
                "paragraph": r'①|②|③|④|⑤|⑥|⑦|⑧|⑨|⑩'
            },
            DocumentType.IMPLEMENTATION_RULES: {
                "article": r'제(\d+)조\s*\(([^)]+)\)',
                "paragraph": r'①|②|③|④|⑤|⑥|⑦|⑧|⑨|⑩'
            },
            DocumentType.REGULATION: {
                "article": r'제(\d+)조\s*\(([^)]+)\)',
                "paragraph": r'①|②|③|④|⑤|⑥|⑦|⑧|⑨|⑩'
            },
            DocumentType.NOTICE: {
                "section": r'(\d+)\.\s*([^\n]+)',
                "paragraph": r'[가-힣]+\)'
            },
            DocumentType.MANUAL: {
                "section": r'(\d+\.\d*)\s*([^\n]+)',
                "subsection": r'[가-힣]+\)'
            },
            DocumentType.REPORT: {
                "chapter": r'제(\d+)장\s*([^\n]+)',
                "section": r'(\d+)\.\s*([^\n]+)'
            }
        }
        
        # 청킹 통계
        self.stats = {
            "total_documents": 0,
            "total_chunks": 0,
            "total_words": 0,
            "total_characters": 0,
            "document_types": {},
            "chunking_methods": {}
        }
    
    def chunk_document(
        self,
        text: str,
        document_id: str,
        document_type: DocumentType,
        chunking_method: ChunkingMethod = ChunkingMethod.ARTICLE_BASED,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[ChunkInfo]:
        """
        문서를 청킹
        
        Args:
            text: 청킹할 텍스트
            document_id: 문서 ID
            document_type: 문서 유형
            chunking_method: 청킹 방법
            metadata: 추가 메타데이터
            
        Returns:
            청크 정보 리스트
        """
        self.logger.info(f"문서 청킹 시작: {document_id} ({document_type})")
        
        # 메타데이터 초기화
        if metadata is None:
            metadata = {}
        
        # 청킹 방법에 따라 처리
        if chunking_method == ChunkingMethod.ARTICLE_BASED:
            chunks = self._chunk_by_article(text, document_id, document_type, metadata)
        elif chunking_method == ChunkingMethod.PARAGRAPH_BASED:
            chunks = self._chunk_by_paragraph(text, document_id, document_type, metadata)
        elif chunking_method == ChunkingMethod.SENTENCE_BASED:
            chunks = self._chunk_by_sentence(text, document_id, document_type, metadata)
        elif chunking_method == ChunkingMethod.FIXED_SIZE:
            chunks = self._chunk_by_fixed_size(text, document_id, document_type, metadata)
        else:
            raise ValueError(f"지원하지 않는 청킹 방법: {chunking_method}")
        
        # 통계 업데이트
        self._update_stats(chunks, document_type, chunking_method)
        
        self.logger.info(f"문서 청킹 완료: {document_id} - {len(chunks)}개 청크")
        return chunks
    
    def chunk_file(
        self,
        file_path: Union[str, Path],
        document_type: DocumentType,
        chunking_method: ChunkingMethod = ChunkingMethod.ARTICLE_BASED,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[ChunkInfo]:
        """
        파일을 청킹
        
        Args:
            file_path: 파일 경로
            document_type: 문서 유형
            chunking_method: 청킹 방법
            metadata: 추가 메타데이터
            
        Returns:
            청크 정보 리스트
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"파일이 존재하지 않습니다: {file_path}")
        
        # 파일 읽기
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
        except UnicodeDecodeError:
            # 다른 인코딩으로 시도
            with open(file_path, 'r', encoding='cp949') as f:
                text = f.read()
        
        # 파일 메타데이터 추가
        if metadata is None:
            metadata = {}
        
        metadata.update({
            "file_name": file_path.name,
            "file_size": file_path.stat().st_size,
            "file_extension": file_path.suffix
        })
        
        return self.chunk_document(
            text=text,
            document_id=file_path.stem,
            document_type=document_type,
            chunking_method=chunking_method,
            metadata=metadata
        )
    
    def chunk_directory(
        self,
        directory_path: Union[str, Path],
        document_type: DocumentType,
        chunking_method: ChunkingMethod = ChunkingMethod.ARTICLE_BASED,
        file_patterns: Optional[List[str]] = None
    ) -> List[ChunkInfo]:
        """
        디렉토리 내 모든 파일을 청킹
        
        Args:
            directory_path: 디렉토리 경로
            document_type: 문서 유형
            chunking_method: 청킹 방법
            file_patterns: 파일 패턴 리스트
            
        Returns:
            청크 정보 리스트
        """
        directory_path = Path(directory_path)
        
        if not directory_path.exists():
            raise FileNotFoundError(f"디렉토리가 존재하지 않습니다: {directory_path}")
        
        all_chunks = []
        
        # 파일 패턴 설정
        if file_patterns is None:
            file_patterns = ["*.txt", "*.md", "*.json"]
        
        # 파일 수집
        files = []
        for pattern in file_patterns:
            files.extend(directory_path.rglob(pattern))
        
        # 각 파일 청킹
        for file_path in files:
            try:
                chunks = self.chunk_file(
                    file_path=file_path,
                    document_type=document_type,
                    chunking_method=chunking_method
                )
                all_chunks.extend(chunks)
            except Exception as e:
                self.logger.error(f"파일 청킹 실패: {file_path} - {str(e)}")
                continue
        
        return all_chunks
    
    def _chunk_by_article(
        self,
        text: str,
        document_id: str,
        document_type: DocumentType,
        metadata: Dict[str, Any]
    ) -> List[ChunkInfo]:
        """조/조항 단위 청킹"""
        chunks = []
        
        # 문서 유형에 따른 패턴 선택
        if document_type in self.patterns:
            article_pattern = self.patterns[document_type]["article"]
        else:
            # 기본 패턴
            article_pattern = r'제(\d+)조\s*\(([^)]+)\)'
        
        # 조/조항 찾기
        article_matches = list(re.finditer(article_pattern, text))
        
        for i, match in enumerate(article_matches):
            article_num = match.group(1)
            title = match.group(2)
            
            # 현재 조/조항의 시작 위치
            start_pos = match.start()
            
            # 다음 조/조항의 시작 위치
            if i + 1 < len(article_matches):
                end_pos = article_matches[i + 1].start()
            else:
                end_pos = len(text)
            
            # 내용 추출
            content = text[start_pos:end_pos]
            content = re.sub(r'제\d+조\s*\([^)]+\)\s*', '', content)
            content = self._clean_content(content)
            
            if content.strip():
                chunk = ChunkInfo(
                    chunk_id=f"{document_id}_chunk_{i+1:03d}",
                    document_id=document_id,
                    document_type=document_type,
                    article_number=f"제{article_num}조",
                    title=title.strip(),
                    content=content.strip(),
                    word_count=len(content.split()),
                    char_count=len(content),
                    chunking_method=ChunkingMethod.ARTICLE_BASED,
                    metadata=metadata.copy()
                )
                chunks.append(chunk)
        
        return chunks
    
    def _chunk_by_paragraph(
        self,
        text: str,
        document_id: str,
        document_type: DocumentType,
        metadata: Dict[str, Any]
    ) -> List[ChunkInfo]:
        """항 단위 청킹"""
        chunks = []
        
        # 먼저 조/조항 단위로 분리
        article_chunks = self._chunk_by_article(text, document_id, document_type, metadata)
        
        for article_chunk in article_chunks:
            # 항 단위로 분리
            if document_type in self.patterns:
                paragraph_pattern = self.patterns[document_type]["paragraph"]
            else:
                paragraph_pattern = r'①|②|③|④|⑤|⑥|⑦|⑧|⑨|⑩'
            
            paragraphs = re.split(paragraph_pattern, article_chunk.content)
            
            for i, paragraph in enumerate(paragraphs):
                if not paragraph.strip():
                    continue
                
                paragraph_title = f"{article_chunk.article_number}({article_chunk.title}) - {i}항"
                
                chunk = ChunkInfo(
                    chunk_id=f"{document_id}_chunk_{article_chunk.chunk_id.split('_')[-1]}_{i:02d}",
                    document_id=document_id,
                    document_type=document_type,
                    article_number=article_chunk.article_number,
                    title=paragraph_title,
                    content=paragraph.strip(),
                    word_count=len(paragraph.split()),
                    char_count=len(paragraph),
                    chunking_method=ChunkingMethod.PARAGRAPH_BASED,
                    metadata=metadata.copy()
                )
                chunks.append(chunk)
        
        return chunks
    
    def _chunk_by_sentence(
        self,
        text: str,
        document_id: str,
        document_type: DocumentType,
        metadata: Dict[str, Any]
    ) -> List[ChunkInfo]:
        """문장 단위 청킹"""
        chunks = []
        
        # 문장 분리
        sentences = re.split(r'[.!?]+', text)
        
        for i, sentence in enumerate(sentences):
            sentence = sentence.strip()
            if not sentence:
                continue
            
            chunk = ChunkInfo(
                chunk_id=f"{document_id}_sentence_{i+1:03d}",
                document_id=document_id,
                document_type=document_type,
                article_number=None,
                title=f"문장 {i+1}",
                content=sentence,
                word_count=len(sentence.split()),
                char_count=len(sentence),
                chunking_method=ChunkingMethod.SENTENCE_BASED,
                metadata=metadata.copy()
            )
            chunks.append(chunk)
        
        return chunks
    
    def _chunk_by_fixed_size(
        self,
        text: str,
        document_id: str,
        document_type: DocumentType,
        metadata: Dict[str, Any],
        chunk_size: int = 500
    ) -> List[ChunkInfo]:
        """고정 크기 청킹"""
        chunks = []
        
        # 텍스트를 고정 크기로 분할
        words = text.split()
        
        for i in range(0, len(words), chunk_size):
            chunk_words = words[i:i + chunk_size]
            chunk_text = ' '.join(chunk_words)
            
            chunk = ChunkInfo(
                chunk_id=f"{document_id}_fixed_{i//chunk_size + 1:03d}",
                document_id=document_id,
                document_type=document_type,
                article_number=None,
                title=f"청크 {i//chunk_size + 1}",
                content=chunk_text,
                word_count=len(chunk_words),
                char_count=len(chunk_text),
                chunking_method=ChunkingMethod.FIXED_SIZE,
                metadata=metadata.copy()
            )
            chunks.append(chunk)
        
        return chunks
    
    def _clean_content(self, content: str) -> str:
        """내용 정리"""
        # 연속된 공백 제거
        content = re.sub(r'\s+', ' ', content)
        
        # 줄바꿈 정리
        content = re.sub(r'\n+', '\n', content)
        
        # 앞뒤 공백 제거
        content = content.strip()
        
        return content
    
    def _update_stats(
        self,
        chunks: List[ChunkInfo],
        document_type: DocumentType,
        chunking_method: ChunkingMethod
    ):
        """통계 업데이트"""
        self.stats["total_chunks"] += len(chunks)
        self.stats["total_words"] += sum(chunk.word_count for chunk in chunks)
        self.stats["total_characters"] += sum(chunk.char_count for chunk in chunks)
        
        # 문서 유형별 통계
        if document_type not in self.stats["document_types"]:
            self.stats["document_types"][document_type] = 0
        self.stats["document_types"][document_type] += 1
        
        # 청킹 방법별 통계
        if chunking_method not in self.stats["chunking_methods"]:
            self.stats["chunking_methods"][chunking_method] = 0
        self.stats["chunking_methods"][chunking_method] += 1
    
    def save_chunks_to_json(
        self,
        chunks: List[ChunkInfo],
        output_file: Union[str, Path],
        include_metadata: bool = True
    ):
        """청크를 JSON 파일로 저장"""
        output_file = Path(output_file)
        
        # JSON 데이터 구성
        json_data = {
            "chunking_info": {
                "total_chunks": len(chunks),
                "total_words": sum(chunk.word_count for chunk in chunks),
                "total_characters": sum(chunk.char_count for chunk in chunks),
                "document_types": list(set(chunk.document_type for chunk in chunks)),
                "chunking_methods": list(set(chunk.chunking_method for chunk in chunks))
            },
            "chunks": []
        }
        
        for chunk in chunks:
            chunk_data = {
                "chunk_id": chunk.chunk_id,
                "document_id": chunk.document_id,
                "document_type": chunk.document_type,
                "article_number": chunk.article_number,
                "title": chunk.title,
                "content": chunk.content,
                "word_count": chunk.word_count,
                "char_count": chunk.char_count,
                "chunking_method": chunk.chunking_method
            }
            
            if include_metadata:
                chunk_data["metadata"] = chunk.metadata
            
            json_data["chunks"].append(chunk_data)
        
        # JSON 파일 저장
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)
        
        self.logger.info(f"청크 저장 완료: {output_file}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """통계 정보 반환"""
        return self.stats.copy()
    
    def reset_statistics(self):
        """통계 초기화"""
        self.stats = {
            "total_documents": 0,
            "total_chunks": 0,
            "total_words": 0,
            "total_characters": 0,
            "document_types": {},
            "chunking_methods": {}
        }


def main():
    """메인 실행 함수"""
    # 로깅 설정
    logging.basicConfig(level=logging.INFO)
    
    # 통합 청킹기 생성
    chunker = UnifiedDocumentChunker()
    
    print("=== 통합 문서 청킹 시스템 ===")
    print()
    
    # 1. 용인시의회 조례 청킹
    print("1. 용인시의회 조례 청킹:")
    print("-" * 50)
    
    legal_text = """용인시의회 공무원 후생복지에 관한 조례
공포일자: 20220106 | 공포번호: 2263
시행일자: 20220113
소관부처: 의정담당관
제1조 (목적)
제1조(목적) 이 조례는 「지방공무원법」 제77조에 따라 용인시의회 소속 공무원의 후생복지에 관한
기본적인 사항을 정함으로써 공무원의 다양한 복지수요를 효과적으로 충족시키고, 공무원이
건강하고 활기차게 근무할 수 있는 여건을 조성하여 용인시의회의 생산성을 높이는 것을 목적으로
한다.
제2조 (정의)
제2조(정의) 이 조례에서 사용하는 용어의 뜻은 다음 각 호와 같다. 1. "소속 공무원"이란
용인시의회에 소속된 공무원을 말한다. 2. "후생복지제도"란 용인시의회 소속 공무원의 보건, 휴양,
안전후생 등에 관한 복지제도, 시설 운영 등의 사업을 말한다. 3. "맞춤형 복지제도"란 사전에
설계되어 제공되는 복지혜택 중에서 공무원이 본인의 선호와 필요에 따라 개별적으로 부여된
복지점수를 사용하여 자신에게 적합한 복지혜택을 선택하는 제도를 말한다."""
    
    legal_chunks = chunker.chunk_document(
        text=legal_text,
        document_id="yongin_ordinance",
        document_type=DocumentType.LEGAL_ORDINANCE,
        chunking_method=ChunkingMethod.ARTICLE_BASED,
        metadata={"source": "용인시의회", "year": "2022"}
    )
    
    print(f"용인시 조례: {len(legal_chunks)}개 청크 생성")
    
    # 2. 성남시 시행규칙 청킹
    print("\n2. 성남시 시행규칙 청킹:")
    print("-" * 50)
    
    rules_text = """성남시 평생교육 조례 시행규칙
[시행 2023. 7. 24.] [경기도성남시규칙 제2026호, 2023. 7. 24., 일부개정]
경기도 성남시(미래교육과), 031-729-3082
제1조(목적) 이 규칙은 「성남시 평생교육 조례」의 시행에 관하여 필요한 사항을 규정함을 목적으로 한다.
제2조(명칭 및 위치) 평생학습관의 명칭 및 위치는 별표 1과 같다.
제3조(이용대상자 범위) 평생학습관에서 운영하는 강좌와 평생학습관의 시설(이하 "시설"이라 한다)을 이용할
수 있는 대상자의 범위는 다음 각 호의 순서에 따른다.
1. 성남시에 거주하는 사람
2. 인접 시·군에 거주하는 사람
3. 그 밖에 이용의 필요성이 인정되는 사람<일부개정 2016.5.2.>"""
    
    rules_chunks = chunker.chunk_document(
        text=rules_text,
        document_id="seongnam_rules",
        document_type=DocumentType.IMPLEMENTATION_RULES,
        chunking_method=ChunkingMethod.ARTICLE_BASED,
        metadata={"source": "성남시", "year": "2023"}
    )
    
    print(f"성남시 시행규칙: {len(rules_chunks)}개 청크 생성")
    
    # 3. 통합 청크 저장
    print("\n3. 통합 청크 저장:")
    print("-" * 50)
    
    all_chunks = legal_chunks + rules_chunks
    
    # JSON 파일로 저장
    chunker.save_chunks_to_json(
        chunks=all_chunks,
        output_file="unified_document_chunks.json",
        include_metadata=True
    )
    
    # 4. 통계 출력
    print("\n4. 청킹 통계:")
    print("-" * 50)
    
    stats = chunker.get_statistics()
    print(f"총 청크 수: {stats['total_chunks']}")
    print(f"총 단어 수: {stats['total_words']}")
    print(f"총 문자 수: {stats['total_characters']}")
    print(f"문서 유형별: {stats['document_types']}")
    print(f"청킹 방법별: {stats['chunking_methods']}")
    
    # 5. 벡터화용 데이터 생성
    print("\n5. 벡터화용 데이터 생성:")
    print("-" * 50)
    
    vector_data = []
    for chunk in all_chunks:
        vector_data.append({
            "id": chunk.chunk_id,
            "text": f"{chunk.article_number} {chunk.title}: {chunk.content}",
            "vector": [0.1, 0.2, 0.3],  # 실제로는 임베딩 모델로 생성
            "payload": {
                "document_id": chunk.document_id,
                "document_type": chunk.document_type,
                "article_number": chunk.article_number,
                "title": chunk.title,
                "word_count": chunk.word_count,
                "char_count": chunk.char_count,
                "chunking_method": chunk.chunking_method,
                "metadata": chunk.metadata
            }
        })
    
    print(f"벡터화용 데이터 {len(vector_data)}개 생성 완료")
    
    # 벡터 데이터 저장
    with open("vector_data.json", "w", encoding="utf-8") as f:
        json.dump(vector_data, f, ensure_ascii=False, indent=2)
    
    print("벡터 데이터 저장 완료: vector_data.json")
    
    print("\n=== 통합 청킹 시스템 완료! ===")
    print("이제 다양한 문서 유형을 통합적으로 처리할 수 있습니다.")


if __name__ == "__main__":
    main()
