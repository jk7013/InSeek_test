import os
import sys

# JVM 경로 설정
java_home = os.environ.get('JAVA_HOME')
if not java_home:
    # 일반적인 Java 설치 경로들 확인
    possible_paths = [
        r'C:\Program Files\Java\jdk1.8.0_332\bin\server\jvm.dll',
        r'C:\Program Files\Java\jre1.8.0_332\bin\server\jvm.dll',
        r'C:\Program Files\OpenJDK\jdk-8\bin\server\jvm.dll',
        r'C:\Program Files\Eclipse Adoptium\jdk-8.332.08.1-hotspot\bin\server\jvm.dll'
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            os.environ['JAVA_HOME'] = os.path.dirname(os.path.dirname(path))
            break

print(f"JAVA_HOME: {os.environ.get('JAVA_HOME')}")

try:
    from konlpy.tag import Okt
    print("KoNLPy import 성공!")
    
    # Okt 초기화 테스트
    okt = Okt()
    print("Okt 초기화 성공!")
    
    # 간단한 테스트
    test_text = "용인시 자원의 절약과 재활용 촉진에 관한 조례"
    nouns = okt.nouns(test_text)
    print(f"테스트 텍스트: {test_text}")
    print(f"추출된 명사: {nouns}")
    
except Exception as e:
    print(f"오류 발생: {e}")
    print(f"오류 타입: {type(e)}")
    
    # JVM 경로 수동 설정 시도
    try:
        import jpype
        print(f"JPype 버전: {jpype.__version__}")
        print(f"JVM 시작됨: {jpype.isJVMStarted()}")
    except Exception as jpype_error:
        print(f"JPype 오류: {jpype_error}")




