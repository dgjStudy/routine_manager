"""
app.py (Legacy Wrapper)
신규 모듈화 구조 적용으로 메인 실행 진입점이 main.py로 이동되었습니다.
기존 실행 명령어(python app.py)와의 하위 호환성을 위해 main()을 호출합니다.
"""
from main import main

if __name__ == "__main__":
    main()
