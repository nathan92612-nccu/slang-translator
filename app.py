
import os
import streamlit as st
from backend import translate_slang


# ==========================================
# 1. 網站基本設定
# ==========================================

st.set_page_config(
    page_title="SLANG. 流行用語翻譯機",
    page_icon="💬",
    layout="centered"
)


# ==========================================
# 2. CSS 網站視覺設計
# ==========================================

st.markdown("""
<style>

.block-container {
    max-width: 850px;
    padding-top: 3rem;
    padding-bottom: 3rem;
}

.brand {
    font-size: 42px;
    font-weight: 900;
    letter-spacing: -2px;
    color: #6366f1;
}

.subtitle {
    font-size: 14px;
    opacity: 0.7;
    letter-spacing: 2px;
}

.hero {
    text-align: center;
    font-size: 34px;
    font-weight: 800;
    margin-top: 35px;
    margin-bottom: 8px;
}

.hero-subtitle {
    text-align: center;
    opacity: 0.7;
    margin-bottom: 30px;
}

.stButton > button,
.stFormSubmitButton > button {
    border-radius: 10px;
    font-weight: 600;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. 網站標題
# ==========================================

st.markdown(
    '<div class="brand">SLANG.</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'INTERNET SLANG TRANSLATOR'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="hero">看懂網路的語言。</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="hero-subtitle">'
    'Decode the language of the Internet.'
    '</div>',
    unsafe_allow_html=True
)


# ==========================================
# 4. 取得 API Key
# ==========================================

api_key = os.getenv("TAVILY_API_KEY")

if not api_key:

    try:
        api_key = st.secrets["TAVILY_API_KEY"]
    except Exception:
        api_key = None

if not api_key:

    st.error("尚未設定 Tavily API Key。")
    st.stop()


# ==========================================
# 5. 搜尋結果快取
# ==========================================

@st.cache_data(
    ttl=3600,
    max_entries=200,
    show_spinner=False
)
def cached_translate(keyword, _api_key):

    return translate_slang(
        keyword,
        api_key=_api_key
    )


# ==========================================
# 6. 初始化使用者狀態
# ==========================================

if "keyword_input" not in st.session_state:

    st.session_state.keyword_input = ""

if "result" not in st.session_state:

    st.session_state.result = None


# ==========================================
# 7. 熱門查詢按鈕
# ==========================================

def select_word(word):

    st.session_state.keyword_input = word


st.caption("試試熱門流行用語")

columns = st.columns(4)

popular_words = [
    "夯",
    "暈船",
    "人上人",
    "ㄅ級分"
]

for col, word in zip(columns, popular_words):

    col.button(
        word,
        key=f"popular_{word}",
        on_click=select_word,
        args=(word,),
        use_container_width=True
    )


# ==========================================
# 8. 搜尋輸入框
# ==========================================

with st.form("search_form"):

    keyword = st.text_input(
        "請輸入流行用語",
        placeholder="輸入你看不懂的網路用語...",
        key="keyword_input",
        max_chars=80
    )

    submitted = st.form_submit_button(
        "🔍 開始查詢",
        type="primary",
        use_container_width=True
    )


# ==========================================
# 9. 呼叫後端
# ==========================================

if submitted:

    keyword = keyword.strip()

    # 清除上一次的搜尋結果
    st.session_state.result = None

    if not keyword:

        st.warning("請先輸入流行用語。")

    else:

        try:

            with st.spinner(
                "正在搜尋網路及分析詞義..."
            ):

                result = cached_translate(
                    keyword,
                    api_key
                )

                st.session_state.result = result

        except Exception:

            st.error(
                "查詢失敗，請確認網路連線、"
                "API Key 及剩餘使用額度。"
            )


# ==========================================
# 10. 顯示搜尋結果
# ==========================================

result = st.session_state.result

if result:

    st.divider()

    st.header(result["word"])

    status = result.get("status")

    # 沒有搜尋資料
    if status == "no_data":

        st.warning(
            "目前查無足夠資料，"
            "無法確認此詞語的意思。"
        )

    # JSON 解析失敗時的備用介面
    elif status == "raw":

        st.info(
            "本次答案格式不完整，"
            "以下呈現原始分析結果。"
        )

        st.markdown(result["raw_answer"])

    # 正常顯示三大區塊
    elif status == "success":

        # ==================================
        # 卡片一：定義與來源
        # ==================================

        with st.container(border=True):

            st.subheader("📖 01｜定義與來源")

            st.markdown("**詞語定義**")

            st.write(result["definition"])

            st.markdown("**詞語來源**")

            st.write(result["origin"])


        # ==================================
        # 卡片二：褒貶義與語境
        # ==================================

        with st.container(border=True):

            st.subheader("💬 02｜褒貶義與語境")

            sentiment = result["sentiment"]

            colors = {
                "褒義": "🟢",
                "中性": "⚪",
                "貶義": "🔴",
                "視語境而定": "🟣"
            }

            icon = colors.get(sentiment, "💬")

            st.markdown("**情感傾向**")

            st.markdown(
                f"### {icon} {sentiment}"
            )

            st.markdown("**使用語氣**")

            st.write(result["tone"])

            st.markdown("**使用語境**")

            st.write(result["context"])


        # ==================================
        # 卡片三：使用例句
        # ==================================

        with st.container(border=True):

            st.subheader("📝 03｜使用例句")

            examples = result["examples"]

            if not examples:

                st.write(
                    "目前資料不足，"
                    "無法提供可靠的示範例句。"
                )

            for i, example in enumerate(examples, 1):

                if i > 1:
                    st.divider()

                st.markdown(f"**例句 {i}**")

                st.write(
                    f"「{example['sentence']}」"
                )

                st.caption(
                    example["explanation"]
                )

            st.caption("以上為 AI 生成的示範例句。")


        # ==================================
        # 11. 下載完整結果
        # ==================================

        example_text = "\n".join(
            f"{i}. {item['sentence']}\n"
            f"   {item['explanation']}"
            for i, item in enumerate(
                result["examples"], 1
            )
        )

        download_text = f"""
SLANG. 流行用語翻譯機

查詢詞語：{result['word']}

【1. 定義與來源】

定義：{result['definition']}
來源：{result['origin']}

【2. 褒貶義與語境】

情感傾向：{result['sentiment']}
語氣：{result['tone']}
語境：{result['context']}

【3. 使用例句】

{example_text}
"""

        st.download_button(
            label="📥 下載完整翻譯結果",
            data=download_text,
            file_name="slang_result.txt",
            mime="text/plain",
            use_container_width=True
        )


    # ======================================
    # 12. 參考資料
    # ======================================

    if result.get("sources"):

        with st.expander("查看網路參考資料"):

            st.caption(
                "以下為搜尋取得的候選參考網站，"
                "不代表每個網站均支持全部詞義。"
            )

            for item in result["sources"]:

                st.write(item["title"])

                st.link_button(
                    "閱讀原始資料",
                    item["url"]
                )


# ==========================================
# 13. 網站頁尾
# ==========================================

st.divider()

st.caption(
    "SLANG. | Internet Slang Translator"
)

st.caption(
    "Powered by Python × Tavily API × Streamlit"
)

st.caption(
    "本系統為科技課程專題，"
    "AI 分析結果可能存在錯誤，僅供參考。"
)
