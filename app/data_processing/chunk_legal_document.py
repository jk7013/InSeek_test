"""
법령 문서 조단위 청킹 스크립트

용인시의회 공무원 후생복지 조례를 조단위로 청킹합니다.
"""

import re
from typing import List, Dict, Any
from dataclasses import dataclass


@dataclass
class ChunkInfo:
    """청크 정보 클래스"""
    article_number: str
    title: str
    content: str
    start_position: int
    end_position: int
    word_count: int
    char_count: int


class LegalDocumentChunker:
    """법령 문서 청킹 클래스"""
    
    def __init__(self):
        """청킹기 초기화"""
        self.article_pattern = r'제(\d+)조\s*\(([^)]+)\)'
        self.content_pattern = r'제(\d+)조\s*\(([^)]+)\)\s*(.*?)(?=제\d+조|$)'
        
    def chunk_by_article(self, text: str) -> List[ChunkInfo]:
        """
        조단위로 문서를 청킹
        
        Args:
            text: 청킹할 텍스트
            
        Returns:
            청크 정보 리스트
        """
        chunks = []
        
        # 조 단위로 분리
        articles = re.findall(self.content_pattern, text, re.DOTALL)
        
        for i, (article_num, title, content) in enumerate(articles):
            # 내용 정리
            cleaned_content = self._clean_content(content)
            
            # 위치 정보 계산
            start_pos = text.find(f"제{article_num}조")
            end_pos = start_pos + len(f"제{article_num}조({title}){content}")
            
            # 청크 정보 생성
            chunk = ChunkInfo(
                article_number=f"제{article_num}조",
                title=title.strip(),
                content=cleaned_content.strip(),
                start_position=start_pos,
                end_position=end_pos,
                word_count=len(cleaned_content.split()),
                char_count=len(cleaned_content)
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
    
    def chunk_by_paragraph(self, text: str) -> List[ChunkInfo]:
        """
        항단위로 문서를 청킹 (더 세분화)
        
        Args:
            text: 청킹할 텍스트
            
        Returns:
            청크 정보 리스트
        """
        chunks = []
        
        # 조 단위로 먼저 분리
        articles = re.findall(self.content_pattern, text, re.DOTALL)
        
        for article_num, title, content in articles:
            # 항 단위로 분리
            paragraphs = re.split(r'①|②|③|④|⑤|⑥|⑦|⑧|⑨|⑩', content)
            
            for i, paragraph in enumerate(paragraphs):
                if not paragraph.strip():
                    continue
                
                # 항 번호 추가
                if i == 0:
                    paragraph_title = f"제{article_num}조({title})"
                else:
                    paragraph_title = f"제{article_num}조({title}) - {i}항"
                
                cleaned_content = self._clean_content(paragraph)
                
                chunk = ChunkInfo(
                    article_number=f"제{article_num}조",
                    title=paragraph_title,
                    content=cleaned_content,
                    start_position=0,  # 간단화
                    end_position=len(cleaned_content),
                    word_count=len(cleaned_content.split()),
                    char_count=len(cleaned_content)
                )
                
                chunks.append(chunk)
        
        return chunks
    
    def get_chunk_statistics(self, chunks: List[ChunkInfo]) -> Dict[str, Any]:
        """청킹 통계 정보 반환"""
        if not chunks:
            return {}
        
        total_chunks = len(chunks)
        total_words = sum(chunk.word_count for chunk in chunks)
        total_chars = sum(chunk.char_count for chunk in chunks)
        
        word_counts = [chunk.word_count for chunk in chunks]
        char_counts = [chunk.char_count for chunk in chunks]
        
        return {
            "total_chunks": total_chunks,
            "total_words": total_words,
            "total_characters": total_chars,
            "average_words_per_chunk": total_words / total_chunks,
            "average_chars_per_chunk": total_chars / total_chunks,
            "min_words": min(word_counts),
            "max_words": max(word_counts),
            "min_chars": min(char_counts),
            "max_chars": max(char_counts)
        }


def main():
    """메인 실행 함수"""
    # 원본 데이터
    legal_text = """
용인시의회 공무원 후생복지에 관한 조례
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
복지점수를 사용하여 자신에게 적합한 복지혜택을 선택하는 제도를 말한다.
제3조 (적용범위)
제3조(적용범위) ① 이 조례는 용인시의회 소속 공무원(이하 "공무원"이라 한다)에 대하여
적용한다. ② 용인시의회 의장(이하 "의장"이라 한다)은 다음 각 호의 어느 하나에 해당하는 자에
대하여는 이 조례에 의한 후생복지제도의 적용을 배제 또는 제한할 수 있다. 1. 휴직 중인 공무원 2.
시보임용기간 중에 있는 공무원 3. 국외에 파견 중인 공무원 4. 재외공관에 근무 중인 공무원 ③
의장은 용인시의회에 근무 중인 자로서 공무원이 아닌 자에 대하여도 공무원에 준하여
후생복지제도를 적용할 수 있다.
제4조 (후생복지제도의 운영원칙)
제4조(후생복지제도의 운영원칙) ① 의장은 공무원의 복지수요를 충족시키기 위한 후생복지제도를
수립ㆍ운영하여야 한다. ② 의장은 공무원에 대한 후생복지제도를 설계ㆍ운영함에 있어서는 그
기관의 효율적 운영과 공무원 개개인의 복지수요가 조화와 균형을 이루도록 하여야 한다. ③
의장은 공무원의 참여를 유도하여 다양한 복지수요가 반영될 수 있도록 하여야 하고, 복지비용의
효용이 극대화되도록 하여야 하며, 공무원에게 복지혜택이 공평하게 배분되도록 노력하여야 한다.
④ 의장은 공무원의 1인당 평균 복지비 집행액이 「지방자치단체 예산편성 운영기준(행정안전부
훈령)」 별표 5에 따른 '맞춤형 복지제도 시행경비 기준액' 이내에서 운영되도록 하여야 한다.
제5조 (맞춤형 복지제도로의 통합운영)
제5조(맞춤형 복지제도로의 통합운영) 의장은 공무원에 대한 후생복지가 가능한 한 맞춤형
복지제도로 운영될 수 있도록 하여야 하고, 건강검진ㆍ단체보험 지원은 맞춤형 복지제도
시행경비로 편성ㆍ집행하여야 한다.
제6조 (맞춤형 복지제도의 항목)
제6조(맞춤형 복지제도의 항목) ① 맞춤형 복지제도에 의한 복지혜택은 다음 각 호의 항목으로
구성한다. 1. 기본항목 : 공무원이 의무적으로 선택하도록 설계ㆍ운영하는 항목 2. 자율항목 :
공무원이 자율적으로 선택할 수 있도록 운영기관별로 설계ㆍ운영되는 항목 ② 의장은 기본항목
또는 자율항목 안에서 공무원이 본인의 선호와 필요에 따라 선택할 수 있도록 구체적인 대안(이하
"선택안"이라 한다)을 마련하여 공무원에게 제시할 수 있다.
제7조 (기본항목)
제7조(기본항목) ① 기본항목은 필수기본항목과 선택기본항목으로 구분한다. ② 필수기본항목은
공무원조직의 안정성을 위하여 전체 공무원이 의무적으로 선택하여야 하는 복지혜택으로서
생명보험ㆍ상해보장보험 등으로 구성한다. ③ 선택기본항목은 의장이 정책적 필요에 따라
설정하는 복지혜택으로서 공무원으로 하여금 의무적으로 선택하게 하거나 일정요건에 해당하는
경우 자동적으로 적용받게 되는 것으로 구성한다. ④ 의장은 공무원이 지정한 기간 내에 기본항목
및 이에 따른 선택안을 선택하지 아니하는 때에는 최저수준에 해당하는 선택안을 선택한 것으로
보아 처리할 수 있다.
제8조 (자율항목)
제8조(자율항목) 자율항목은 의장이 공무원의 복지수요를 감안하여 정하는 복지혜택으로서
건강관리ㆍ자기계발ㆍ여가활용ㆍ가정친화 등에 관한 항목으로 구성한다.
제9조 (복지점수의 사용한도)
제9조(복지점수의 사용한도) 의장은 필요한 경우 복지항목 별로 복지점수의 사용한도를 설정할 수
있으며, 복지점수에 상당하는 금액의 범위에서 소요비용의 일부를 지원하는 방법으로 맞춤형
복지제도를 운영할 수 있다.
제10조 (복지점수의 부여기준)
제10조(복지점수의 부여기준) ① 의장은 그 기관 후생복지제도에 의한 수혜규모를 파악하여 이를
점수화하여야 하며, 이를 기초로 복지점수를 산출하여 공무원에게 공평하게 부여하여야 한다. ②
복지점수는 다음 각 호의 점수로 구성한다. 1. 기본복지점수 : 운영기관별로 공무원 등에게
일률적으로 부여하는 복지점수 2. 변동복지점수 : 일정한 기준에 따라 공무원 등에게 차등적으로
부여되는 복지점수 ③ 기본복지점수는 기본항목 및 이에 따른 선택안을 선택하는 데에 충분한
수준으로 하여야 한다. ④ 변동복지점수는 근무연수, 가족상황, 소속 공무원의 업무성과, 징계여부
등을 고려하여 의장이 정한다.
제11조 (복지점수의 부여 및 관리)
제11조(복지점수의 부여 및 관리) ① 복지점수는 연도별로 부여한다. ② 복지점수는 당해 연도
내에 사용하여야 하며, 사용 후 남은 복지점수는 다음 연도로 이월하거나 금전으로 청구하지
못한다. ③ 연도 중에 신규채용ㆍ복직 등으로 인하여 복지점수를 새로이 부여하는 때에는 그
사유가 발생한 달의 1일을 기준으로 월단위로 계산한다. ④
전직ㆍ직위해제ㆍ면직ㆍ해임ㆍ파면ㆍ휴직ㆍ파견(휴직 또는 파견은 제3조제2항의 조례에 의하여
맞춤형 복지제도를 적용하지 아니하거나 제한하여 적용하는 경우를 말한다) 등으로 인하여 이미
사용한 복지점수를 정산하는 때에는 그 사유가 발생한 달의 말일을 기준으로 월단위로 계산한다.
⑤ 변동복지점수는 연도 중에 부양가족 수의 증가 등의 증감사유가 발생하는 때에도 이를
변경하지 아니한다.
제12조 (후생복지운영협의회)
제12조(후생복지운영협의회) ① 의장은 후생복지제도의 효율적 운영을 위하여
후생복지운영협의회(이하 "협의회"라 한다)를 둔다. ② 협의회는 후생복지제도 운영전반을
총괄하고 다음 각 호의 사항을 심의한다. 1. 맞춤형 복지제도 운영계획 및 예산에 관한 사항 2.
복지항목의 구성, 복지점수 부여기준, 복지점수의 조정 등에 관한 사항 3. 보험계약 및 건강검진
기관 선정에 관한 사항 4. 맞춤형 복지카드 운영수익의 처리에 관한 사항 5. 후생복지시설의 운영,
후생복지사업의 시행에 관한 사항 6. 기타 운영상 필요한 사항 ③ 협의회는 위원장 1명을 포함한
10명 이상 15명 이내의 위원으로 구성하되, 제4항 각 호에 따라 위촉되는 위원이 전체 위원의 40%
이상이어야 한다. ④ 협의회의 위원장은 의회사무국장이 되며, 위원은 공무원과 다음 각 호에
해당하는 사람 중에서 의장이 지정하거나 위촉하여야 한다. 다만, 각 호에 해당하는 사람 중
용인시의회의 공무원으로서 근무한 경험이 있는 사람은 위촉할 수 없다. 1. 지역 주민 2. 지역의
행정ㆍ경제ㆍ복지분야에 관하여 학식과 경험이 풍부한 자 ⑤ 협의회의 회의는 위원장 포함 위원
3분의 2 이상의 출석으로 개의하고 출석위원 과반수의 찬성으로 의결한다. ⑥ 협의회의 사무
처리를 위하여 간사 1명을 두며, 간사는 후생복지업무 담당과장이 맡는다.
제13조 (회계처리의 특례)
제13조(회계처리의 특례) 복지점수의 정산업무를 효율적으로 처리하기 위하여 필요한 때에는
용도의 확인, 증빙자료의 첨부 등의 절차를 간소화하거나 생략할 수 있다.
제14조 (전산관리시스템의 개발·운영)
제14조(전산관리시스템의 개발·운영) ① 맞춤형 복지제도의 시행에 따른 업무를 효율적으로
처리하기 위하여 전산관리시스템을 개발하여 운영할 수 있다. ② 제1항에 따른 전산관리시스템의
개발이 어려울 경우에는 전문기관에 위탁하여 운영할 수 있다.
제15조 (통합 운영)
제15조(통합 운영) 의장은 용인시장과 협의하여 공무원에 대한 후생복지제도 및 맞춤형
복지제도의 운영 등을 통합할 수 있다. 이 경우 의장은 제12조의 협의회를 별도로 운영하지 않을
수 있다.
"""
    
    # 청킹기 생성
    chunker = LegalDocumentChunker()
    
    print("=== 용인시의회 공무원 후생복지 조례 청킹 ===")
    print()
    
    # 1. 조단위 청킹
    print("1. 조단위 청킹 결과:")
    print("-" * 50)
    
    article_chunks = chunker.chunk_by_article(legal_text)
    
    for i, chunk in enumerate(article_chunks, 1):
        print(f"\n[청크 {i}] {chunk.article_number} ({chunk.title})")
        print(f"단어 수: {chunk.word_count}, 문자 수: {chunk.char_count}")
        print(f"내용: {chunk.content[:100]}...")
    
    # 통계 정보
    stats = chunker.get_chunk_statistics(article_chunks)
    print(f"\n=== 조단위 청킹 통계 ===")
    print(f"총 청크 수: {stats['total_chunks']}")
    print(f"총 단어 수: {stats['total_words']}")
    print(f"총 문자 수: {stats['total_characters']}")
    print(f"평균 단어 수/청크: {stats['average_words_per_chunk']:.1f}")
    print(f"평균 문자 수/청크: {stats['average_chars_per_chunk']:.1f}")
    print(f"최소/최대 단어 수: {stats['min_words']}/{stats['max_words']}")
    print(f"최소/최대 문자 수: {stats['min_chars']}/{stats['max_chars']}")
    
    # 2. 항단위 청킹 (더 세분화)
    print(f"\n\n2. 항단위 청킹 결과:")
    print("-" * 50)
    
    paragraph_chunks = chunker.chunk_by_paragraph(legal_text)
    
    for i, chunk in enumerate(paragraph_chunks, 1):
        print(f"\n[청크 {i}] {chunk.title}")
        print(f"단어 수: {chunk.word_count}, 문자 수: {chunk.char_count}")
        print(f"내용: {chunk.content[:80]}...")
    
    # 항단위 통계
    para_stats = chunker.get_chunk_statistics(paragraph_chunks)
    print(f"\n=== 항단위 청킹 통계 ===")
    print(f"총 청크 수: {para_stats['total_chunks']}")
    print(f"총 단어 수: {para_stats['total_words']}")
    print(f"총 문자 수: {para_stats['total_characters']}")
    print(f"평균 단어 수/청크: {para_stats['average_words_per_chunk']:.1f}")
    print(f"평균 문자 수/청크: {para_stats['average_chars_per_chunk']:.1f}")
    
    # 3. JSON 형태로 저장
    print(f"\n\n3. JSON 형태로 저장:")
    print("-" * 50)
    
    import json
    
    # 조단위 청킹 결과를 JSON으로 변환
    json_data = {
        "document_info": {
            "title": "용인시의회 공무원 후생복지에 관한 조례",
            "promulgation_date": "20220106",
            "promulgation_number": "2263",
            "effective_date": "20220113",
            "responsible_department": "의정담당관"
        },
        "chunking_method": "article_based",
        "chunks": []
    }
    
    for chunk in article_chunks:
        json_data["chunks"].append({
            "article_number": chunk.article_number,
            "title": chunk.title,
            "content": chunk.content,
            "word_count": chunk.word_count,
            "char_count": chunk.char_count,
            "start_position": chunk.start_position,
            "end_position": chunk.end_position
        })
    
    # JSON 파일로 저장
    with open("legal_document_chunks.json", "w", encoding="utf-8") as f:
        json.dump(json_data, f, ensure_ascii=False, indent=2)
    
    print("JSON 파일 저장 완료: legal_document_chunks.json")
    
    # 4. 벡터화를 위한 텍스트 추출
    print(f"\n\n4. 벡터화를 위한 텍스트 추출:")
    print("-" * 50)
    
    vector_texts = []
    for chunk in article_chunks:
        vector_texts.append({
            "id": chunk.article_number,
            "text": f"{chunk.article_number} {chunk.title}: {chunk.content}",
            "metadata": {
                "article_number": chunk.article_number,
                "title": chunk.title,
                "word_count": chunk.word_count,
                "char_count": chunk.char_count
            }
        })
    
    print(f"벡터화용 텍스트 {len(vector_texts)}개 생성 완료")
    for i, vt in enumerate(vector_texts[:3]):  # 처음 3개만 출력
        print(f"\n[벡터 {i+1}] {vt['id']}")
        print(f"텍스트: {vt['text'][:100]}...")
        print(f"메타데이터: {vt['metadata']}")


if __name__ == "__main__":
    main()
