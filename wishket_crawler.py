import requests
from bs4 import BeautifulSoup
import time
import json
from datetime import datetime

def crawl_wishket_projects():
    """
    위시켓 프로젝트 목록을 크롤링하는 함수
    """
    url = "https://www.wishket.com/project/"
    
    # User-Agent 설정 (봇으로 인식되지 않도록)
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7',
    }
    
    print("=" * 70)
    print("🚀 위시켓 프로젝트 크롤링 시작")
    print("=" * 70)
    print(f"\n📅 크롤링 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🔗 URL: {url}\n")
    
    try:
        # 페이지 요청
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        print(f"✅ 페이지 로딩 성공 (상태 코드: {response.status_code})")
        
        # HTML 파싱
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 프로젝트 박스들 찾기
        project_boxes = soup.find_all('div', class_='project-info-box')
        print(f"📊 발견된 프로젝트: {len(project_boxes)}개\n")
        
        if not project_boxes:
            print("⚠️  프로젝트를 찾을 수 없습니다.")
            print("💡 위시켓이 동적 로딩을 사용할 수 있습니다. Selenium이 필요할 수 있습니다.")
            return []
        
        projects = []
        
        # 각 프로젝트 정보 추출
        for idx, box in enumerate(project_boxes, 1):
            try:
                project = extract_project_info(box, idx)
                if project:
                    projects.append(project)
                    print_project_info(project, idx)
                    print("-" * 70)
                    
            except Exception as e:
                print(f"❌ 프로젝트 {idx} 추출 실패: {e}")
                continue
        
        # 결과 저장
        save_to_json(projects)
        
        print(f"\n✅ 총 {len(projects)}개 프로젝트 크롤링 완료!")
        return projects
        
    except requests.exceptions.RequestException as e:
        print(f"❌ 페이지 요청 실패: {e}")
        return []
    except Exception as e:
        print(f"❌ 예상치 못한 오류: {e}")
        return []

