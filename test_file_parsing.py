import re
import os

def parse_filename_to_mst_id(filename):
    """파일명에서 MST ID 추출"""
    # 파일명에서 확장자 제거
    name_without_ext = os.path.splitext(filename)[0]
    
    # 마지막 언더스코어(_) 뒤의 숫자 추출
    match = re.search(r'_(\d+)$', name_without_ext)
    if match:
        number = match.group(1)
        return f"MST-{number}"
    return None

def generate_chunk_ids(mst_id, chunk_count):
    """청크 ID 생성"""
    return [f"{mst_id}_{i}" for i in range(chunk_count)]

# 테스트
test_filename = "용인시효행 장려 및 지원에 관한 조례_1347810.pdf"
mst_id = parse_filename_to_mst_id(test_filename)
print(f"파일명: {test_filename}")
print(f"MST ID: {mst_id}")

if mst_id:
    chunk_ids = generate_chunk_ids(mst_id, 3)
    print(f"청크 IDs: {chunk_ids}")
