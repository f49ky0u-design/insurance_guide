# ==========================================================
# 初級大人保險交戰守則｜Streamlit 網站主程式
# 資料在 data/；文字分析在 engine.py；美編在 style.css
# ==========================================================
from pathlib import Path
import html
import pandas as pd
import streamlit as st
print("DEBUG: app.py started", flush=True)
from engine import load, parts, normalize, lookup_terms, risk_matches, extract, rank_clauses
print("DEBUG: engine imported", flush=True)
# 01｜網站基本設定與資料庫讀取
st.set_page_config(page_title='初級大人保險交戰守則',page_icon='🛡️',layout='wide',initial_sidebar_state='collapsed')
st.markdown('<style>'+ (Path(__file__).parent/'style.css').read_text(encoding='utf-8')+'</style>',unsafe_allow_html=True)
try:
    knowledge=load('insurance_types'); glossary=load('glossary'); synonyms=load('synonyms'); scenarios=load('scenarios'); clauses=load('clauses')
except (OSError, ValueError, pd.errors.ParserError) as e:
    st.error(f'資料庫無法讀取：{e}')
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

# 02｜頂部導覽：使用 Streamlit 原生按鈕切換頁面
if 'navigation' not in st.session_state:
    st.session_state.navigation = PAGES[0]
page = st.session_state.navigation
st.markdown('<div class="brand">初級大人<span>.</span><small>ADULTING 101 / INSURANCE GUIDE</small></div>', unsafe_allow_html=True)
labels = ['首頁','保險新手村','生活風險','人話翻譯','保單解碼','事故查詢']
with st.container(key='topnav'):
    for col, label, target in zip(st.columns(6), labels, PAGES):
        with col:
            st.button(label, key='nav'+label, type='primary' if page==target else 'secondary', on_click=go, args=(target,), use_container_width=True)
st.markdown('<div class="editorial-rule"></div>', unsafe_allow_html=True)

# 03｜首頁：雜誌風主視覺與五個可操作入口
if page==PAGES[0]:
    st.markdown('''<div class="hero"><div class="hero-copy"><div class="eyebrow">THE ADULTING GUIDE / ISSUE 001</div><div class="headline">大人的世界<br>很難懂。<br><span>但保險可以簡單一點。</span></div><p>從認識保險到看懂保單，陪你解鎖獨立生活的保障知識。</p></div><svg class="hero-art" viewBox="0 0 260 230" aria-hidden="true"><circle cx="130" cy="115" r="100" fill="#dce4d1"/><g transform="rotate(12 130 115)" stroke="#203d33" stroke-width="3" stroke-linecap="round"><rect x="72" y="37" width="116" height="155" rx="8" fill="#fffdf4"/><path d="M91 65h77M91 83h77M91 101h55" fill="none"/><circle cx="130" cy="145" r="29" fill="#f2d16d"/><path d="m115 145 11 11 20-24" fill="none"/></g><path d="M28 38l-10-12m15 4 1-15M229 180l15 7m-21 3 5 15" stroke="#203d33" stroke-width="3" stroke-linecap="round"/></svg></div>''', unsafe_allow_html=True)
    st.button('開始探索保險 →',type='primary',on_click=go,args=(PAGES[1],))
    st.markdown('<div class="editorial-rule"></div><div class="section-label">THE SURVIVAL GUIDE / 01—05</div>',unsafe_allow_html=True)
    st.subheader('你的大人生活攻略')
    for indices, widths in [([0,1],[3,2]),([2,3,4],[1,1,1])]:
        for col,i in zip(st.columns(widths),indices):
            with col:
                st.markdown(f'<div class="feature feature-{i}"><div class="num">0{i+1} / GUIDE <span>↗</span></div><h3>{html.escape(PAGES[i+1])}</h3><p>{html.escape(DESCS[i])}</p></div>',unsafe_allow_html=True)
                st.button('前往探索 →',key=f'home{i}',on_click=go,args=(PAGES[i+1],),use_container_width=True)
    st.markdown('<div class="editorial-rule"></div>',unsafe_allow_html=True)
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
        submit=st.form_submit_button('探索我的生活風險',type='primary')
    if submit:
        matches=risk_matches(selected,text,scenarios,synonyms)
        if not matches: st.info('目前沒有找到明確關聯。試著選擇生活情境或補充描述。')
        else:
            st.subheader('與你的生活相關的保險知識')
            types=list(dict.fromkeys(k for r,_,_ in matches for k in parts(r['相關保險種類'])))
            for r in knowledge[knowledge['保險種類'].isin(types)].to_dict('records'):
                with st.container(border=True):
                    st.subheader(r['保險種類']); st.write(r['一句話']); st.write(r['保障內容'])
                    reasons=[m['風險類型'] for m,_,_ in matches if r['保險種類'] in parts(m['相關保險種類'])]
                    st.caption('關聯風險：'+'、'.join(dict.fromkeys(reasons)))
            st.caption('結果為知識導引，非個人化投保建議。')

