import streamlit as st
import pandas as pd

# 별 애니메이션 JS/CSS
STAR_ANIMATION = '''
<style>
.star {
    position: fixed;
    pointer-events: none;
    color: #ffd6fa;
    font-size: 1.5em;
    opacity: 0.8;
    z-index: 9999;
    animation: fall 1.2s linear forwards;
}
@keyframes fall {
    to {
        transform: translateY(100vh) scale(0.7) rotate(30deg);
        opacity: 0;
    }
}
</style>
<script>
document.addEventListener('mousemove', function(e) {
    const star = document.createElement('span');
    star.className = 'star';
    star.innerText = '☆';
    star.style.left = (e.clientX - 8) + 'px';
    star.style.top = (e.clientY - 8) + 'px';
    document.body.appendChild(star);
    setTimeout(() => star.remove(), 1200);
});
</script>
'''

# 분홍색 테마를 위한 CSS
PINK_CSS = '''
<style>
/* 표 헤더 분홍색 */
.stDataFrame thead tr th {
    background-color: #ffe0ef !important;
    color: #c2185b !important;
}
/* 사이드바 헤더 분홍색 */
section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3, section[data-testid="stSidebar"] h4 {
    color: #c2185b !important;
}
/* 주요 텍스트 분홍 강조 */
.pink-title {
    color: #c2185b !important;
    font-weight: bold;
}
</style>
'''

st.set_page_config(layout="wide")

# CSV 파일 읽기
try:
    df = pd.read_csv('경제활동_통합.csv')
    # '계' 행 처리: 첫 번째 '계'만 남기고 나머지 삭제, 첫 번째 '계'는 '전국'으로 변경
    first_gye_idx = df[df['지역'] == '계'].index[0]
    gye_indices = df[df['지역'] == '계'].index.tolist()
    drop_indices = [idx for idx in gye_indices if idx != first_gye_idx]
    df = df.drop(index=drop_indices).reset_index(drop=True)
    df.loc[df['지역'] == '계', '지역'] = '전국'


    # 분홍색 테마 적용
    st.markdown(PINK_CSS, unsafe_allow_html=True)
    st.markdown(STAR_ANIMATION, unsafe_allow_html=True)
    st.markdown('<span class="pink-title">경제활동 데이터</span>', unsafe_allow_html=True)

    # --- 사이드바 ---
    st.sidebar.header('🌸 대시보드 메뉴')
    st.sidebar.markdown('''
<ul style="list-style:none;padding-left:0;">
  <li>📊 <b>경제활동 데이터</b></li>
  <li>🔍 <b>검색</b></li>
  <li>🌟 <b>통계 요약</b></li>
</ul>
''', unsafe_allow_html=True)
    st.sidebar.header('필터 및 요약')
    years = sorted(df['년도'].unique())
    selected_year = st.sidebar.selectbox('연도 선택', years, index=len(years)-1)
    search = st.sidebar.text_input('지역명으로 검색', '')

    # 항상 전체 데이터(엑셀 원본) 표를 메인에 표시
    st.dataframe(df)

    # 검색/연도 필터가 적용된 경우에만 별도 섹션으로 결과와 대시보드 표시
    filtered = False
    if search:
        filtered_df = df[(df['년도'] == selected_year) & (df['지역'].str.contains(search, case=False, na=False))]
        filtered = True
    elif selected_year:
        filtered_df = df[df['년도'] == selected_year]
        filtered = True
    if filtered:
                st.markdown('---')
                st.markdown(f"### 필터 결과 ({len(filtered_df)}개 지역)")
                st.dataframe(filtered_df)
                st.sidebar.markdown(f"**총 {len(filtered_df)}개 지역 데이터**")
                st.sidebar.subheader('주요 통계 요약')
                st.sidebar.write('경제활동인구(천명) 합계:', int(filtered_df['경제활동인구 (천명)'].sum()))
                st.sidebar.write('취업자(천명) 합계:', int(filtered_df['취업자 (천명)'].sum()))
                st.sidebar.write('실업자(천명) 합계:', int(filtered_df['실업자 (천명)'].sum()))
                # --- 메인 대시보드 카드 ---
                st.markdown('''
        <div style="display:flex;gap:1.5em;flex-wrap:wrap;justify-content:center;margin-bottom:1em;">
            <div style="background:#ffe0ef;border-radius:1em;padding:1em 2em;min-width:180px;text-align:center;box-shadow:0 2px 8px #f8bbd0;">
                <div style="font-size:2em;">👩‍💼</div>
                <div style="color:#c2185b;font-weight:bold;">경제활동인구</div>
                <div style="font-size:1.3em;">{:,} 천명</div>
            </div>
            <div style="background:#ffe0ef;border-radius:1em;padding:1em 2em;min-width:180px;text-align:center;box-shadow:0 2px 8px #f8bbd0;">
                <div style="font-size:2em;">💼</div>
                <div style="color:#c2185b;font-weight:bold;">취업자</div>
                <div style="font-size:1.3em;">{:,} 천명</div>
            </div>
            <div style="background:#ffe0ef;border-radius:1em;padding:1em 2em;min-width:180px;text-align:center;box-shadow:0 2px 8px #f8bbd0;">
                <div style="font-size:2em;">😢</div>
                <div style="color:#c2185b;font-weight:bold;">실업자</div>
                <div style="font-size:1.3em;">{:,} 천명</div>
            </div>
        </div>
        '''.format(
                        int(filtered_df['경제활동인구 (천명)'].sum()),
                        int(filtered_df['취업자 (천명)'].sum()),
                        int(filtered_df['실업자 (천명)'].sum())
                ), unsafe_allow_html=True)

except FileNotFoundError:
    st.error("'경제활동_통합.csv' 파일을 찾을 수 없습니다.")
except Exception as e:
    st.error(f"파일을 읽는 중 오류가 발생했습니다: {e}")
