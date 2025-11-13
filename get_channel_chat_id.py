import requests
import json

def get_group_chat_id(bot_token):
    """
    텔레그램 그룹/채널의 Chat ID 확인
    """
    print("""
    ╔═══════════════════════════════════════════════════╗
    ║   텔레그램 그룹/채널 Chat ID 확인 도구         ║
    ╚═══════════════════════════════════════════════════╝
    """)
    
    print("\n📋 준비 사항:")
    print("1. ✅ 그룹 또는 채널 생성")
    print("2. ✅ 봇을 그룹/채널에 추가")
    print("3. ✅ 봇을 관리자로 승격 (메시지 게시 권한)")
    print("4. ✅ 그룹/채널에 아무 메시지나 전송")
    print("\n준비되셨으면 계속 진행합니다...\n")
    
    # getUpdates API 호출
    url = f"https://api.telegram.org/bot{bot_token}/getUpdates"
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        if not data.get('ok'):
            print("❌ 봇 토큰이 유효하지 않습니다!")
            return
        
        updates = data.get('result', [])
        
        if not updates:
            print("⚠️  업데이트를 찾을 수 없습니다!")
            print("\n💡 해결 방법:")
            print("   1. 그룹/채널에서 메시지를 전송하세요")
            print("   2. 봇이 그룹/채널의 관리자인지 확인하세요")
            print("   3. 이 스크립트를 다시 실행하세요")
            return
        
        # 그룹/채널 정보 수집
        chats = {}
        
        for update in updates:
            chat = None
            
            # 일반 메시지
            if 'message' in update:
                chat = update['message']['chat']
            # 채널 포스트
            elif 'channel_post' in update:
                chat = update['channel_post']['chat']
            # 그룹에 봇 추가됨
            elif 'my_chat_member' in update:
                chat = update['my_chat_member']['chat']
            
            if chat:
                chat_id = chat['id']
                chat_type = chat['type']
                chat_title = chat.get('title', chat.get('first_name', 'Unknown'))
                
                chats[chat_id] = {
                    'id': chat_id,
                    'title': chat_title,
                    'type': chat_type,
                    'username': chat.get('username', 'N/A')
                }
        
        if not chats:
            print("❌ 그룹/채널을 찾을 수 없습니다.")
            return
        
        # 결과 출력
        print("\n" + "=" * 60)
        print("✅ 발견된 그룹/채널:")
        print("=" * 60)
        
        for chat_id, info in chats.items():
            chat_type_name = {
                'private': '👤 개인 대화',
                'group': '👥 그룹',
                'supergroup': '👥 슈퍼그룹',
                'channel': '📢 채널'
            }.get(info['type'], '❓ 알 수 없음')
            
            print(f"\n{chat_type_name}")
            print(f"  📌 이름: {info['title']}")
            print(f"  🆔 Chat ID: {chat_id}")
            if info['username'] != 'N/A':
                print(f"  🔗 유저네임: @{info['username']}")
            
            # 그룹/채널인 경우 강조
            if info['type'] in ['group', 'supergroup', 'channel']:
                print(f"  ⭐ 이 Chat ID를 코드에 입력하세요!")
        
        print("\n" + "=" * 60)
        
        # 그룹/채널 Chat ID만 필터링
        group_channels = {k: v for k, v in chats.items() 
                         if v['type'] in ['group', 'supergroup', 'channel']}
        
        if group_channels:
            print("\n💡 코드 설정 방법:")
            print("-" * 60)
            
            for chat_id, info in group_channels.items():
                print(f'\nTELEGRAM_CHAT_ID = "{chat_id}"  # {info["title"]}')
            
            print("\n⚠️  주의: 채널 Chat ID는 음수(-)로 시작합니다!")
            print("   예: -1001234567890")
        
    except requests.exceptions.RequestException as e:
        print(f"❌ 네트워크 오류: {e}")
    except Exception as e:
        print(f"❌ 예상치 못한 오류: {e}")

def test_send_to_channel(bot_token, chat_id):
    """
    그룹/채널로 테스트 메시지 전송
    """
    print("\n" + "=" * 60)
    print("📤 테스트 메시지 전송 중...")
    print("=" * 60)
    
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    
    message = """✅ <b>위시켓 크롤러 봇 연결 테스트</b>

이 메시지가 보인다면 봇이 정상적으로 작동하고 있습니다! 🎉

이제 위시켓 프로젝트 공고가 이 채널로 자동 전송됩니다."""
    
    data = {
        'chat_id': chat_id,
        'text': message,
        'parse_mode': 'HTML'
    }
    
    try:
        response = requests.post(url, data=data, timeout=10)
        response.raise_for_status()
        
        print("✅ 메시지 전송 성공!")
        print("📱 그룹/채널에서 메시지를 확인하세요.")
        return True
        
    except requests.exceptions.HTTPError as e:
        print(f"❌ HTTP 오류: {e}")
        print(f"   상태 코드: {response.status_code}")
        
        if response.status_code == 403:
            print("\n💡 403 Forbidden 에러 해결 방법:")
            print("   1. 봇이 그룹/채널의 관리자인지 확인하세요")
            print("   2. 봇에게 '메시지 게시' 권한이 있는지 확인하세요")
            print("   3. 채널의 경우 봇을 관리자로 추가했는지 확인하세요")
        elif response.status_code == 400:
            error_data = response.json()
            print(f"\n💡 400 Bad Request 에러:")
            print(f"   {error_data.get('description', '알 수 없는 오류')}")
            
            if 'chat not found' in error_data.get('description', '').lower():
                print("   Chat ID가 잘못되었거나 봇이 그룹/채널에 없습니다.")
        
        return False
        
    except Exception as e:
        print(f"❌ 예상치 못한 오류: {e}")
        return False

def main():
    print("🔧 텔레그램 그룹/채널 설정 도우미\n")
    
    # 봇 토큰 입력
    bot_token = input("봇 토큰을 입력하세요: ").strip()
    
    if not bot_token or ':' not in bot_token:
        print("❌ 올바른 봇 토큰을 입력하세요!")
        return
    
    # Chat ID 찾기
    get_group_chat_id(bot_token)
    
    # 테스트 전송 여부 확인
    print("\n" + "=" * 60)
    test = input("\n테스트 메시지를 전송하시겠습니까? (y/n): ").strip().lower()
    
    if test == 'y':
        chat_id = input("Chat ID를 입력하세요: ").strip()
        test_send_to_channel(bot_token, chat_id)
    
    print("\n" + "=" * 60)
    print("✅ 설정이 완료되었습니다!")
    print("=" * 60)
    print("\n📝 다음 단계:")
    print("1. 위에서 확인한 Chat ID를 코드에 입력")
    print("2. 위시켓 크롤러 실행")
    print("3. 그룹/채널에서 알림 확인")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n🛑 프로그램을 종료합니다.")
    except Exception as e:
        print(f"\n❌ 예상치 못한 오류: {e}")