# 06｜術語翻譯：單詞、段落與相似詞比較
elif page==PAGES[3]:
    heading('03',page,'看不懂的保險用語，在這裡說人話。')
    a,b,c=st.tabs(['查詢術語','貼上保險文字','相似詞彙比較'])
    with a:
        term=st.selectbox('選擇想了解的保險術語',glossary['術語'].tolist(),index=None,placeholder='例如：實支實付')
        if term: show_term(glossary[glossary['術語']==term].iloc[0].to_dict())
    with b:
        with st.form('terms'):
            text=st.text_area('貼上保險文字',placeholder='例如：本契約實支實付，並依約扣除自負額。'); privacy()
            submit=st.form_submit_button('幫我翻譯',type='primary')
        if submit:
            matches=lookup_terms(text,glossary)
            if not matches: st.info('尚未辨識到資料庫中的術語，可以嘗試其他詞彙。')
            for r in matches:
                with st.container(border=True): show_term(r)
    with c:
        options=glossary['術語'].tolist()
        first=st.selectbox('詞彙 A',options,key='a'); second=st.selectbox('詞彙 B',options,index=min(1,len(options)-1),key='b')
        st.table(glossary[glossary['術語'].isin([first,second])][['術語','白話解釋','生活範例','注意事項']].set_index('術語'))

# 07｜保單解碼器：原文、規則擷取及人工核對解釋
elif page==PAGES[4]:
    heading('04',page,'拆解保險條款，找出必須注意的條件與限制。')
    mode=st.radio('條款來源',['網站資料庫條款','自行貼上條款'],horizontal=True)
    row=None
    if mode=='網站資料庫條款':
        ids=clauses['條款編號'].tolist()
        selected=st.selectbox('選擇條款',ids,index=ids.index('M001') if 'M001' in ids else 0,format_func=lambda x: x+'｜'+clauses.loc[clauses['條款編號']==x,'條款主題'].iloc[0])
        row=clauses[clauses['條款編號']==selected].iloc[0].to_dict()
        raw=row['原始條款']; st.markdown('**原始條款**'); st.write(raw); source(row)
    else:
        raw=st.text_area('貼上原始條款',height=180,placeholder='請保留完整的條文與例外規定。'); privacy()
    if st.button('開始解碼',type='primary'):
        if not raw.strip(): st.warning('請先輸入條款。')
        else:
            st.subheader('條款重點擷取'); st.caption('規則式擷取可能不完整；提及的項目不等同已提供保障。')
            result=extract(raw,glossary)
            if result['否定語意'] or result['除外責任／例外']: st.warning('偵測到否定、限制或例外語句，請優先核對原文。')
            for k,v in result.items():
                with st.container(border=True):
                    st.markdown('**'+k+'**'); st.write('；'.join(v) if v else '未辨識到明確資訊，請查閱原文。')
            if row and row.get('人工核對')=='已核對' and row.get('白話解釋'):
                st.subheader('人工核對白話解釋'); st.write(row['白話解釋'])
            st.info('若條款引用其他條文、附表或除外責任，請一併查看完整契約。')

