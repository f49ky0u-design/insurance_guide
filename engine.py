# 文字分析核心：資料讀取、日常用語轉換、條款解析、相似度搜尋
from pathlib import Path
import re
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
try:
    import jieba
except ImportError:
    jieba = None  # 本機未安裝時可測試基本流程；正式部署 requirements 會安裝
# 資料庫位置
DATA = Path(__file__).parent / 'data'

# 讀取 Excel 檔案
def read_excel(path):
    return pd.read_excel(
        path,
        engine='openpyxl',
        dtype=str,
        keep_default_na=False
    )

# 自動讀取 Excel 或 CSV 資料
def load(name):

    # 如果有同名資料夾，合併其中的 Excel 檔案
    folder = DATA / name

    if folder.is_dir():
        files = sorted(
            f for f in folder.glob('*.xlsx')
            if not f.name.startswith('~$')
        )

        if files:
            tables = [read_excel(f) for f in files]
            return pd.concat(
                tables,
                ignore_index=True
            ).fillna('')

    # 優先讀取 Excel 檔案
    xlsx_path = DATA / (name + '.xlsx')

    if xlsx_path.exists():
        return read_excel(xlsx_path)

    # 如果沒有 Excel，就讀取原本的 CSV
    csv_path = DATA / (name + '.csv')

    if csv_path.exists():
        return pd.read_csv(
            csv_path,
            dtype=str,
            keep_default_na=False,
            encoding='utf-8-sig'
        )

    # 找不到資料時顯示錯誤
    raise FileNotFoundError(
        f'找不到資料檔案：{name}'
    )

def parts(s):
    return [x.strip() for x in re.split(r'[｜|、;；]', str(s)) if x.strip()]

def normalize(text, synonyms):
    # 長詞優先；一次取代避免轉換結果被再次轉換
    mapping = dict(zip(synonyms['日常用語'], synonyms['專業用語']))
    keys = sorted((k for k in mapping if k), key=len, reverse=True)
    matches = []
    if not keys: return text, matches
    def convert(m):
        a=m.group(); b=mapping[a]; matches.append((a,b)); return b.replace('｜',' ')
    return re.sub('|'.join(map(re.escape,keys)), convert, text), list(dict.fromkeys(matches))

def tokens(s):
    # jieba 中文斷詞，保留否定詞；補充字元二元組提高短詞搜尋能力
    words = jieba.lcut(s) if jieba else re.findall(r'[\u4e00-\u9fff]+|[a-zA-Z0-9]+',s)
    result=[w.strip() for w in words if re.search(r'[\w\u4e00-\u9fff]',w)]
    result += ['#'+seg[i:i+2] for seg in re.findall(r'[\u4e00-\u9fff]+',s) for i in range(len(seg)-1)]
    return result

def similarities(query, docs):
    if not docs or not query.strip(): return [0.0]*len(docs)
    try:
        mat=TfidfVectorizer(tokenizer=tokens, token_pattern=None, lowercase=False).fit_transform([query]+docs)
        return cosine_similarity(mat[0:1],mat[1:]).ravel().tolist()
    except ValueError:
        return [0.0]*len(docs)

def lookup_terms(text, glossary):
    return [r for r in glossary.to_dict('records') if any(k in text for k in [r['術語']]+parts(r['同義詞']) if k)]

def risk_matches(selected, text, scenarios, synonyms):
    norm,_=normalize(text,synonyms)
    docs=[r['生活情境']+' '+r['關鍵詞']+' '+r['風險類型'] for r in scenarios.to_dict('records')]
    scores=similarities(norm,docs)
    out=[]
    for i,r in enumerate(scenarios.to_dict('records')):
        hits=[k for k in parts(r['關鍵詞']) if k in norm or k in text]
        if r['生活情境'] in selected or hits or scores[i]>=.24:
            out.append((r,hits,scores[i]))
    return out

