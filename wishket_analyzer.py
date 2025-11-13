import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import json

def analyze_wishket_structure():
    """
    위시켓 페이지 구조를 분석하는 함수
    """
    url = "https://www.wishket.com/project/"
    
    print("=" * 60)
    print("위시켓 페이지 구조 분석 시작")
    print("=" * 60)
    
    # 방법 1: requests로 먼저 시도 (빠름)
    print("\n[방법 1] Requests로 페이지 가져오기...")
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        print(f"상태 코드: {response.status_code}")
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # HTML 구조 일부 출력
        print("\n[HTML 구조 샘플]")
        print(response.text[:1000])
        
        # 일반적인 프로젝트 컨테이너 찾기 시도
        possible_containers = [
            soup.find_all('div', class_='project'),
            soup.find_all('div', class_='project-card'),
            soup.find_all('article'),
            soup.find_all('li', class_='project-item'),
        ]
        
        for i, containers in enumerate(possible_containers):
            if containers:
                print(f"\n발견된 컨테이너 타입 {i+1}: {len(containers)}개")
                if containers:
                    print(f"첫 번째 요소 샘플:\n{containers[0].prettify()[:500]}")
        
    except Exception as e:
        print(f"에러 발생: {e}")
    
    print("\n" + "=" * 60)
    print("[방법 2] Selenium으로 동적 페이지 확인 (더 정확)")
    print("=" * 60)
    print("\n⚠️  Selenium 사용을 위해서는 다음이 필요합니다:")
    print("1. pip install selenium")
    print("2. ChromeDriver 다운로드")
    print("   (https://chromedriver.chromium.org/)")
    
    # Selenium 코드 (주석 처리 - 필요시 활성화)
    """
    try:
        # Chrome 드라이버 설정
        options = webdriver.ChromeOptions()
        options.add_argument('--headless')  # 브라우저 창 안 띄우기
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        
        driver = webdriver.Chrome(options=options)
        driver.get(url)
        
        # 페이지 로딩 대기
        time.sleep(3)
        
        # 페이지 소스 가져오기
        page_source = driver.page_source
        soup = BeautifulSoup(page_source, 'html.parser')
        
        print(f"\n로딩된 페이지 길이: {len(page_source)} 문자")
        
        # 프로젝트 요소 찾기
        # 실제 클래스명은 개발자 도구에서 확인 후 수정 필요
        projects = soup.find_all('div', class_='project-card')
        print(f"\n발견된 프로젝트: {len(projects)}개")
        
        if projects:
            print("\n첫 번째 프로젝트 정보:")
            print(projects[0].prettify()[:1000])
        
        driver.quit()
        
    except Exception as e:
        print(f"\nSelenium 에러: {e}")
        print("ChromeDriver가 설치되지 않았거나 경로 문제일 수 있습니다.")
    """

def check_for_api():
    """
    API 엔드포인트가 있는지 확인 (가장 좋은 방법)
    """
    print("\n" + "=" * 60)
    print("[방법 3] API 엔드포인트 확인")
    print("=" * 60)
    print("\n개발자 도구 Network 탭에서 확인해야 할 것들:")
    print("1. 페이지 새로고침 후 XHR/Fetch 필터 클릭")
    print("2. 'project', 'list', 'api' 등이 포함된 요청 찾기")
    print("3. 해당 요청의 Response 확인")
    print("4. JSON 형식이면 크롤링이 매우 쉬워집니다!")
    
    # API 엔드포인트 예시 (실제는 다를 수 있음)
    possible_api_urls = [
        "https://www.wishket.com/api/project/list/",
        "https://www.wishket.com/api/projects/",
        "https://api.wishket.com/projects/",
    ]
    
    print("\n시도해볼 수 있는 API URL 예시:")
    for api_url in possible_api_urls:
        print(f"  - {api_url}")

def print_analysis_guide():
    """
    분석 가이드 출력
    """
    print("\n" + "=" * 60)
    print("🔍 직접 분석하는 방법")
    print("=" * 60)
    
    guide = """
    1. 위시켓 프로젝트 페이지 접속
       → https://www.wishket.com/project/
    
    2. F12로 개발자 도구 열기
    
    3. Elements 탭에서 확인할 것:
       ✓ 프로젝트 목록 컨테이너의 class나 id
       ✓ 각 프로젝트 카드의 구조
       ✓ 제목, 예산, 기술스택의 태그와 클래스
       
       예시:
       <div class="project-list">
           <div class="project-card">
               <h3 class="title">프로젝트 제목</h3>
               <span class="budget">예산</span>
           </div>
       </div>
    
    4. Network 탭에서 확인할 것:
       ✓ XHR/Fetch 필터 적용
       ✓ API 호출 여부 확인
       ✓ Response가 JSON인지 HTML인지 확인`
    
    5. 찾은 정보를 메모:
       - 컨테이너 클래스명: _____________
       - 프로젝트 카드 클래스명: _____________
       - 제목 선택자: _____________
       - 예산 선택자: _____________
       - API URL (있다면): _____________
    """
    
    print(guide)

if __name__ == "__main__":
    print("🚀 위시켓 구조 분석 도구\n")
    
    # 분석 가이드 출력
    print_analysis_guide()
    
    # 실제 분석 시도
    print("\n" + "=" * 60)
    print("자동 분석 시작")
    print("=" * 60)
    
    try:
        analyze_wishket_structure()
        check_for_api()
    except Exception as e:
        print(f"\n⚠️  에러 발생: {e}")
    
    print("\n" + "=" * 60)
    print("✅ 분석 완료!")
    print("=" * 60)
    print("\n다음 단계:")
    print("1. 위 결과를 바탕으로 정확한 선택자(selector) 파악")
    print("2. 실제 데이터 추출 코드 작성")
    print("3. 텔레그램 봇 연동")