# 08｜事故查詢：限定使用者所選商品或自行提供條款
elif page==PAGES[5]:
    heading('05',page,'發生事故了？先找出值得確認的條款，再核對完整契約。')
    st.button('帶入事故示範',on_click=lambda:st.session_state.update(accident=EXAMPLE))
    text=st.text_area('STEP 1｜發生了什麼事？',key='accident',height=130,placeholder=EXAMPLE); privacy()
    mode=st.radio('STEP 2｜你的保單資訊',['選擇資料庫中的商品','自行貼上保單條款'],horizontal=True)
    pool=clauses.iloc[0:0].copy()
    if mode.startswith('選擇'):
        types=st.multiselect('選擇保險種類',knowledge['保險種類'].tolist())
        possible=clauses[clauses['保險分類'].isin(types)]
        products=possible[['保險公司','商品名稱','版本']].drop_duplicates()
        opts=[tuple(r) for r in products.itertuples(index=False,name=None)]
        picked=st.multiselect('選擇商品及版本（示範資料不代表實際持有的商品）',opts,format_func=lambda x:'｜'.join(x))
        if picked:
            pool=possible[possible.apply(lambda r:(r['保險公司'],r['商品名稱'],r['版本']) in picked,axis=1)]
    else:
        typ=st.selectbox('條款所屬險種',knowledge['保險種類'].tolist()+['不確定'])
        pasted=st.text_area('貼上保單條款；不同條款請以空白行分隔',height=180); privacy()
        import re
        rows=[]
        for i,s in enumerate(re.split(r'\n\s*\n',pasted.strip())):
            if s.strip(): rows.append({'條款編號':f'U{i+1}','保險分類':typ,'商品名稱':'自行提供','條款主題':f'自填條款 {i+1}','原始條款':s,'來源':'使用者提供（未核對）','資訊分類':'','關鍵詞':'','待確認事項':'確認條款版本、上下文及實際投保內容。'})
        if rows: pool=pd.DataFrame(rows)
    if st.button('查詢可能相關的保障與條款',type='primary'):
        if not text.strip(): st.warning('請先描述事故。')
        elif pool.empty: st.warning('請先選擇商品，或貼上至少一段條款。')
        else:
            norm,mapping,results=rank_clauses(text,pool,synonyms)
            st.subheader('日常用語 → 保險專業用語')
            if mapping: st.table(pd.DataFrame(mapping,columns=['辨識到的日常用語','對應的專業用語']))
            else: st.caption('沒有辨識到字典中的口語詞，仍會進行文字相似度搜尋。')
            st.caption('轉換後文字：'+norm)
            st.subheader('你的保障查詢結果')
            if not results: st.info('目前沒有足夠相關的條款。這不代表沒有保障，請補充保單內容或事故資訊。')
            for result in results:
                r=result['row']
                with st.container(border=True):
                    st.caption(r['保險分類']+'｜'+r['商品名稱']); st.subheader(r['條款主題'])
                    if result['status'] in ('可能不符條件','涉及除外／否定'): st.warning(result['status'])
                    else: st.write('**'+result['status']+'**')
                    st.caption('文字相關性分數：'+f"{result['score']:.3f}"+'（不是理賠機率）')
                    if result['hits']: st.write('辨識詞彙：'+'、'.join(result['hits']))
                    for note in result['notes']: st.write('• '+note)
                    with st.expander('查看原始條款及來源'):
                        st.write(r['原始條款']); source(r)
            st.subheader('建議進一步確認的資訊')
            st.write('事故日期、保單有效期間、實際投保項目、診斷證明、手術方式及相關除外責任。')
            st.info('查詢結果只反映文字相關性與初步規則提示，實際理賠須依完整契約及事故資料確認。')

# 09｜網站頁尾
st.divider()
st.caption('初級大人保險交戰守則｜保險知識入門與條款查詢工具')
st.caption('目前為示範版本，資料未經完整專業審查，虛構條款不得作為實際理賠依據。')