# 條款擷取：不把含保障字眼的否定句當成肯定給付。
NUM=r'[\d０-９一二三四五六七八九十百千萬億零〇兩壹貳參肆伍陸柒捌玖拾佰仟,，.]+'
NEG=r'不予給付|不給付|不負給付責任|不負賠償責任|不在此限|不得|未符合|未經|不承保|不賠|未住院|沒有住院|沒住院|不包含|不包括|不適用'

def unique(seq): return list(dict.fromkeys(x for x in seq if x))
def fragments(s): return [p.strip() for p in re.split(r'[。；;\n]+|[，,](?=但|惟|除外|本公司|每次|每日)',s) if p.strip()]
def extract(text, glossary):
    seg=fragments(text)
    find=lambda pattern:unique(re.findall(pattern,text))
    select=lambda pattern:unique([p for p in seg if re.search(pattern,p)])
    return {
        '保障對象':find(r'被保險人|被保險汽車|被保險車輛|第三人|駕駛人|受益人'),
        '保障項目／文字提及':find(r'[\u4e00-\u9fff]{0,12}?(?:保險金|醫療費用)|門診手術|住院手術|住院|骨折|體傷|財物損失|車體損失|重大傷病'),
        '保障原因':find(r'疾病或意外傷害事故|意外傷害事故|交通事故|疾病|骨折'),
        '給付條件':select(r'若|經醫師|須|符合|始得|實際接受|依法|必要|者'),
        '給付方式':select(r'每日給付|定額給付|實支實付|依實際|一次性給付'),
        '金額／限額':find(r'(?:新臺幣|新台幣|NT\$|每日給付|最高給付|自負額為)?\s*'+NUM+r'\s*元')+select(r'限額|自負額'),
        '時間限制':find(r'(?:每次住院最高給付|等待期為|最高給付|等待期)?\s*'+NUM+r'\s*(?:日|天|個月|月|年)')+select(r'有效期間|期間內'),
        '除外責任／例外':select(r'但|惟|除外|不在此限|'+NEG),
        '否定語意':select(NEG),
        '專業術語':[r['術語'] for r in lookup_terms(text,glossary)],
        '引用條文':select(r'本契約|第'+NUM+r'條|前項|前條|附表')}

def rank_clauses(text, clauses, synonyms):
    norm,mapping=normalize(text,synonyms)
    records=clauses.to_dict('records')
    docs=[r['條款主題']+' '+r['原始條款']+' '+r.get('關鍵詞','') for r in records]
    sims=similarities(norm,docs)
    no_hospital=bool(re.search(r'未住院|沒有住院|沒住院|不曾住院|未曾住院',text+' '+norm))
    results=[]
    for r,sim in zip(records,sims):
        keywords=parts(r.get('關鍵詞',''))
        hits=[k for k in keywords if k in norm and not (k=='住院' and no_hospital)]
        # 移除低相關結果；分數只代表文字相關性
        score=.75*sim+.25*min(len(hits)/2,1)
        if not hits and sim<.13: continue
        raw=r['原始條款']
        status='高度相關' if score>=.32 or len(hits)>=2 else '可能相關'
        notes=[]
        if re.search(r'不予給付|不給付|不負給付責任|不承保|不賠',raw) or r.get('資訊分類')=='除外責任':
            status='涉及除外／否定'; notes.append('條款包含否定或除外內容，不能據此認定有保障。')
        elif no_hospital and re.search(r'實際接受住院|實際住院|須住院|必須住院|住院治療者',raw):
            status='可能不符條件'; notes.append('你描述未住院，而此條款出現住院要求，須核對完整條文。')
        if re.search(r'但|惟|除外|不在此限|第.{1,5}條|前項',raw): notes.append('另有例外或引用規定，請查完整契約。')
        if r.get('待確認事項'): notes.append(r['待確認事項'])
        results.append(dict(row=r, score=score, status=status, hits=hits, notes=notes))
    return norm,mapping,sorted(results,key=lambda x:x['score'],reverse=True)
