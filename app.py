
import streamlit as st

# 網站基本設定
st.set_page_config(
    page_title="初級大人保險交戰守則",
    page_icon="🛡️",
    layout="wide"
)

# 側邊導覽列
st.sidebar.title("初級大人保險交戰守則")

page = st.sidebar.radio(
    "探索網站",
    [
        "首頁",
        "保險種類介紹",
        "保險術語辭典",
        "保險條款白話解析",
        "生活情境指南",
        "關於我們"
    ]
)

# 首頁
if page == "首頁":

    st.title("初級大人保險交戰守則")
    st.subheader("成為大人的第一步，從看懂保險開始。")

    st.write(
        "專為社會新鮮人設計的保險知識平台，"
        "幫助你理解複雜的保險條款與專業術語。"
    )

    col1, col2 = st.columns(2)

    with col1:
        st.info("🩹 意外險")
        st.info("🏥 醫療險")

    with col2:
        st.info("📋 重大傷病險")
        st.info("🛵 汽機車保險")

# 保險種類介紹
elif page == "保險種類介紹":

    st.title("保險種類介紹")

    category = st.selectbox(
        "選擇想了解的保險",
        ["意外險", "醫療險", "重大傷病險", "汽機車保險"]
    )

    st.subheader(category)
    st.write("正式資料整理中")

# 保險術語辭典
elif page == "保險術語辭典":

    st.title("保險術語辭典")

    keyword = st.text_input("輸入想查詢的保險術語")

    # 暫時使用測試資料
    terms = {
        "保費": "為取得保險保障而支付的費用。",
        "保險金": "符合保單約定條件時，由保險公司給付的金額。",
        "除外責任": "保單約定不予保障的特定情況。"
    }

    st.caption("目前為功能測試資料")

    for term, explanation in terms.items():
        if keyword in term or keyword in explanation:
            with st.expander(term):
                st.write(explanation)

# 保險條款白話解析
elif page == "保險條款白話解析":

    st.title("保險條款白話解析")
    clause = st.text_area("輸入想了解的保險條款")

    if st.button("開始分析"):
        st.info("文字分析功能建置中")

# 生活情境指南
elif page == "生活情境指南":

    st.title("生活情境指南")

    situation = st.selectbox(
        "選擇你的生活情境",
        [
            "剛開始工作",
            "騎機車上下班",
            "因疾病住院",
            "發生交通事故"
        ]
    )

    st.subheader(situation)
    st.write("情境資料整理中")

# 關於我們
elif page == "關於我們":

    st.title("關於我們")

    st.write(
        "我們希望透過資訊科技與文字分析，"
        "降低年輕族群理解保險資訊的門檻。"
    )

    st.caption("本網站為學生專題，實際保障以正式保單條款為準。")
