import requests
from bs4 import BeautifulSoup
import time
import json
from datetime import datetime
import os

# ============================================
# 🔧 설정 (여기를 수정하세요!)
# ============================================

# 텔레그램 봇 설정
TELEGRAM_BOT_TOKEN = "8287080231:AAGUeKa6OSaFH4X2MNRp8XC9MlhXje0yJS8"  # BotFather에서 받은 토큰
TELEGRAM_CHAT_ID = "-5026394010"      # 본인의 Chat ID

# 필터 설정 (원하는 조건으로 수정)
FILTER_CONFIG = {
    'keywords': None,  # 관심 키워드
    'min_budget': 3000000,    # 최소 예산 (원) - None이면 제한 없음
    'max_budget': 50000000,   # 최대 예산 (원) - None이면 제한 없음
    'exclude_keywords': None  # 제외할 키워드
}

# 크롤링 설정
CRAWL_INTERVAL = 1800  # 크롤링 간격 (초) - 1800초 = 30분
WISHKET_URL = "https://www.wishket.com/project/"

# ============================================
# 텔레그램 관련 함수
# ============================================

def send_telegram_message(message, parse_mode='HTML'):
    """
    텔레그램으로 메시지 전송
    """
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    
    data = {
        'chat_id': TELEGRAM_CHAT_ID,
        'text': message,
        'parse_mode': parse_mode,
        'disable_web_page_preview': False
    }
    
    try:
        response = requests.post(url, data=data, timeout=10)
        response.raise_for_status()
        return True
    except Exception as e:
        print(f"❌ 텔레그램 전송 실패: {e}")
        return False

def format_project_message(project):
    """
    프로젝트 정보를 텔레그램 메시지 형식으로 변환 (단일 프로젝트용)
    """
    message = f"""
🆕 <b>새 프로젝트 발견!</b>

📌 <b>{project['title']}</b>

💰 예산: <b>{project['budget']}</b>
⏱️ 기간: {project['duration']}
📂 카테고리: {project['category']}
🔧 분야: {project['field']}
"""
    
    if project.get('subcategory'):
        message += f"🏷️ 세부분야: {project['subcategory']}\n"
    
    message += f"""
📅 등록일: {project['registered_date']}
🔔 상태: {project['status']}

🔗 <a href="{project['url']}">프로젝트 보러가기</a>
"""
    
    return message

def format_multiple_projects_message(projects):
    """
    여러 프로젝트를 하나의 메시지로 포맷팅
    """
    if not projects:
        return ""
    
    # 메시지 헤더
    message = f"""🎉 <b>새로운 프로젝트 {len(projects)}개 발견!</b>

📅 {datetime.now().strftime('%Y년 %m월 %d일 %H:%M')}

{'=' * 40}

"""
    
    # 각 프로젝트 정보 추가
    for idx, project in enumerate(projects, 1):
        message += f"""<b>{idx}. {project['title']}</b>

💰 {project['budget']} | ⏱️ {project['duration']}
📂 {project['category']} | 🔧 {project['field']}
"""
        
        if project.get('subcategory'):
            message += f"🏷️ {project['subcategory']}\n"
        
        message += f"📅 {project['registered_date']} | 🔔 {project['status']}\n"
        message += f"🔗 <a href=\"{project['url']}\">자세히 보기</a>\n"
        
        # 마지막 프로젝트가 아니면 구분선 추가
        if idx < len(projects):
            message += f"\n{'-' * 40}\n\n"
    
    # 메시지 푸터
    message += f"\n{'=' * 40}\n"
    message += f"✨ 총 <b>{len(projects)}개</b>의 프로젝트가 조건에 맞습니다!"
    
    return message

def test_telegram_connection():
    """
    텔레그램 봇 연결 테스트
    """
    print("\n🔍 텔레그램 봇 연결 테스트 중...")
    
    if TELEGRAM_BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("❌ 봇 토큰이 설정되지 않았습니다!")
        print("💡 TELEGRAM_BOT_TOKEN 변수에 실제 토큰을 입력하세요.")
        return False
    
    if TELEGRAM_CHAT_ID == "YOUR_CHAT_ID_HERE":
        print("❌ Chat ID가 설정되지 않았습니다!")
        print("💡 TELEGRAM_CHAT_ID 변수에 실제 Chat ID를 입력하세요.")
        return False
    
    test_message = "✅ 위시켓 크롤러 봇이 정상 작동 중입니다!"
    
    if send_telegram_message(test_message):
        print("✅ 텔레그램 연결 성공!")
        return True
    else:
        print("❌ 텔레그램 연결 실패!")
        return False

# ============================================
# 크롤링 관련 함수
# ============================================

