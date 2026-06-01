import streamlit as st
import pandas as pd

# 1. ページの設定とデータの読み込み
st.set_page_config(page_title="居住地適性シミュレーター", layout="wide")
st.title("🏙️ ペルソナ別・居住地適性シミュレーター")
st.write("スライダーを自由に動かしてください。比率は自動的に調整されます。")

@st.cache_data
def load_data():
    return pd.read_csv("final_suitability_scores.csv").dropna()

df = load_data()

# 2. サイドバー（設定画面）の作成
st.sidebar.header("⚖️ 重み付け（ウェイト）設定")

# スライダー（0〜100で自由に設定可能）
w_city = st.sidebar.slider("都市規模（都会度）", 0, 100, 10)
w_space = st.sidebar.slider("住環境（家のゆとり）", 0, 100, 60)
w_food = st.sidebar.slider("外食充実度（飲食店）", 0, 100, 20)
w_vital = st.sidebar.slider("街の活力（転入者）", 0, 100, 10)

# ==========================================
# 【改良ポイント】スライダーの値を自動的に「割合」に変換する
# ==========================================
total_weight = w_city + w_space + w_food + w_vital

# 全て0になった場合のエラーを防ぐ処理
if total_weight == 0:
    total_weight = 1  
    
# 各ウェイトを合計値で割って、本物の割合（0.0〜1.0）にする
ratio_city = w_city / total_weight
ratio_space = w_space / total_weight
ratio_food = w_food / total_weight
ratio_vital = w_vital / total_weight

# 3. 総合スコアのリアルタイム計算（100点満点に絶対収まる）
df['総合適性スコア'] = (
    df['都市規模スコア'] * ratio_city +
    df['住環境(ゆとり)スコア'] * ratio_space +
    df['外食充実度スコア'] * ratio_food +
    df['街の活力スコア'] * ratio_vital
)
df['総合適性スコア'] = df['総合適性スコア'].round(1)

# 総合スコアが高い順に並び替え
df_ranking = df.sort_values(by='総合適性スコア', ascending=False)

# 4. メイン画面への結果表示
st.subheader("🏆 ランキング Top 50")
display_cols = ['都道府県', '市区町村', '総合適性スコア', '都市規模スコア', '住環境(ゆとり)スコア', '外食充実度スコア', '街の活力スコア']
st.dataframe(df_ranking[display_cols].head(50), use_container_width=True)