#!/usr/bin/env python3
"""
보안 강화된 Qdrant 테스트 스크립트
"""
import sys
import logging
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.services.secure_qdrant_client import get_cloud_client, get_local_client
from app.core.secure_config import is_config_valid

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_secure_connection():
    """보안 강화된 연결 테스트"""
    
    print("=" * 60)
    print("🔐 보안 강화된 Qdrant 연결 테스트")
    print("=" * 60)
    
    # 1. 설정 유효성 확인
    logger.info("🔍 설정 유효성 확인 중...")
    if not is_config_valid():
        logger.error("❌ 설정이 유효하지 않습니다!")
        return False
    
    logger.info("✅ 설정 유효성 확인 완료")
    
    # 2. 클라우드 연결 정보 확인 (마스킹된 버전)
    logger.info("\n☁️ 클라우드 연결 정보:")
    cloud_client = get_cloud_client()
    cloud_info = cloud_client.get_connection_info()
    
    for key, value in cloud_info.items():
        logger.info(f"  {key}: {value}")
    
    # 3. 클라우드 연결 테스트
    logger.info("\n🚀 클라우드 연결 테스트 중...")
    cloud_result = cloud_client.get_collections()
    
    if cloud_result["success"]:
        logger.info(f"✅ 클라우드 연결 성공! 컬렉션 수: {cloud_result['count']}")
    else:
        logger.error(f"❌ 클라우드 연결 실패: {cloud_result['error']}")
        return False
    
    # 4. 로컬 연결 테스트
    logger.info("\n🏠 로컬 연결 테스트 중...")
    local_client = get_local_client()
    local_result = local_client.get_collections()
    
    if local_result["success"]:
        logger.info(f"✅ 로컬 연결 성공! 컬렉션 수: {local_result['count']}")
    else:
        logger.warning(f"⚠️ 로컬 연결 실패: {local_result['error']}")
    
    # 5. 보안 테스트 (API 키 노출 방지)
    logger.info("\n🔒 보안 테스트 중...")
    
    # API 키가 로그에 노출되지 않는지 확인
    test_logs = []
    class TestHandler(logging.Handler):
        def emit(self, record):
            test_logs.append(self.format(record))
    
    test_handler = TestHandler()
    logger.addHandler(test_handler)
    
    # 클라이언트 초기화 (로그 생성)
    cloud_client.client
    local_client.client
    
    # API 키가 로그에 노출되었는지 확인
    api_key_exposed = any("eyJhbGciOiJIUzI1NiIs" in log for log in test_logs)
    
    if api_key_exposed:
        logger.error("❌ API 키가 로그에 노출되었습니다!")
        return False
    else:
        logger.info("✅ API 키 노출 방지 확인 완료")
    
    logger.removeHandler(test_handler)
    
    logger.info("\n🎉 모든 보안 테스트 통과!")
    return True

if __name__ == "__main__":
    success = test_secure_connection()
    
    if success:
        print("\n✅ 보안 강화된 Qdrant 연결 테스트 완료!")
        sys.exit(0)
    else:
        print("\n❌ 보안 테스트 실패!")
        sys.exit(1)




