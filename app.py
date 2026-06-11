# -*- coding: utf-8 -*-
"""
복지랑 (BokjiRang) - 내 상황에 맞는 복지 혜택 찾기
- 탭 1: 조건 선택 → 규칙 기반 맞춤 복지 추천 (API 키 불필요, 항상 동작)
- 탭 2: Gemini 기반 복지 상담 챗봇 (API 키 입력 시 활성화)
"""

import streamlit as st

# ─────────────────────────────────────────────
# 페이지 기본 설정
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="복지랑 - 맞춤 복지 찾기",
    page_icon="🏠",
    layout="wide",
)

# ─────────────────────────────────────────────
# 복지 제도 데이터 (예시 데이터)
# 실제 조건/금액은 변동될 수 있으므로 공식 링크를 함께 제공
# ─────────────────────────────────────────────
WELFARE_DATA = [
    {
        "name": "국가장학금 (Ⅰ·Ⅱ유형)",
        "category": "교육·장학",
        "target_status": ["대학생"],
        "age_min": 0, "age_max": 99,
        "income": ["저소득", "중간"],
        "household": ["1인 가구", "부모와 거주", "기타"],
        "summary": "소득 구간(학자금 지원 구간)에 따라 등록금의 일부~전액을 지원하는 대표 장학 제도.",
        "how": "한국장학재단 홈페이지에서 학기별 신청 기간에 신청 (1차/2차)",
        "link": "https://www.kosaf.go.kr",
    },
    {
        "name": "청년 주거급여 분리지급",
        "category": "주거",
        "target_status": ["대학생", "취업준비생", "직장인", "기타"],
        "age_min": 19, "age_max": 30,
        "income": ["저소득"],
        "household": ["1인 가구"],
        "summary": "주거급여 수급 가구의 청년이 부모와 따로 거주하면 청년 몫의 주거급여를 따로 지급.",
        "how": "주소지 행정복지센터 방문 또는 복지로 온라인 신청",
        "link": "https://www.bokjiro.go.kr",
    },
    {
        "name": "청년월세 특별지원",
        "category": "주거",
        "target_status": ["대학생", "취업준비생", "직장인", "기타"],
        "age_min": 19, "age_max": 34,
        "income": ["저소득", "중간"],
        "household": ["1인 가구"],
        "summary": "일정 소득·자산 요건을 충족하는 무주택 청년에게 월세를 일정 기간 지원.",
        "how": "복지로 또는 거주지 지자체에서 신청 (모집 기간 확인 필요)",
        "link": "https://www.bokjiro.go.kr",
    },
    {
        "name": "청년도약계좌",
        "category": "자산형성",
        "target_status": ["직장인", "취업준비생", "기타"],
        "age_min": 19, "age_max": 34,
        "income": ["저소득", "중간"],
        "household": ["1인 가구", "부모와 거주", "기타"],
        "summary": "청년이 매월 저축하면 정부 기여금과 비과세 혜택을 더해 목돈 마련을 돕는 적금형 상품.",
        "how": "취급 은행 앱에서 매월 신청 기간에 가입 신청",
        "link": "https://www.kinfa.or.kr",
    },
    {
        "name": "청년내일저축계좌",
        "category": "자산형성",
        "target_status": ["직장인", "기타"],
        "age_min": 19, "age_max": 34,
        "income": ["저소득"],
        "household": ["1인 가구", "부모와 거주", "기타"],
        "summary": "일하는 저소득 청년이 저축하면 정부가 매칭 지원금을 적립해 주는 자산형성 제도.",
        "how": "복지로 온라인 신청 또는 행정복지센터 방문 (모집 기간 확인)",
        "link": "https://www.bokjiro.go.kr",
    },
    {
        "name": "국민취업지원제도",
        "category": "취업·일자리",
        "target_status": ["취업준비생", "기타"],
        "age_min": 15, "age_max": 69,
        "income": ["저소득", "중간"],
        "household": ["1인 가구", "부모와 거주", "기타"],
        "summary": "취업 준비 중인 구직자에게 구직촉진수당과 취업 지원 서비스를 제공하는 제도.",
        "how": "워크넷·고용24에서 온라인 신청 또는 고용센터 방문",
        "link": "https://www.work24.go.kr",
    },
    {
        "name": "기초생활보장제도 (생계·의료·주거·교육급여)",
        "category": "생계",
        "target_status": ["대학생", "취업준비생", "직장인", "기타"],
        "age_min": 0, "age_max": 99,
        "income": ["저소득"],
        "household": ["1인 가구", "부모와 거주", "기타"],
        "summary": "소득인정액이 기준 중위소득 일정 비율 이하인 가구에 생계·의료·주거·교육급여를 지원.",
        "how": "주소지 행정복지센터에서 상담 후 신청",
        "link": "https://www.bokjiro.go.kr",
    },
    {
        "name": "에너지바우처",
        "category": "생계",
        "target_status": ["대학생", "취업준비생", "직장인", "기타"],
        "age_min": 0, "age_max": 99,
        "income": ["저소득"],
        "household": ["1인 가구", "부모와 거주", "기타"],
        "summary": "저소득 가구의 냉·난방 비용(전기, 가스 등)을 바우처 형태로 지원.",
        "how": "행정복지센터 방문 또는 복지로 신청 (대상 요건 확인 필요)",
        "link": "https://www.energyv.or.kr",
    },
    {
        "name": "청년 주택드림 청약통장",
        "category": "주거",
        "target_status": ["대학생", "취업준비생", "직장인", "기타"],
        "age_min": 19, "age_max": 34,
        "income": ["저소득", "중간"],
        "household": ["1인 가구", "부모와 거주", "기타"],
        "summary": "무주택 청년 대상 우대금리·비과세 혜택이 있는 청약통장으로 내 집 마련을 지원.",
        "how": "취급 은행 영업점 또는 은행 앱에서 가입",
        "link": "https://www.molit.go.kr",
    },
    {
        "name": "근로장학금 (국가근로장학)",
        "category": "교육·장학",
        "target_status": ["대학생"],
        "age_min": 0, "age_max": 99,
        "income": ["저소득", "중간"],
        "household": ["1인 가구", "부모와 거주", "기타"],
        "summary": "교내·외 근로를 하면서 장학금을 받는 제도로, 학업과 생활비 마련을 동시에 지원.",
        "how": "한국장학재단에서 학기별 신청 후 대학에서 선발",
        "link": "https://www.kosaf.go.kr",
    },
    {
        "name": "청년 마음건강 지원사업",
        "category": "건강·심리",
        "target_status": ["대학생", "취업준비생", "직장인", "기타"],
        "age_min": 19, "age_max": 34,
        "income": ["저소득", "중간", "해당없음/모름"],
        "household": ["1인 가구", "부모와 거주", "기타"],
        "summary": "청년에게 전문 심리상담 서비스를 일정 횟수 바우처 형태로 지원.",
        "how": "복지로 또는 행정복지센터에서 신청",
        "link": "https://www.bokjiro.go.kr",
    },
    {
        "name": "햇살론 유스 (청년 대상 보증부 대출)",
        "category": "금융",
        "target_status": ["대학생", "취업준비생", "직장인"],
        "age_min": 19, "age_max": 34,
        "income": ["저소득", "중간"],
        "household": ["1인 가구", "부모와 거주", "기타"],
        "summary": "금융 이력이 부족한 청년에게 낮은 금리로 생활자금을 빌려주는 정책 서민금융 상품.",
        "how": "서민금융진흥원 앱에서 보증 신청 후 협약 은행에서 대출 실행",
        "link": "https://www.kinfa.or.kr",
    },
]

