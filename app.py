import warnings
warnings.filterwarnings("ignore")

import streamlit as st
import pandas as pd
import joblib
import plotly.graph_objects as go

# ── 페이지 설정 ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="에너지 소비량 예측 시스템",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── 커스텀 CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* 전체 배경 */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    color: #e0e0e0;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1a1a3e 0%, #0d0d2b 100%);
    border-right: 1px solid #3a3a6a;
}
/* 헤더 히어로 */
.hero-box {
    background: linear-gradient(135deg, #1e3a5f 0%, #0a2540 50%, #1b2838 100%);
    border: 1px solid #2e6da4;
    border-radius: 16px;
    padding: 2.5rem 3rem;
    margin-bottom: 1.5rem;
    text-align: center;
    box-shadow: 0 8px 32px rgba(46, 109, 164, 0.3);
}
.hero-title {
    font-size: 2.8rem;
    font-weight: 800;
    background: linear-gradient(90deg, #00d4ff, #7b2ff7, #00d4ff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-size: 200%;
    animation: shimmer 3s infinite;
}
@keyframes shimmer {
    0%   { background-position: 0% }
    100% { background-position: 200% }
}
.hero-sub {
    color: #d0e8f8;
    font-size: 1rem;
    margin-top: 0.5rem;
}
/* 지표 카드 */
.metric-card {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 14px;
    padding: 1.4rem 1.2rem;
    text-align: center;
    backdrop-filter: blur(10px);
    transition: transform .2s, box-shadow .2s;
}
.metric-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 28px rgba(0,212,255,0.2);
}
.metric-icon  { font-size: 2.2rem; }
.metric-label { font-size: 0.78rem; color: #d0e8f8; margin: 0.4rem 0 0.2rem; letter-spacing: .06em; text-transform: uppercase; }
.metric-value { font-size: 1.9rem; font-weight: 700; color: #00d4ff; }
.metric-unit  { font-size: 0.8rem; color: #d0e8f8; }
/* 결과 섹션 타이틀 */
.section-title {
    font-size: 1.15rem;
    font-weight: 700;
    color: #00d4ff;
    border-left: 4px solid #7b2ff7;
    padding-left: 0.7rem;
    margin: 1.4rem 0 0.8rem;
}
/* 절약 효과 바 */
.saving-bar-wrap {
    background: rgba(255,255,255,0.07);
    border-radius: 8px;
    padding: 1.1rem 1.4rem;
    margin-bottom: 0.7rem;
}
/* 사이드바 라벨 */
.sidebar-label {
    font-size: 0.82rem;
    color: #d0e8f8;
    margin-bottom: 0.2rem;
    letter-spacing: .05em;
}
/* info 박스 */
.info-box {
    background: rgba(0, 212, 255, 0.07);
    border: 1px solid rgba(0, 212, 255, 0.25);
    border-radius: 10px;
    padding: 0.9rem 1.1rem;
    font-size: 0.85rem;
    color: #e8f6ff;
}
/* 누진구간 뱃지 */
.badge-green  { background:#1a4731; color:#4ade80; padding:2px 10px; border-radius:99px; font-size:.78rem; font-weight:600; }
.badge-yellow { background:#432f0a; color:#facc15; padding:2px 10px; border-radius:99px; font-size:.78rem; font-weight:600; }
.badge-red    { background:#4a1515; color:#f87171; padding:2px 10px; border-radius:99px; font-size:.78rem; font-weight:600; }
/* 입력 필드 텍스트 */
[data-testid="stNumberInput"] input,
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
    color: #f0f4ff !important;
    background: rgba(15, 15, 50, 0.85) !important;
    border: 1px solid rgba(0,212,255,0.3) !important;
}
[data-baseweb="input"] input,
[data-baseweb="textarea"] textarea {
    color: #f0f4ff !important;
    background: rgba(15, 15, 50, 0.85) !important;
}
/* h1~h3 heading (사이드바 포함) */
h1, h2, h3, h4 {
    color: #f0f4ff !important;
}
/* 위젯 라벨 (number_input, slider 등 제목) */
label, [data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] span {
    color: #f0f4ff !important;
}
/* 슬라이더 값·텍스트 */
[data-testid="stSlider"] p,
[data-testid="stSlider"] span,
[data-testid="stSlider"] div {
    color: #f0f4ff !important;
}
/* 사이드바 일반 텍스트 */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label {
    color: #f0f4ff !important;
}
/* st.metric 레이블·값·델타 */
[data-testid="stMetricLabel"] p,
[data-testid="stMetricLabel"] span {
    color: #d0e8f8 !important;
}
[data-testid="stMetricValue"] {
    color: #ffffff !important;
}
/* st.caption */
[data-testid="stCaptionContainer"] p,
.stCaption p {
    color: #c0d8ee !important;
}
/* 일반 p 태그 (본문) */
[data-testid="stAppViewContainer"] p {
    color: #f0f4ff;
}
/* 탭 스타일 덮어쓰기 */
[data-testid="stTabs"] button {
    color: #c0d8ee !important;
    font-weight: 600;
}
[data-testid="stTabs"] button[aria-selected="true"] {
    color: #00d4ff !important;
    border-bottom: 2px solid #00d4ff !important;
}
</style>
""", unsafe_allow_html=True)


# ── 모델 로드 ─────────────────────────────────────────────────────────────────
@st.cache_resource
def load_model():
    return joblib.load("Energyconsumption_model.pkl")

model = load_model()


# ── 핵심 함수 ─────────────────────────────────────────────────────────────────
def 전기요금_계산(kwh: float) -> int:
    기본료 = 910 if kwh <= 200 else (1600 if kwh <= 400 else 7300)
    if kwh <= 200:
        전력량료 = kwh * 99.3
    elif kwh <= 400:
        전력량료 = 200 * 99.3 + (kwh - 200) * 187.9
    else:
        전력량료 = 200 * 99.3 + 200 * 187.9 + (kwh - 400) * 307.3
    계 = 기본료 + 전력량료 + kwh * 9 + kwh * 5
    return round(계 * 1.137)   # 부가세 10% + 전력기금 3.7%


def 동_전체_요금(월_소비량: float, 인원: float):
    세대수 = max(round(인원 / 2.5), 1)
    세대당_소비 = 월_소비량 / 세대수
    세대당_요금 = 전기요금_계산(세대당_소비)
    return 세대당_요금 * 세대수, 세대당_요금, 세대당_소비, 세대수


def 탄소_환산(kwh: float):
    co2 = kwh * 0.459
    return co2, co2 / 6.6


def 예측(sqft, occupant, appliance):
    df = pd.DataFrame([[sqft, occupant, appliance]],
                      columns=['건물면적', '거주인원수', '사용가전수'])
    return model.predict(df)[0]


# ── 사이드바 ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding:1rem 0 1.5rem;'>
        <div style='font-size:2.5rem;'>⚡</div>
        <div style='font-size:1.1rem; font-weight:700; color:#00d4ff;'>입력 정보</div>
        <div style='font-size:0.78rem; color:#d0e8f8; margin-top:0.2rem;'>아래 값을 조정하면 실시간으로 결과가 업데이트됩니다</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    footage = st.number_input(
        "🏠 건물 면적 (평)", min_value=1.0,
        value=197.0, step=1.0,
        help="1평 = 약 35.58 ft²",
    )
    occupant = st.number_input(
        "👥 거주 인원수 (명)", min_value=1.0,
        value=249.0, step=1.0,
    )
    appliance = st.number_input(
        "📱 사용 가전수 (개)", min_value=1.0,
        value=10.0, step=1.0,
    )

    st.markdown("---")
    st.markdown("<div style='font-size:1rem; font-weight:700; color:#00d4ff; margin:0.3rem 0 0.5rem;'>⚡ 절약 시뮬레이션</div>", unsafe_allow_html=True)
    감소_가전수 = st.slider(
        "가전 감소 대수", min_value=1, max_value=int(appliance),
        value=min(2, int(appliance)), step=1,
    )

    st.markdown("---")
    st.markdown("""
    <div class='info-box'>
    📌 <b>전기요금 기준</b><br>
    한국전력공사 주택용 전력(저압)<br>
    누진 3구간 적용 · 부가세+전력기금 포함
    </div>
    """, unsafe_allow_html=True)


# ── 계산 ──────────────────────────────────────────────────────────────────────
sqft = footage * 35.58
월_소비량 = 예측(sqft, occupant, appliance)
동요금, 세대당_요금, 세대당_소비, 세대수 = 동_전체_요금(월_소비량, occupant)
co2, 나무 = 탄소_환산(월_소비량)

절약_소비량 = 예측(sqft, occupant, appliance - 감소_가전수)
절약_동요금 = 동_전체_요금(절약_소비량, occupant)[0]
소비_절감 = 월_소비량 - 절약_소비량
요금_절감 = 동요금 - 절약_동요금
감소율 = (소비_절감 / 월_소비량) * 100 if 월_소비량 > 0 else 0


# ── 헤더 ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-box">
    <div class="hero-title">⚡ 에너지 소비량 예측 시스템</div>
    <div class="hero-sub">AI 기반 건물 에너지 분석 · 전기요금 · 탄소배출 · 절약 시뮬레이션</div>
</div>
""", unsafe_allow_html=True)


# ── 핵심 지표 카드 4개 ────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-icon">⚡</div>
        <div class="metric-label">월 예측 소비량 (동 전체)</div>
        <div class="metric-value">{월_소비량:,.0f}</div>
        <div class="metric-unit">kWh / 월</div>
    </div>""", unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-icon">💰</div>
        <div class="metric-label">동 전체 월 요금</div>
        <div class="metric-value">{동요금/10000:,.1f}만</div>
        <div class="metric-unit">원 / 월</div>
    </div>""", unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-icon">🌿</div>
        <div class="metric-label">월 탄소배출 (동 전체)</div>
        <div class="metric-value">{co2:,.0f}</div>
        <div class="metric-unit">kg CO₂</div>
    </div>""", unsafe_allow_html=True)

with c4:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-icon">🌳</div>
        <div class="metric-label">흡수 필요 나무</div>
        <div class="metric-value">{나무:,.0f}</div>
        <div class="metric-unit">그루 (1년 기준)</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)


# ── 탭 ───────────────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(
    ["📊 세대별 분석", "💡 절약 시뮬레이션", "🌍 탄소 분석"]
)


# ──────────────────────────────────────────────────────────────────────────────
# 탭 1: 세대별 분석
# ──────────────────────────────────────────────────────────────────────────────
with tab1:
    left, right = st.columns([1.1, 1])

    with left:
        st.markdown("<div class='section-title'>세대별 상세 분석</div>", unsafe_allow_html=True)

        info_rows = [
            ("🏠 건물 면적", f"{footage:.0f} 평  ({sqft:,.0f} ft²)"),
            ("👥 거주 인원", f"{occupant:.0f} 명"),
            ("🏘️ 추정 세대수", f"약 {세대수} 세대"),
            ("📱 사용 가전", f"{appliance:.0f} 개"),
            ("⚡ 세대당 월 소비", f"{세대당_소비:,.1f} kWh"),
            ("💰 세대당 월 요금", f"{세대당_요금:,} 원"),
            ("🏢 동 전체 월 요금", f"{동요금:,} 원"),
        ]
        for label, val in info_rows:
            col_a, col_b = st.columns([1, 1.2])
            col_a.markdown(f"<span style='color:#d0e8f8;font-size:.88rem;'>{label}</span>", unsafe_allow_html=True)
            col_b.markdown(f"<span style='font-weight:600;'>{val}</span>", unsafe_allow_html=True)

    with right:
        st.markdown("<div class='section-title'>전기요금 구성</div>", unsafe_allow_html=True)

        kwh = 세대당_소비
        기본료 = 910 if kwh <= 200 else (1600 if kwh <= 400 else 7300)
        if kwh <= 200:
            전력량료 = kwh * 99.3
        elif kwh <= 400:
            전력량료 = 200 * 99.3 + (kwh - 200) * 187.9
        else:
            전력량료 = 200 * 99.3 + 200 * 187.9 + (kwh - 400) * 307.3
        기후료 = kwh * 9
        연료비 = kwh * 5
        계 = 기본료 + 전력량료 + 기후료 + 연료비
        부가세 = 계 * 0.10
        전력기금 = 계 * 0.037

        labels = ["기본료", "전력량료", "기후환경료", "연료비조정액", "부가세", "전력기금"]
        values = [기본료, 전력량료, 기후료, 연료비, 부가세, 전력기금]
        colors = ["#00d4ff", "#7b2ff7", "#22c55e", "#f59e0b", "#f87171", "#e879f9"]

        fig = go.Figure(go.Pie(
            labels=labels, values=values,
            hole=0.55,
            marker=dict(colors=colors, line=dict(color="#0d0d2b", width=2)),
            textinfo="percent",
            textfont=dict(size=12),
        ))
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e0e0e0"),
            legend=dict(font=dict(size=11), bgcolor="rgba(0,0,0,0)"),
            margin=dict(t=10, b=10, l=10, r=10),
            height=300,
            annotations=[dict(
                text=f"세대당<br><b>{세대당_요금:,}원</b>",
                x=0.5, y=0.5, font_size=13, showarrow=False, font_color="#e0e0e0",
            )],
        )
        st.plotly_chart(fig, use_container_width=True)



# ──────────────────────────────────────────────────────────────────────────────
# 탭 2: 절약 시뮬레이션
# ──────────────────────────────────────────────────────────────────────────────
with tab2:
    st.markdown("<div class='section-title'>가전 절감 시뮬레이션</div>", unsafe_allow_html=True)

    sc1, sc2 = st.columns(2)

    with sc1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">🔌</div>
            <div class="metric-label">가전 {감소_가전수}개 줄이면 — 소비량 절감</div>
            <div class="metric-value">{소비_절감:,.1f}</div>
            <div class="metric-unit">kWh / 월  ({감소율:.1f}% ↓)</div>
        </div>""", unsafe_allow_html=True)

    with sc2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">💸</div>
            <div class="metric-label">가전 {감소_가전수}개 줄이면 — 요금 절감</div>
            <div class="metric-value">{요금_절감/10000:,.1f}만</div>
            <div class="metric-unit">원 / 월 (동 전체 기준)</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # 현재 vs 절약 비교 바차트
    fig_bar = go.Figure()
    fig_bar.add_trace(go.Bar(
        name="현재",
        x=["월 소비량 (kWh)", "월 요금 (만원)"],
        y=[월_소비량, 동요금 / 10000],
        marker_color="#7b2ff7",
        text=[f"{월_소비량:,.0f} kWh", f"{동요금/10000:,.1f}만"],
        textposition="outside", textfont=dict(color="#e0e0e0"),
    ))
    fig_bar.add_trace(go.Bar(
        name=f"가전 {감소_가전수}개 절감 후",
        x=["월 소비량 (kWh)", "월 요금 (만원)"],
        y=[절약_소비량, 절약_동요금 / 10000],
        marker_color="#00d4ff",
        text=[f"{절약_소비량:,.0f} kWh", f"{절약_동요금/10000:,.1f}만"],
        textposition="outside", textfont=dict(color="#e0e0e0"),
    ))
    fig_bar.update_layout(
        barmode="group",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e0e0e0"),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
        yaxis=dict(gridcolor="rgba(255,255,255,0.08)"),
        xaxis=dict(gridcolor="rgba(0,0,0,0)"),
        height=320, margin=dict(t=30, b=20),
    )
    st.plotly_chart(fig_bar, use_container_width=True)

    # 연간 환산
    st.markdown("<div class='section-title'>연간 환산 효과</div>", unsafe_allow_html=True)
    a1, a2, a3 = st.columns(3)
    a1.metric("연간 소비량 절감", f"{소비_절감*12:,.0f} kWh")
    a2.metric("연간 요금 절감", f"{요금_절감*12/10000:,.1f} 만원")
    a3.metric("연간 CO₂ 절감", f"{소비_절감*12*0.459:,.0f} kg")

    # 절약률 프로그레스
    st.markdown("<div class='section-title'>절약률 프로그레스</div>", unsafe_allow_html=True)
    st.progress(min(감소율 / 100, 1.0))
    st.caption(f"현재 절약률: {감소율:.1f}%")


# ──────────────────────────────────────────────────────────────────────────────
# 탭 3: 탄소 분석
# ──────────────────────────────────────────────────────────────────────────────
with tab3:
    st.markdown("<div class='section-title'>탄소배출 상세 분석</div>", unsafe_allow_html=True)

    ec1, ec2, ec3 = st.columns(3)
    ec1.metric("월 CO₂ 배출", f"{co2:,.1f} kg")
    ec2.metric("연간 CO₂ 배출", f"{co2*12/1000:,.2f} 톤")
    ec3.metric("흡수 필요 나무", f"{나무:,.0f} 그루")

    st.markdown("<br>", unsafe_allow_html=True)

    # 월별 배출 추이 (계절 시뮬레이션)
    st.markdown("<div class='section-title'>계절별 CO₂ 배출 시뮬레이션 (±20% 계절 변동 가정)</div>", unsafe_allow_html=True)
    months = ["1월", "2월", "3월", "4월", "5월", "6월",
              "7월", "8월", "9월", "10월", "11월", "12월"]
    seasonal = [1.20, 1.15, 0.95, 0.85, 0.90, 1.05,
                1.20, 1.20, 0.95, 0.85, 0.90, 1.10]
    co2_monthly = [co2 * s for s in seasonal]

    season_notes = [
        "한겨울 — 난방(보일러·전기장판) 최대 가동",
        "겨울 후반 — 난방 수요 여전히 높음",
        "환절기 — 냉·난방 모두 줄어드는 시기",
        "봄 — 냉·난방 최소, 연중 소비 가장 낮음",
        "늦봄 — 소폭 증가, 냉방 준비 시작",
        "초여름 — 에어컨 가동 시작",
        "한여름 — 에어컨 풀가동, 소비 최고조",
        "한여름 — 열대야로 밤에도 냉방 지속",
        "초가을 — 냉방 수요 급감",
        "가을 — 연중 소비 최저 구간",
        "늦가을 — 난방 서서히 재가동",
        "초겨울 — 난방 본격 증가",
    ]
    st.markdown("""
    <div style='display:grid; grid-template-columns:repeat(4,1fr); gap:6px; margin-bottom:1rem;'>
    """ + "".join([
        f"<div style='background:rgba(255,255,255,0.05);border-radius:8px;padding:6px 10px;'>"
        f"<span style='color:#00d4ff;font-weight:700;font-size:.82rem;'>{m}</span>"
        f"<span style='color:#d0e8f8;font-size:.75rem;'> ×{s}</span>"
        f"<div style='color:#c0d8ee;font-size:.72rem;margin-top:2px;'>{n}</div></div>"
        for m, s, n in zip(months, seasonal, season_notes)
    ]) + "</div>", unsafe_allow_html=True)

    fig_co2 = go.Figure()
    fig_co2.add_trace(go.Scatter(
        x=months, y=co2_monthly, mode="lines+markers",
        line=dict(color="#22c55e", width=2.5),
        marker=dict(size=8, color="#22c55e"),
        fill="tozeroy", fillcolor="rgba(34,197,94,0.1)",
        name="CO₂ (kg)",
    ))
    fig_co2.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e0e0e0"),
        yaxis=dict(title="CO₂ (kg)", gridcolor="rgba(255,255,255,0.08)"),
        xaxis=dict(gridcolor="rgba(0,0,0,0)"),
        height=300, margin=dict(t=20, b=20),
    )
    st.plotly_chart(fig_co2, use_container_width=True)

    # 비교 맥락
    st.markdown("<div class='section-title'>비교 맥락</div>", unsafe_allow_html=True)
    ctx1, ctx2, ctx3 = st.columns(3)
    with ctx1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">✈️</div>
            <div class="metric-label">서울→뉴욕 왕복 비행 (1인 약 2,000 kg CO₂)</div>
            <div class="metric-value">{co2*12/2000:.1f}회</div>
            <div class="metric-unit">연간 등가</div>
        </div>""", unsafe_allow_html=True)
    with ctx2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">🚗</div>
            <div class="metric-label">승용차 주행 거리 (0.21 kg CO₂/km)</div>
            <div class="metric-value">{co2*12/0.21/10000:.1f}만</div>
            <div class="metric-unit">km / 연간</div>
        </div>""", unsafe_allow_html=True)
    with ctx3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">🌳</div>
            <div class="metric-label">소나무가 흡수 (1그루 6.6 kg CO₂/년)</div>
            <div class="metric-value">{나무*12:.0f}</div>
            <div class="metric-unit">그루 (연간 기준)</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    co2_절감_월 = 소비_절감 * 0.459
    co2_절감_연 = co2_절감_월 * 12
    st.markdown(f"""
    <div style='
        background: linear-gradient(135deg, rgba(34,197,94,0.15), rgba(0,212,255,0.1));
        border: 1px solid rgba(34,197,94,0.4);
        border-radius: 14px;
        padding: 1.4rem 2rem;
        text-align: center;
    '>
        <div style='font-size:1.6rem; margin-bottom:0.4rem;'>🌍</div>
        <div style='font-size:1.05rem; font-weight:700; color:#4ade80; margin-bottom:0.5rem;'>
            가전 {감소_가전수}개만 줄여도 연간 <span style='color:#00d4ff;'>{co2_절감_연:,.0f} kg</span> CO₂가 사라집니다
        </div>
        <div style='font-size:0.88rem; color:#d0e8f8; line-height:1.6;'>
            소나무 <b style='color:#4ade80;'>{co2_절감_연/6.6:.0f}그루</b>를 심은 것과 같은 효과 —
            작은 실천이 지구에 큰 힘이 됩니다.
        </div>
    </div>
    """, unsafe_allow_html=True)


# ── 푸터 ──────────────────────────────────────────────────────────────────────
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("""
<hr style='border-color:rgba(255,255,255,0.08);'>
<div style='text-align:center; color:#a0bcd0; font-size:0.78rem; padding:0.5rem 0;'>
    ⚡ Energy Consumption Prediction System &nbsp;|&nbsp;
    전기요금: 한국전력공사 주택용(저압) 기준 &nbsp;|&nbsp;
    탄소계수: 전력통계정보시스템 0.459 kg CO₂/kWh
</div>
""", unsafe_allow_html=True)
