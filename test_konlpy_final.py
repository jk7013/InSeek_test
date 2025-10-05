import os
import sys

# JVM 경로 설정
java_home = r"C:\Program Files\ojdkbuild\java-1.8.0-openjdk-1.8.0.332-1"
os.environ['JAVA_HOME'] = java_home

# JVM DLL 경로 설정
jvm_path = os.path.join(java_home, "jre", "bin", "server", "jvm.dll")
if os.path.exists(jvm_path):
    os.environ['JPYPE_JVM_PATH'] = jvm_path

print(f"JAVA_HOME: {os.environ.get('JAVA_HOME')}")
print(f"JVM Path: {jvm_path}")
print(f"JVM exists: {os.path.exists(jvm_path)}")

try:
    # JPype 먼저 초기화
    import jpype
    print(f"JPype 버전: {jpype.__version__}")
    
    if not jpype.isJVMStarted():
        print("JVM 시작 중...")
        jpype.startJVM(jvm_path)
        print("JVM 시작 성공!")
    else:
        print("JVM이 이미 시작됨")
    
    # KoNLPy import
    from konlpy.tag import Okt
    print("KoNLPy import 성공!")
    
    # Okt 초기화
    okt = Okt()
    print("Okt 초기화 성공!")
    
    # 테스트
    test_text = "용인시 자원의 절약과 재활용 촉진에 관한 조례"
    print(f"\n테스트 텍스트: {test_text}")
    
    # 명사 추출
    nouns = okt.nouns(test_text)
    print(f"명사: {nouns}")
    
    # 형태소 분석
    morphs = okt.morphs(test_text)
    print(f"형태소: {morphs}")
    
    # 품사 태깅
    pos = okt.pos(test_text)
    print(f"품사 태깅: {pos}")
    
    print("\n✅ KoNLPy 테스트 성공!")
    
except Exception as e:
    print(f"❌ 오류 발생: {e}")
    print(f"오류 타입: {type(e)}")
    
    # JVM 상태 확인
    try:
        import jpype
        print(f"JPype JVM 시작됨: {jpype.isJVMStarted()}")
    except Exception as jpype_error:
        print(f"JPype 오류: {jpype_error}")