CATEGORIES = sorted({w["category"] for w in WELFARE_DATA})


# ─────────────────────────────────────────────
# 추천 로직 (규칙 기반 필터링)
# ─────────────────────────────────────────────
def recommend(age, status, income, household, categories):
    results = []
    for w in WELFARE_DATA:
        if not (w["age_min"] <= age <= w["age_max"]):
            continue
        if status not in w["target_status"]:
            continue
        # 소득을 '해당없음/모름'으로 고르면 소득 조건은 패스시켜 줌
        if income != "해당없음/모름" and income not in w["income"]:
            continue
        if household not in w["household"]:
            continue
        if categories and w["category"] not in categories:
            continue
        results.append(w)
    return results


# ─────────────────────────────────────────────
# 사이드바: 서비스 소개 + API 키 입력
# ─────────────────────────────────────────────
with st.sidebar:
    st.title("🏠 복지랑")
    st.markdown(
        "정부·지자체 복지 혜택은 여러 사이트에 흩어져 있고 용어도 어렵습니다.\n\n"
        "**복지랑**은 내 상황(나이, 신분, 소득, 가구 형태)을 입력하면 "
        "받을 가능성이 있는 복지 제도를 한 번에 정리해 주는 서비스입니다."
    )
    st.divider()
    st.subheader("🔑 AI 챗봇 설정 (선택)")
    api_key_input = st.text_input(
        "Gemini API 키",
        type="password",
        help="aistudio.google.com 에서 무료 발급. 입력하지 않아도 '맞춤 복지 찾기'는 정상 동작합니다.",
    )
    # 배포 시 Secrets에 저장된 키가 있으면 우선 사용
    api_key = api_key_input or st.secrets.get("GEMINI_API_KEY", "")
    st.caption("⚠️ 본 서비스의 제도 정보는 학습 과제용 예시 데이터이며, 정확한 조건은 공식 사이트에서 확인하세요.")

