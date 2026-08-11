Python
import os
import datetime
import requests
from pykrx import stock
import google.generativeai as genai

# 1. Gemini API 설정
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

# 2. 보유 포트폴리오 설정 (종목코드: 종목명)
PORTFOLIO = {
    "005930": "삼성전자",
    "000660": "SK하이닉스",
    "180640": "한진칼",
    "009150": "삼성전기",
    "095340": "ISC"
}

def get_portfolio_market_data():
    """pykrx를 활용해 보유 종목 시세 정보 추출"""
    today = datetime.datetime.now().strftime("%Y%m%d")
    # 휴일 고려 최근 영업일 기준 조회
    summary_list = []
    
    for code, name in PORTFOLIO.items():
        try:
            df = stock.get_market_ohlcv_by_date("20260801", today, code)
            if not df.empty:
                last_row = df.iloc[-1]
                close_price = int(last_row['종가'])
                change_rate = float(last_row['등락률'])
                summary_list.append(f"• {name} ({code}): {close_price:,}원 ({change_rate:+.2f}%)")
        except Exception as e:
            summary_list.append(f"• {name} ({code}): 시세 조회 오류")
            
    return "\n".join(summary_list)

def generate_ai_report(market_data):
    """Gemini API를 활용하여 보유 종목 분석 및 아침 투자 아이디어 생성"""
    prompt = f"""
    당신은 키움증권 MTS를 이용하는 개인 투자자를 위한 전담 수석 리서치 애널리스트입니다.
    아래는 매일 아침 7시에 사용자의 카카오톡으로 전달될 모닝 브리핑 리포트의 시세 데이터입니다.

    [보유 종목 전일 성과]
    {market_data}

    다음 지침에 맞춰 카카오톡 모닝 리포트를 작성해 주세요:
    1. 📈 **보유 종목 전일 성과 요약**: 5개 종목(삼성전자, SK하이닉스, 한진칼, 삼성전기, ISC)의 시세를 한눈에 보기 쉽게整理.
    2. 📰 **종목별 핵심 체크포인트 & 투자 관전포인트**: 반도체/IT 부품(삼성전자, SK하이닉스, 삼성전기, ISC) 및 항공/지주(한진칼) 섹터 특성을 고려하여 오늘 장 개장 전 키움증권 MTS에서 확인해야 할 수급, 기술적 흐름, 관련 주요 이슈 아이디어 제시.
    3. 💡 **오늘의 3분 투자 아이디어**: 보유 종목 포트폴리오 전체의 위험 관리 및 대응 전략 1~2줄 요약.

    이모티콘을 적절히 사용하고, 휴대폰 화면에서 가독성이 뛰어난 가볍고 직관적인 어조로 작성해 주세요.
    """
    
    model = genai.GenerativeModel('gemini-1.5-flash')
    response = model.generate_content(prompt)
    return response.text

def send_kakao_via_playmcp(report_text):
    """PlayMCP 카카오톡 나와의 채팅방 보내기 API 연동 함수"""
    PLAYMCP_WEBHOOK_URL = os.environ.get("PLAYMCP_WEBHOOK_URL")
    
    payload = {
        "text": report_text
    }
    
    headers = {"Content-Type": "application/json"}
    response = requests.post(PLAYMCP_WEBHOOK_URL, json=payload, headers=headers)
    return response.status_code

if __name__ == "__main__":
    print("[1/3] 보유 종목 시세 수집 시작...")
    market_data = get_portfolio_market_data()
    
    print("[2/3] Gemini 투자 아이디어 리포트 생성 중...")
    ai_report = generate_ai_report(market_data)
    
    print("[3/3] PlayMCP를 통해 카카오톡 나와의 채팅방 전송...")
    status = send_kakao_via_playmcp(ai_report)
    print(f"전송 완료 (상태 코드: {status})")
