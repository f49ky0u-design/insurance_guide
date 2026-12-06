# 初級大人保險交戰守則

Streamlit 網站示範原型，依據企劃第 5、6、10 節製作。

## 部署到 Streamlit Community Cloud
1. 將 ZIP 解壓縮，把解壓後的全部檔案與資料夾上傳到同一個 GitHub repository 的根目錄。不要只上傳 ZIP，也不要只上傳 app.py。保留 data/ 和 .streamlit/ 的資料夾結構。
2. 在 Streamlit Community Cloud 選擇該 repository、對應 branch（通常 main），Main file path 填 `app.py`，再部署。
3. 本機執行方式（選用）：`pip install -r requirements.txt`，接著 `streamlit run app.py`。

## 檔案用途
- app.py：首頁及五大功能的操作介面，中文註解標示各區塊。
- engine.py：Pandas、同義詞、jieba 中文斷詞、TF-IDF、餘弦相似度、正規表達式與條件提示。
- style.css：顏色、卡片、首頁與按鈕樣式。
- .streamlit/config.toml：Streamlit 主題設定。
- requirements.txt：部署所需 Python 套件。
- data/：六份可使用 Excel 編輯的 UTF-8 CSV。
- build_data.py：重建原始示範資料（會覆蓋 data/ 檔案；正式資料加入後請勿隨意執行）。

## 組員資料更新
在 Excel 開啟 CSV，保留原本的標題列；新增資料列或替換示範資料，儲存為 CSV UTF-8（逗號分隔）。多值欄位用全形 `｜` 分隔。將更新檔案提交至 GitHub 原路徑。請不要讓核心資料表只剩空白欄位。

| 檔案 | 內容 |
|---|---|
| insurance_types.csv | 四大保險知識、情境與迷思 |
| glossary.csv | 專業詞彙、白話解釋、相似詞、來源 |
| synonyms.csv | 日常用語與專業詞對照 |
| clauses.csv | 原文、商品、版本、條文編號、來源與人工核對 |
| scenarios.csv | 情境、關鍵詞、風險與險種 |
| test_cases.csv | 測試輸入與預期結果（供研究測試，不顯示在網站） |

正式條款須保存完整原文、商品與公司、條文編號、版本、來源網址、人工核對結果；人工核對欄填「已核對」後，解碼器才顯示該列白話解釋。示範商品完全虛構，不能當作真實保單。網站不包含理賠決定，文字相關性分數不是理賠機率。

## 快速試玩
事故查詢頁按「帶入事故示範」，選擇意外險、醫療險、汽機車保險，再選三個虛構示範商品，按查詢。可查看事故詞彙轉換、條款排序、未住院提示及原文。解碼器選 M001 可查看每日一千元及最多三十日的示範條款。

## 測試與限制
Python 語法及核心邏輯測試已通過；製作環境沒有安裝 Streamlit 和 jieba，所以核心測試使用替代斷詞方式，尚未在實際 Streamlit 環境執行完整介面驗收。部署會安裝 jieba；須再測試所有頁面及排序。規則只能提示部分否定、例外與條件，不是完整語意分析。現有資料為示範，不是正式蒐集及核對成果。