# ─────────────────────────────────────────────
# 메인 화면
# ─────────────────────────────────────────────
st.title("🏠 복지랑 — 내 상황에 맞는 복지 혜택 찾기")
st.markdown("흩어져 있는 복지 정보, 어려운 행정 용어 때문에 놓치고 있는 혜택은 없을까요? **내 조건을 선택하면 바로 알려드립니다.**")

tab1, tab2 = st.tabs(["🔍 맞춤 복지 찾기", "💬 AI 복지 상담 챗봇"])

# ═════════════════════════════════════════════
# 탭 1: 규칙 기반 맞춤 추천
# ═════════════════════════════════════════════
with tab1:
    st.subheader("내 상황 입력하기")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        age = st.number_input("나이 (만 나이)", min_value=15, max_value=80, value=24)
    with col2:
        status = st.selectbox("현재 신분", ["대학생", "취업준비생", "직장인", "기타"])
    with col3:
        income = st.selectbox(
            "가구 소득 수준",
            ["저소득", "중간", "해당없음/모름"],
            help="대략적인 체감 수준으로 선택하세요. '해당없음/모름'을 고르면 소득 조건 없이 검색합니다.",
        )
    with col4:
        household = st.selectbox("가구 형태", ["1인 가구", "부모와 거주", "기타"])

    categories = st.multiselect(
        "관심 분야 (선택 안 하면 전체에서 검색)",
        CATEGORIES,
    )

    if st.button("🔍 나에게 맞는 복지 찾기", type="primary", use_container_width=True):
        results = recommend(age, status, income, household, categories)
        st.divider()

        if not results:
            st.warning("조건에 맞는 제도를 찾지 못했어요. 소득 수준을 '해당없음/모름'으로 바꾸거나 관심 분야를 비워서 다시 검색해 보세요.")
        else:
            st.success(f"✅ 총 **{len(results)}개**의 제도를 찾았습니다!")
            for w in results:
                with st.expander(f"**[{w['category']}] {w['name']}**", expanded=True):
                    st.markdown(f"**📌 어떤 제도인가요?**  \n{w['summary']}")
                    st.markdown(f"**📝 신청 방법**  \n{w['how']}")
                    st.markdown(f"**🔗 공식 사이트:** {w['link']}")

    st.divider()
    st.markdown(
        "##### 📚 복지 정보를 한 번에 볼 수 있는 공식 사이트\n"
        "- 복지로 (보건복지부): https://www.bokjiro.go.kr\n"
        "- 정부24 보조금24: https://www.gov.kr\n"
        "- 온통청년 (청년정책 통합): https://www.youthcenter.go.kr"
    )

