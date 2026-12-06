# ==========================================================
# 初級大人保險交戰守則｜Streamlit 網站主程式
# 資料在 data/；文字分析在 engine.py；美編在 style.css
# ==========================================================
from pathlib import Path
import html
import pandas as pd
import streamlit as st
from engine import load, parts, normalize, lookup_terms, risk_matches, extract, rank_clauses

# 01｜網站基本設定與資料庫讀取
st.set_page_config(page_title='初級大人保險交戰守則',page_icon='🛡️',layout='wide')
st.markdown('<style>'+ (Path(__file__).parent/'style.css').read_text(encoding='utf-8')+'</style>',unsafe_allow_html=True)
# 資料庫讀取與錯誤檢查
try:
    knowledge = load('insurance_types')
    glossary = load('glossary')
    synonyms = load('synonyms')
    scenarios = load('scenarios')
    clauses = load('clauses')

except Exception as e:
    st.error("資料庫讀取失敗")
    st.exception(e)
    st.stop()
PAGES=['首頁','保險新手村','大人該保什麼？','保險人話翻譯機','保單解碼器','出事了！我的保單有用嗎？']
DESCS=['從零開始認識四大保險','探索與自己生活相關的保險','專業術語與相似詞彙解析','拆解複雜的保險條款','描述發生的事情，查詢可能相關的保障及條款。']
COLORS=['#e8efe4','#f6ecd2','#f2e7dc','#e5e9f3','#f6d578']
EXAMPLE='我昨天騎機車上班時摔倒，手骨折，有開刀，但沒有住院，機車也撞壞了。'

def go(page): st.session_state['navigation']=page

def heading(n,title,desc):
    st.markdown(f'<div class="section-label">CHAPTER {n} · ADULTING 101</div>',unsafe_allow_html=True)
    st.title(title); st.write(desc)

def source(r):
    if r.get('來源'): st.caption('來源：'+r['來源'])

def show_term(r, compare=True):
    st.subheader(r['術語']); st.markdown('**白話翻譯**'); st.write(r['白話解釋'])
    st.markdown('**舉個例子**'); st.write(r['生活範例'])
    st.caption('相關保險：'+r['相關保險'])
    if r.get('注意事項'): st.info(r['注意事項'])
    if compare:
        others=glossary[glossary['術語'].isin(parts(r.get('相似詞彙','')))]
        if not others.empty:
            st.markdown('**容易混淆的詞彙**')
            st.table(pd.DataFrame([{'術語':r['術語'],'差異':r['白話解釋']}]+[{'術語':o['術語'],'差異':o['白話解釋']} for o in others.to_dict('records')]))
    source(r)

def detail(r):
    with st.container(border=True):
        st.subheader(r['保險種類']); st.write(r['一句話'])
        st.markdown('**主要保障什麼？**'); st.write(r['保障內容'])
        st.markdown('**常見生活情境**'); st.write(r['生活情境'])
        st.markdown('**細分保障類型**'); st.write('、'.join(parts(r['細分類型'])))
        st.markdown('**必懂專業術語**'); st.write('、'.join(parts(r['專業術語'])))
        st.markdown('**常見迷思**'); st.write(r['常見誤解']); st.info(r['注意事項']); source(r)

def privacy(): st.caption('請勿輸入姓名、身分證字號、保單號碼或可識別個人的醫療資料。')

# 02｜導覽選單
with st.sidebar:
    st.title('初級大人'); st.caption('保險交戰守則 · ADULTING 101')
    page=st.radio('探索功能',PAGES,key='navigation',label_visibility='collapsed')
    st.divider(); st.caption('大人的世界很難懂，但保險可以簡單一點。')

# 03｜首頁：五個可操作入口
if page==PAGES[0]:
    st.markdown('<div class="hero"><div class="eyebrow">ADULTING 101 · INSURANCE GUIDE</div><div class="headline">恭喜成為大人！<br><span>但你的保險搞懂了嗎？</span></div><p>從認識保險到看懂保單，陪你解鎖獨立生活的保障知識。</p></div>',unsafe_allow_html=True)
    st.button('開始探索保險 →',type='primary',on_click=go,args=(PAGES[1],))
    st.subheader('你的大人生活攻略')
    for start in [0,2,4]:
        cols=st.columns(2) if start<4 else [st.container()]
        for j,col in enumerate(cols):
            i=start+j
            with col:
                st.markdown(f'<div class="feature" style="background:{COLORS[i]}"><div class="num">0{i+1} / INSURANCE GUIDE</div><h3>{html.escape(PAGES[i+1])}</h3><p>{html.escape(DESCS[i])}</p></div>',unsafe_allow_html=True)
                st.button('前往探索 →',key=f'home{i}',on_click=go,args=(PAGES[i+1],),use_container_width=True)
    st.subheader('四大保險，從生活開始')
    for col,r in zip(st.columns(4),knowledge.to_dict('records')):
        with col:
            st.markdown('**'+r['保險種類']+'**'); st.caption(r['生活情境'])

# 04｜保險新手村
elif page==PAGES[1]:
    heading('01',page,'從生活情境開始，認識四大保險的保障範圍與常見迷思。')
    choice=st.selectbox('想先認識哪一種保險？',knowledge['保險種類'].tolist())
    for r in knowledge[knowledge['保險種類']==choice].to_dict('records'): detail(r)
    if choice=='汽機車保險':
        st.subheader('車險保障對象比較')
        st.table(pd.DataFrame([('強制汽車責任保險','交通事故受害人的傷亡'),('第三人責任險','第三人身體傷害或財物損失的賠償責任'),('超額責任險','符合約定的超額賠償責任'),('車體損失險','符合條件的自己車輛損失'),('駕駛人傷害險','符合條件的駕駛人傷害')],columns=['細分類型','主要介紹內容']))
        st.caption('企劃第7頁；各商品須依完整契約確認。')
    st.button('查詢不懂的術語 →',on_click=go,args=(PAGES[3],))

# 05｜生活風險導引：勾選＋自由文字＋相似度
elif page==PAGES[2]:
    heading('02',page,'解鎖你的大人生活風險，找出值得認識的保險知識。')
    with st.form('risk'):
        st.markdown('**哪些情況符合你目前的生活？（可複選）**')
        selected=[r['生活情境'] for i,r in enumerate(scenarios.to_dict('records')) if st.checkbox(r['生活情境'],key=f'risk{i}')]
        text=st.text_area('也可以用自己的話描述',placeholder='例如：我每天騎車通勤，擔心出車禍要賠償別人。'); privacy()
