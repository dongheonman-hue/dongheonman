import streamlit as st
from groq import Groq

# 1. 페이지 기본 설정
st.set_page_config(page_title="메뉴 추천", page_icon="🍔", layout="centered")

st.title("🍔 메뉴 추천 챗봇")
st.caption("🚀 Powered by Groq LPU System | 홍익대학교 디자인 & 파이썬 코딩 멘토")

# 2. 사이드바 설정 (API Key 및 모델/페르소나 변경)
with st.sidebar:
    st.header("🔑 기본 설정")
    groq_api_key = st.text_input("Groq API Key를 입력하세요", type="password")
    
    # 2026년 현재 사용 가능한 최신 모델 라인업으로 구성
    model_options = [
        "openai/gpt-oss-20b",  # Llama 3.1 8B의 공식 초고속 대체 모델
        "qwen/qwen3.8-27b",    # 고성능 추론 및 코딩용 모델
    ]
    selected_model = st.selectbox("사용할 AI 모델 선택", model_options, index=0)
    
    st.markdown("---")
    st.header("🎭 AI 페르소나 설정")
    system_prompt = st.text_area(
        "AI의 역할을 정의해 보세요:",
        value=(
            "너는 사용자가 오늘 무슨 메뉴를 먹을지 알려주는 챗봇이야. "
            "사용자가 사용할 수 있는 금액을 묻고 그 금액에 맞춘 메뉴를 추천해줘 "
           
        ),
        height=150
    )
    
    st.markdown("---")
    if st.button("🗑️ 대화 내용 초기화", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# 3. 대화 기록(Session State) 초기화
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "안녕하세요! 오늘도 뭐 먹을지 못 정하셨나요? 사용가능한 금액과 식사 시간대를 알려주시면 메뉴를 추천해 드릴게요! 🎨"
        }
    ]

# 4. 화면에 기존 대화 기록 출력
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 5. 사용자 채팅 입력 및 AI 응답 처리
if prompt := st.chat_input("메시지를 입력하세요... (예: 15000원대의 저녁 메뉴 추천해줘.)"):
    
    # API 키 확인
    if not groq_api_key:
        st.warning("⚠️ 먼저 왼쪽 사이드바에 Groq API Key를 입력해 주세요!")
        st.stop()

    # 5-1. 사용자 메시지 화면 표시 및 세션 저장
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 5-2. Groq API 호출하여 AI 응답 생성
    with st.chat_message("assistant"):
        with st.spinner(f"{selected_model} 모델이 생각하는 중..."):
            try:
                client = Groq(api_key=groq_api_key)
                
                # 시스템 프롬프트 + 이전 대화 내역 결합
                api_messages = [{"role": "system", "content": system_prompt}]
                for m in st.session_state.messages:
                    api_messages.append({"role": m["role"], "content": m["content"]})
                
                # 선택된 모델로 동적 호출
                completion = client.chat.completions.create(
                    model=selected_model,
                    messages=api_messages,
                    temperature=0.7,
                    max_tokens=2048,
                )
                
                clean_response = completion.choices[0].message.content.strip()

                # 최종 응답 출력 및 세션에 저장
                st.markdown(clean_response)
                st.session_state.messages.append({"role": "assistant", "content": clean_response})

            except Exception as e:
                st.error(f"에러가 발생했습니다: {e}")
