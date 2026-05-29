import streamlit as st
import pandas as pd
import re

# --- 投稿基準に基づく変換関数 ---
def clean_and_format(text, mode='general'):
    if pd.isna(text): return ""
    text = str(text)
    # 申し合わせ事項：数字は半角 [1]
    text = text.translate(str.maketrans('０１２３４５６７８９', '0123456789'))
    # 申し合わせ事項：カッコは全角 [2]
    text = text.replace('(', '（').replace(')', '）')
    # 句読点はコンマとピリオド（全角） [1, 3]
    text = text.replace(',', '，')
    return text.strip()

def format_pages(pages):
    if pd.isna(pages): return ""
    p_str = str(pages).replace(' ', '')
    # 単ページは「p.○」、複数ページは「pp.○-○」 [1, 2]
    if '-' in p_str or '‐' in p_str or '～' in p_str:
        return f"pp.{p_str}"
    return f"p.{p_str}"

def convert_to_bulletin_style(row):
    ref_type = row.get('タイプ', '')
    d = {k: clean_and_format(v) for k, v in row.items()}
    res = ""

    # 邦文の場合 [3, 4]
    if '邦文' in ref_type:
        if '単行本' in ref_type:
            series = f"（{d['シリーズ名']}）" if d.get('シリーズ名') else ""
            res = f"{d['著者名']}『{d['書名']}』{series}，{d['出版社']}，{d['出版年']}，{format_pages(row['ページ'])}"
        elif '論文' in ref_type: # 編著書内の論文
            series = f"（{d['シリーズ名']}）" if d.get('シリーズ名') else ""
            res = f"{d['著者名']}「{d['論文名']}」，{d['編著者名']}『{d['書名']}』{series}，{d['出版社']}，{d['出版年']}，{format_pages(row['ページ'])}"
        elif '雑誌' in ref_type:
            res = f"{d['著者名']}「{d['論文名']}」，『{d['雑誌名']}』{d['巻号']}（{d['出版年']}），{format_pages(row['ページ'])}"
    
    # 欧文の場合 [5, 6]
    elif '欧文' in ref_type:
        if '雑誌' in ref_type:
            res = f"{d['著者名']}，“{d['論文名']}”，{d['雑誌名']}，{d['巻号']}（{d['出版年']}），{format_pages(row['ページ'])}"
        else: # 単行本
            res = f"{d['著者名']}，{d['書名']}（{d['出版地']}：{d['出版社']}，{d['出版年']}），{format_pages(row['ページ'])}"

    # URLの場合 [5, 6]
    elif 'URL' in ref_type:
        res = f"{d['著者名']}：{d['タイトル']}，{d['URL']}（{d['アクセス日']}）"

    if res:
        return res.rstrip('．') + "．" # 文末は全角ピリオド [1]
    return "フォーマット不明"

# --- Streamlit UI 部分 ---
st.title("紀要投稿用 文献リスト一括変換ツール")
st.write("令和8年4月施行の最新基準に対応しています。")

uploaded_file = st.file_uploader("Excelファイルをアップロードしてください", type=["xlsx"])

if uploaded_file:
    df = pd.read_excel(uploaded_file)
    st.write("読み込みデータプレビュー:")
    st.dataframe(df.head())

    if st.button("投稿基準形式に変換"):
        results = []
        for index, row in df.iterrows():
            formatted_text = convert_to_bulletin_style(row)
            results.append(f"{index + 1}）{formatted_text}") # 通し番号を付与 [3]

        st.subheader("変換結果（引用・参考文献）")
        final_text = "\n".join(results)
        st.text_area("そのままWordに貼り付けられます", value=final_text, height=300)
        
        st.download_button("テキストファイルとして保存", final_text, file_name="references.txt")