def crawl_wishket_projects():
    """
    위시켓 프로젝트 목록 크롤링
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    }
    
    try:
        response = requests.get(WISHKET_URL, headers=headers, timeout=15)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        project_boxes = soup.find_all('div', class_='project-info-box')
        
        projects = []
        for box in project_boxes:
            project = extract_project_info(box)
            if project:
                projects.append(project)
        
        return projects
        
    except Exception as e:
        print(f"❌ 크롤링 실패: {e}")
        return []

def extract_project_info(box):
    """
    개별 프로젝트 정보 추출
    """
    project = {
        'title': '',
        'url': '',
        'budget': '',
        'duration': '',
        'category': '',
        'field': '',
        'subcategory': '',
        'registered_date': '',
        'status': ''
    }
    
    # 제목과 링크
    title_elem = box.find('a', class_='subtitle-1-half-medium')
    if not title_elem:
        title_elem = box.find('a', class_='project-link')
    
    if title_elem:
        project['title'] = title_elem.get_text(strip=True)
        href = title_elem.get('href', '')
        if href:
            project['url'] = f"https://www.wishket.com{href}" if href.startswith('/') else href
    
    # 예산
    budget_section = box.find('p', class_='budget')
    if budget_section:
        budget_span = budget_section.find('span', class_='body-1-medium')
        if budget_span:
            project['budget'] = budget_span.get_text(strip=True)
    
    # 기간
    term_section = box.find('p', class_='term')
    if term_section:
        term_span = term_section.find('span', class_='body-1-medium')
        if term_span:
            project['duration'] = term_span.get_text(strip=True)
    
    # 카테고리
    category_elem = box.find('p', class_='project-category-or-role')
    if category_elem:
        project['category'] = category_elem.get_text(strip=True).replace('::before', '').strip()
    
    # 분야
    field_elem = box.find('p', class_='project-field')
    if field_elem:
        project['field'] = field_elem.get_text(strip=True).replace('::before', '').strip()
    
    # 세부 분야
    subcategory_elem = box.find('p', class_='project-field-subcategory')
    if subcategory_elem:
        project['subcategory'] = subcategory_elem.get_text(strip=True).replace('::before', '').strip()
    
    # 등록일
    date_elem = box.find('p', class_='start-recruitment-data')
    if date_elem:
        project['registered_date'] = date_elem.get_text(strip=True).replace('등록일자', '').strip()
    
    # 상태
    status_elem = box.find('div', class_='status-mark')
    if status_elem:
        if 'recruiting-mark' in status_elem.get('class', []):
            project['status'] = '모집 중'
        elif 'private-mark' in status_elem.get('class', []):
            project['status'] = '프리미엄 매칭'
        elif 'new-mark' in status_elem.get('class', []):
            project['status'] = 'NEW'
    
    return project

# ============================================
# 필터링 관련 함수
# ============================================

def filter_projects(projects, config):
    """
    프로젝트 필터링
    """
    filtered = []
    
    print("\n[필터 설정]")
    print(f"포함 키워드: {config.get('keywords', [])}")
    print(f"제외 키워드: {config.get('exclude_keywords', [])}")
    print(f"예산 범위: {config.get('min_budget', '제한없음')} ~ {config.get('max_budget', '제한없음')}")
    
    for idx, project in enumerate(projects, 1):
        # 텍스트 통합
        searchable_text = ' '.join([
            project['title'],
            project['field'],
            project['category'],
            project.get('subcategory', '')
        ]).lower()
        
        # 디버깅: 첫 3개 프로젝트 매칭 과정 출력
        if idx <= 3:
            print(f"\n[프로젝트 {idx} 필터링 과정]")
            print(f"제목: {project['title']}")
            print(f"검색 텍스트: {searchable_text}")
        
        # 제외 키워드 체크
        if config.get('exclude_keywords'):
            excluded = False
            for keyword in config['exclude_keywords']:
                if keyword.lower() in searchable_text:
                    if idx <= 3:
                        print(f"❌ 제외 키워드 '{keyword}' 발견 - 필터링됨")
                    excluded = True
                    break
            if excluded:
                continue
        
        # 포함 키워드 체크
        if config.get('keywords'):
            matched_keyword = None
            for keyword in config['keywords']:
                if keyword.lower() in searchable_text:
                    matched_keyword = keyword
                    break
            
            if idx <= 3:
                if matched_keyword:
                    print(f"✅ 키워드 '{matched_keyword}' 매칭 성공")
                else:
                    print(f"❌ 키워드 매칭 실패 (찾는 키워드: {config.get('keywords', [])})")
            
            if not matched_keyword:
                continue
        
        # 예산 필터링
        if config.get('min_budget') or config.get('max_budget'):
            budget_str = project['budget'].replace(',', '').replace('원', '').replace('만', '0000')
            try:
                budget = int(''.join(filter(str.isdigit, budget_str)))
                
                if config.get('min_budget') and budget < config['min_budget']:
                    if idx <= 3:
                        print(f"❌ 예산 부족 ({budget} < {config['min_budget']})")
                    continue
                if config.get('max_budget') and budget > config['max_budget']:
                    if idx <= 3:
                        print(f"❌ 예산 초과 ({budget} > {config['max_budget']})")
                    continue
                
                if idx <= 3:
                    print(f"✅ 예산 범위 적합 ({budget})")
            except:
                if idx <= 3:
                    print(f"⚠️ 예산 파싱 실패")
                pass
        
        if idx <= 3:
            print(f"✅ 필터 통과!")
        
        filtered.append(project)
    
    return filtered

# ============================================
# 중복 체크 관련 함수
# ============================================

def load_sent_projects():
    """
    이미 전송한 프로젝트 목록 불러오기
    """
    try:
        if os.path.exists('sent_projects.json'):
            with open('sent_projects.json', 'r', encoding='utf-8') as f:
                return set(json.load(f))
        return set()
    except:
        return set()

def save_sent_project(project_url):
    """
    전송한 프로젝트 URL 저장
    """
    sent_projects = load_sent_projects()
    sent_projects.add(project_url)
    
    try:
        with open('sent_projects.json', 'w', encoding='utf-8') as f:
            json.dump(list(sent_projects), f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"❌ 전송 기록 저장 실패: {e}")

# ============================================
# 메인 실행 함수
# ============================================

def run_once():
    """
    1회 크롤링 및 알림 실행
    """
    print("\n" + "=" * 70)
    print(f"🚀 크롤링 시작: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    
    # 1. 크롤링
    projects = crawl_wishket_projects()
    print(f"📊 발견된 프로젝트: {len(projects)}개")
    
    if not projects:
        print("⚠️  프로젝트를 찾을 수 없습니다.")
        return
    
    # 디버깅: 처음 3개 프로젝트 정보 출력
    print("\n[디버깅] 처음 3개 프로젝트 샘플:")
    for i, p in enumerate(projects[:3], 1):
        print(f"\n{i}. {p['title']}")
        print(f"   카테고리: {p['category']}")
        print(f"   분야: {p['field']}")
        print(f"   예산: {p['budget']}")
    
    # 2. 필터링
    filtered = filter_projects(projects, FILTER_CONFIG)
    print(f"\n🔍 필터링 후: {len(filtered)}개")
    
    # 3. 중복 체크 및 새 프로젝트 수집
    sent_projects = load_sent_projects()
    new_projects = []
    
    for project in filtered:
        if project['url'] not in sent_projects:
            new_projects.append(project)
    
    # 4. 새 프로젝트가 있으면 하나의 메시지로 전송
    if new_projects:
        message = format_multiple_projects_message(new_projects)
        
        if send_telegram_message(message):
            print(f"✅ {len(new_projects)}개의 새 프로젝트를 전송했습니다!")
            
            # 전송 성공한 프로젝트들 기록
            for project in new_projects:
                save_sent_project(project['url'])
                print(f"   - {project['title']}")
        else:
            print(f"❌ 메시지 전송 실패")
    else:
        print("💡 새로운 프로젝트가 없습니다.")

def run_continuous():
    """
    지속적으로 크롤링 실행
    """
    print("\n" + "=" * 70)
    print("🤖 위시켓 크롤러 봇 시작!")
    print("=" * 70)
    print(f"⏱️  크롤링 간격: {CRAWL_INTERVAL}초 ({CRAWL_INTERVAL//60}분)")
    print(f"🔑 키워드: {', '.join(FILTER_CONFIG.get('keywords', []))}")
    print(f"💰 예산 범위: {FILTER_CONFIG.get('min_budget', '제한없음')} ~ {FILTER_CONFIG.get('max_budget', '제한없음')}")
    print("=" * 70)
    
    # 연결 테스트
    if not test_telegram_connection():
        return
    
    # 시작 알림
    send_telegram_message("🤖 위시켓 크롤러 봇이 시작되었습니다!")
    
    # 무한 루프
    try:
        while True:
            run_once()
            
            print(f"\n⏳ {CRAWL_INTERVAL}초 대기 중...")
            print(f"   다음 크롤링: {datetime.fromtimestamp(time.time() + CRAWL_INTERVAL).strftime('%H:%M:%S')}")
            
            time.sleep(CRAWL_INTERVAL)
            
    except KeyboardInterrupt:
        print("\n\n🛑 봇을 종료합니다.")
        send_telegram_message("🛑 위시켓 크롤러 봇이 종료되었습니다.")

# ============================================
# 실행
# ============================================

if __name__ == "__main__":
    print("""
    ╔═══════════════════════════════════════╗
    ║   위시켓 텔레그램 알림 봇 v1.0      ║
    ╚═══════════════════════════════════════╝
    """)
    
    # 테스트 모드 또는 연속 실행 선택
    print("실행 모드를 선택하세요:")
    print("1. 테스트 (1회만 실행)")
    print("2. 연속 실행 (30분마다 자동 크롤링)")
    
    choice = input("\n선택 (1 또는 2): ").strip()
    
    if choice == "1":
        if test_telegram_connection():
            run_once()
    elif choice == "2":
        run_continuous()
    else:
        print("❌ 잘못된 선택입니다.")