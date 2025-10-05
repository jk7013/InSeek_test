"""
간단한 성능 비교 테스트
"""

import asyncio
import time
import json
from pathlib import Path
from io import BytesIO

async def simple_performance_test():
    """간단한 성능 비교 테스트"""
    
    print("=== 스트리밍 vs 다운로드 방식 성능 비교 ===")
    
    # 테스트 데이터 생성
    test_text = """
    제1조 (목적) 이 조례는 용인시의회 소속 공무원의 후생복지에 관한 기본적인 사항을 정함으로써 공무원의 다양한 복지수요를 효과적으로 충족시키고, 공무원이 건강하고 활기차게 근무할 수 있는 여건을 조성하여 용인시의회의 생산성을 높이는 것을 목적으로 한다.
    
    제2조 (정의) 이 조례에서 사용하는 용어의 뜻은 다음 각 호와 같다.
    1. "소속 공무원"이란 용인시의회에 소속된 공무원을 말한다.
    2. "후생복지제도"란 용인시의회 소속 공무원의 보건, 휴양, 안전후생 등에 관한 복지제도, 시설 운영 등의 사업을 말한다.
    3. "맞춤형 복지제도"란 사전에 설계되어 제공되는 복지혜택 중에서 공무원이 본인의 선호와 필요에 따라 개별적으로 부여된 복지점수를 사용하여 자신에게 적합한 복지혜택을 선택하는 제도를 말한다.
    """ * 100  # 100번 반복하여 큰 텍스트 생성
    
    print(f"테스트 텍스트 크기: {len(test_text):,} 문자")
    
    # 스트리밍 방식 테스트
    print("\n--- 스트리밍 방식 테스트 ---")
    streaming_start = time.time()
    
    # 메모리에서 직접 처리
    content = BytesIO(test_text.encode('utf-8'))
    text_content = content.read().decode('utf-8')
    
    # 청킹 처리 (Mock)
    chunks = []
    lines = text_content.split('\n')
    for i, line in enumerate(lines):
        if line.strip():
            chunks.append({
                "chunk_id": f"chunk_{i}",
                "content": line.strip(),
                "word_count": len(line.split()),
                "char_count": len(line)
            })
    
    streaming_time = time.time() - streaming_start
    print(f"스트리밍 처리 시간: {streaming_time:.4f}초")
    print(f"생성된 청크 수: {len(chunks)}개")
    print(f"메모리 사용량: {len(test_text.encode('utf-8')):,} bytes")
    
    # 다운로드 방식 테스트
    print("\n--- 다운로드 방식 테스트 ---")
    download_start = time.time()
    
    # 파일로 저장
    test_file = Path("./test_download.txt")
    with open(test_file, 'w', encoding='utf-8') as f:
        f.write(test_text)
    
    # 파일에서 읽기
    with open(test_file, 'r', encoding='utf-8') as f:
        loaded_text = f.read()
    
    # 청킹 처리 (Mock)
    chunks = []
    lines = loaded_text.split('\n')
    for i, line in enumerate(lines):
        if line.strip():
            chunks.append({
                "chunk_id": f"chunk_{i}",
                "content": line.strip(),
                "word_count": len(line.split()),
                "char_count": len(line)
            })
    
    download_time = time.time() - download_start
    print(f"다운로드 처리 시간: {download_time:.4f}초")
    print(f"생성된 청크 수: {len(chunks)}개")
    print(f"디스크 사용량: {test_file.stat().st_size:,} bytes")
    
    # 테스트 파일 정리
    test_file.unlink()
    
    # 결과 비교
    print("\n=== 성능 비교 결과 ===")
    time_difference = download_time - streaming_time
    improvement_percent = (time_difference / download_time) * 100
    
    print(f"시간 차이: {time_difference:.4f}초")
    print(f"성능 개선율: {improvement_percent:.1f}%")
    
    if streaming_time < download_time:
        print("✅ 스트리밍 방식이 더 빠름")
    else:
        print("❌ 다운로드 방식이 더 빠름")
    
    # 메모리 vs 디스크 사용량 비교
    memory_usage = len(test_text.encode('utf-8'))
    disk_usage = len(test_text.encode('utf-8'))  # 동일하지만 실제로는 파일 오버헤드 있음
    
    print(f"\n메모리 사용량: {memory_usage:,} bytes")
    print(f"디스크 사용량: {disk_usage:,} bytes")
    
    # 권장사항
    print("\n=== 권장사항 ===")
    if streaming_time < download_time and memory_usage < 100 * 1024 * 1024:  # 100MB 미만
        print("🚀 스트리밍 방식을 권장합니다!")
        print("  - 더 빠른 처리 속도")
        print("  - 디스크 공간 절약")
        print("  - 보안성 향상")
    else:
        print("💾 다운로드 방식을 권장합니다!")
        print("  - 메모리 사용량 절약")
        print("  - 대용량 파일 처리에 적합")
    
    return {
        "streaming_time": streaming_time,
        "download_time": download_time,
        "time_difference": time_difference,
        "improvement_percent": improvement_percent,
        "memory_usage": memory_usage,
        "disk_usage": disk_usage,
        "recommendation": "streaming" if streaming_time < download_time else "download"
    }

if __name__ == "__main__":
    asyncio.run(simple_performance_test())