def extract_project_info(box, idx):
    """
    개별 프로젝트 박스에서 정보 추출
    """
    project = {
        'index': idx,
        'title': '',
        'url': '',
        'budget': '',
        'duration': '',
        'category': '',
        'field': '',
        'subcategory': '',
        'registered_date': '',
        'status': '',
        'crawled_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    # 1. 제목과 링크
    title_elem = box.find('a', class_='subtitle-1-half-medium')
    if not title_elem:
        title_elem = box.find('a', class_='project-link')
    
    if title_elem:
        project['title'] = title_elem.get_text(strip=True)
        href = title_elem.get('href', '')
        if href:
            project['url'] = f"https://www.wishket.com{href}" if href.startswith('/') else href
    
    # 2. 예산 정보
    budget_section = box.find('p', class_='budget')
    if budget_section:
        budget_span = budget_section.find('span', class_='body-1-medium')
        if budget_span:
            project['budget'] = budget_span.get_text(strip=True)
    
    # 3. 기간 정보
    term_section = box.find('p', class_='term')
    if term_section:
        term_span = term_section.find('span', class_='body-1-medium')
        if term_span:
            project['duration'] = term_span.get_text(strip=True)
    
    # 4. 카테고리 (개발, 디자인, 기획 등)
    category_elem = box.find('p', class_='project-category-or-role')
    if category_elem:
        project['category'] = category_elem.get_text(strip=True).replace('::before', '').strip()
    
    # 5. 분야 (안드로이드 앱 개발 등)
    field_elem = box.find('p', class_='project-field')
    if field_elem:
        project['field'] = field_elem.get_text(strip=True).replace('::before', '').strip()
    
    # 6. 세부 분야 (증개·매칭·플랫폼 등)
    subcategory_elem = box.find('p', class_='project-field-subcategory')
    if subcategory_elem:
        project['subcategory'] = subcategory_elem.get_text(strip=True).replace('::before', '').strip()
    
    # 7. 등록일자
    date_elem = box.find('p', class_='start-recruitment-data')
    if date_elem:
        project['registered_date'] = date_elem.get_text(strip=True).replace('등록일자', '').strip()
    
    # 8. 모집 상태
    status_elem = box.find('div', class_='status-mark')
    if status_elem:
        if 'recruiting-mark' in status_elem.get('class', []):
            project['status'] = '모집 중'
        elif 'private-mark' in status_elem.get('class', []):
            project['status'] = '프리미엄 매칭'
        elif 'new-mark' in status_elem.get('class', []):
            project['status'] = 'NEW'
    
    return project

def print_project_info(project, idx):
    """
    프로젝트 정보를 보기 좋게 출력
    """
    print(f"\n📌 프로젝트 #{idx}")
    print(f"제목: {project['title']}")
    print(f"💰 예산: {project['budget']}")
    print(f"⏱️  기간: {project['duration']}")
    print(f"📂 카테고리: {project['category']}")
    print(f"🔧 분야: {project['field']}")
    if project['subcategory']:
        print(f"🏷️  세부분야: {project['subcategory']}")
    print(f"📅 등록일: {project['registered_date']}")
    print(f"🔔 상태: {project['status']}")
    print(f"🔗 링크: {project['url']}")

def save_to_json(projects, filename='wishket_projects.json'):
    """
    크롤링한 프로젝트를 JSON 파일로 저장
    """
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(projects, f, ensure_ascii=False, indent=2)
        print(f"\n💾 결과 저장: {filename}")
    except Exception as e:
        print(f"❌ 파일 저장 실패: {e}")

def filter_projects(projects, keywords=None, min_budget=None, max_budget=None):
    """
    프로젝트 필터링 함수
    
    Args:
        projects: 프로젝트 리스트
        keywords: 검색 키워드 리스트 (예: ['Python', '웹개발', 'Django'])
        min_budget: 최소 예산 (원)
        max_budget: 최대 예산 (원)
    """
    filtered = []
    
    for project in projects:
        # 키워드 필터링
        if keywords:
            title_lower = project['title'].lower()
            field_lower = project['field'].lower()
            category_lower = project['category'].lower()
            
            keyword_match = any(
                keyword.lower() in title_lower or 
                keyword.lower() in field_lower or 
                keyword.lower() in category_lower
                for keyword in keywords
            )
            
            if not keyword_match:
                continue
        
        # 예산 필터링
        if min_budget or max_budget:
            budget_str = project['budget'].replace(',', '').replace('원', '').replace('만', '0000')
            try:
                budget = int(''.join(filter(str.isdigit, budget_str)))
                
                if min_budget and budget < min_budget:
                    continue
                if max_budget and budget > max_budget:
                    continue
            except:
                pass  # 예산 정보를 파싱할 수 없으면 필터링하지 않음
        
        filtered.append(project)
    
    return filtered

# 메인 실행 코드
if __name__ == "__main__":
    # 1. 크롤링 실행
    projects = crawl_wishket_projects()
    
    if projects:
        print("\n" + "=" * 70)
        print("🔍 필터링 테스트")
        print("=" * 70)
        
        # 2. 필터링 예시 - 원하는 조건으로 수정하세요
        filtered = filter_projects(
            projects,
            keywords=['개발', 'Python', '웹'],  # 관심 키워드
            # min_budget=5000000,  # 최소 500만원
            # max_budget=30000000  # 최대 3000만원
        )
        
        print(f"\n✅ 필터링 결과: {len(filtered)}개 프로젝트가 조건에 맞습니다.\n")
        
        for idx, project in enumerate(filtered, 1):
            print(f"{idx}. {project['title']}")
            print(f"   💰 {project['budget']} | ⏱️ {project['duration']}")
            print(f"   🔗 {project['url']}\n")
    
    print("=" * 70)
    print("✅ 프로그램 종료")
    print("=" * 70)