# ═════════════════════════════════════════════
# 탭 2: Gemini 챗봇
# ═════════════════════════════════════════════
with tab2:
    st.subheader("💬 복지 상담 챗봇")
    st.markdown("궁금한 점을 자연스럽게 물어보세요. 예: *\"저는 25살 자취하는 취준생인데 월세 지원 받을 수 있나요?\"*")

    if not api_key:
        st.info("👈 왼쪽 사이드바에 Gemini API 키를 입력하면 챗봇이 활성화됩니다. (키가 없어도 '맞춤 복지 찾기' 탭은 사용 가능)")
    else:
        # 대화 기록 초기화
        if "messages" not in st.session_state:
            st.session_state.messages = []

        # 기존 대화 출력
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        user_input = st.chat_input("복지 관련 질문을 입력하세요...")

        if user_input:
            st.session_state.messages.append({"role": "user", "content": user_input})
            with st.chat_message("user"):
                st.markdown(user_input)

            # 챗봇이 참고할 복지 데이터 컨텍스트 구성
            context_lines = []
            for w in WELFARE_DATA:
                context_lines.append(
                    f"- {w['name']} [{w['category']}] | 대상: {', '.join(w['target_status'])}, "
                    f"나이 {w['age_min']}~{w['age_max']}세, 소득: {', '.join(w['income'])} | "
                    f"내용: {w['summary']} | 신청: {w['how']} | 링크: {w['link']}"
                )
            context = "\n".join(context_lines)

            system_prompt = (
                "당신은 한국의 복지 제도를 쉽게 설명해 주는 친절한 복지 상담사 '복지랑'입니다.\n"
                "아래의 복지 제도 목록을 참고하여 사용자의 상황에 맞는 제도를 추천하고, "
                "어려운 행정 용어는 쉬운 말로 풀어서 설명하세요.\n"
                "정확한 지원 금액이나 세부 조건은 변동될 수 있으므로, 반드시 공식 사이트 확인을 안내하세요.\n"
                "목록에 없는 제도를 물어보면 아는 범위에서 답하되, 복지로(bokjiro.go.kr)나 "
                "온통청년(youthcenter.go.kr) 같은 공식 채널을 함께 안내하세요.\n\n"
                f"[복지 제도 목록]\n{context}"
            )

            try:
                from google import genai
                from google.genai import types

                client = genai.Client(api_key=api_key)

                # 이전 대화를 포함해 전달
                history = []
                for m in st.session_state.messages:
                    role = "user" if m["role"] == "user" else "model"
                    history.append(types.Content(role=role, parts=[types.Part(text=m["content"])]))

                with st.chat_message("assistant"):
                    with st.spinner("답변을 생각하는 중..."):
                        response = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=history,
                            config=types.GenerateContentConfig(
                                system_instruction=system_prompt,
                                temperature=0.7,
                            ),
                        )
                        answer = response.text
                        st.markdown(answer)

                st.session_state.messages.append({"role": "assistant", "content": answer})

            except Exception as e:
                err_msg = str(e)
                if "429" in err_msg or "RESOURCE_EXHAUSTED" in err_msg:
                    st.error("⏳ 무료 사용 한도에 도달했어요. 1분 정도 기다렸다가 다시 시도해 주세요.")
                elif "API key" in err_msg or "401" in err_msg or "403" in err_msg or "INVALID" in err_msg.upper():
                    st.error("🔑 API 키가 올바르지 않은 것 같아요. 사이드바에서 키를 다시 확인해 주세요.")
                else:
                    st.error(f"오류가 발생했어요: {err_msg}")

        if st.session_state.get("messages"):
            if st.button("🗑️ 대화 초기화"):
                st.session_state.messages = []
                st.rerun()
