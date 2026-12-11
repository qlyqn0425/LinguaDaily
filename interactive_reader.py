
from chinese_utils import to_traditional_chinese

# ============================================================
# LinguaDaily 沉浸式互動閱讀系統 V02
# 雙向 Streamlit Custom Component
# ============================================================

import base64
import hashlib

from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from interactive_reader_v01 import (
    create_reader_id,
    get_reading_content,
    tokenize_reading_text,
    get_reading_words,
    create_demo_articles
)

from news_vocabulary import (
    lookup_word,
    get_dictionary
)

from news_audio import generate_word_audio

from vocabulary_manager import (
    add_vocabulary,
    is_collected
)


# ============================================================
# 1. 前端元件設定
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

COMPONENT_DIR = BASE_DIR / "reader_component"

reader_component = components.declare_component(

    "linguadaily_reader",

    path=str(COMPONENT_DIR)

)


# ============================================================
# 2. 常用基礎詞彙補充
# ============================================================

BASIC_ENGLISH = {

    "i": "我",
    "you": "你、你們",
    "he": "他",
    "she": "她",
    "it": "它",
    "we": "我們",
    "they": "他們",
    "our": "我們的",
    "your": "你的",
    "their": "他們的",
    "my": "我的",
    "his": "他的",
    "her": "她的、她",
    "is": "是、處於",
    "am": "是",
    "are": "是、處於",
    "was": "曾是",
    "were": "曾是",
    "be": "是、成為",
    "been": "曾經是",
    "the": "定冠詞",
    "a": "一個、不定冠詞",
    "an": "一個、不定冠詞",
    "and": "以及、和",
    "or": "或者",
    "but": "但是",
    "of": "的、屬於",
    "in": "在……裡",
    "on": "在……上",
    "at": "在、於",
    "to": "到、向；不定詞標記",
    "for": "為了、給",
    "from": "從、來自",
    "with": "與、使用",
    "as": "作為、如同",
    "by": "由、透過",
    "that": "那個、引導子句",
    "this": "這個",
    "these": "這些",
    "those": "那些",
    "can": "能夠",
    "could": "可以、可能",
    "will": "將會",
    "would": "將會、願意",
    "should": "應該",
    "may": "可能、可以",
    "must": "必須",
    "have": "有",
    "has": "有",
    "had": "曾經有",
    "do": "做",
    "does": "做",
    "did": "做了",
    "not": "不",
    "people": "人們",
    "modern": "現代的",
    "use": "使用",
    "new": "新的",
    "changing": "正在改變",
    "help": "幫助",
    "helps": "幫助",
    "also": "也",
    "around": "周圍、大約",
    "world": "世界",
    "create": "創造",
    "creates": "創造",
    "however": "然而",
    "consider": "考慮",
    "importance": "重要性",
    "privacy": "隱私",
    "products": "產品",
    "services": "服務",
    "businesses": "企業",
    "develop": "發展、開發",
    "innovative": "創新的",
    "opportunities": "機會"

}

BASIC_VIETNAMESE = {

    "và": "和、以及",
    "là": "是",
    "của": "的、屬於",
    "đang": "正在",
    "đã": "已經",
    "sẽ": "將會",
    "có": "有",
    "không": "不、沒有",
    "trong": "在……裡",
    "với": "與、和",
    "để": "為了",
    "cho": "給、為",
    "từ": "從",
    "đến": "到",
    "tại": "在、於",
    "các": "複數標記、各",
    "những": "一些、複數標記",
    "một": "一個",
    "nhiều": "許多",
    "rất": "非常",
    "cũng": "也",
    "nhưng": "但是",
    "này": "這個",
    "đó": "那個",
    "tôi": "我",
    "bạn": "你、朋友",
    "chúng tôi": "我們",
    "con người": "人類",
    "sinh viên": "大學生",
    "sử dụng": "使用",
    "hỗ trợ": "支援、協助",
    "học tập": "學習",
    "cơ hội": "機會",
    "doanh nghiệp": "企業",
    "cải thiện": "改善",
    "quan trọng": "重要",
    "vấn đề": "問題",
    "đối với": "對於",
    "tạo ra": "創造"

}


# ============================================================
# 3. 初始化閱讀狀態
# ============================================================

def initialize_reader_state():

    if "reader_v02_meanings" not in st.session_state:

        st.session_state.reader_v02_meanings = {}

    if "reader_v02_responses" not in st.session_state:

        st.session_state.reader_v02_responses = {}

    if "reader_v02_processed" not in st.session_state:

        st.session_state.reader_v02_processed = {}

    if "reader_v02_contents" not in st.session_state:

        st.session_state.reader_v02_contents = {}


# ============================================================
# 4. 取得本地詞彙釋義
# ============================================================

def get_local_meaning(word, language):

    result = lookup_word(

        word,

        language,

        enable_translation=False

    )

    if result.get("success"):

        return result

    basic_dictionary = (

        BASIC_ENGLISH

        if language == "English"

        else BASIC_VIETNAMESE

    )

    if word in basic_dictionary:

        return {

            "success": True,

            "word": word,

            "language": language,

            "meaning": to_traditional_chinese(
   	        basic_dictionary[word]
	    ),

            "level": "初級",

            "meaning_source": "補充基礎詞彙庫"

        }

    return result


# ============================================================
# 5. 即時翻譯與快取
# ============================================================

def resolve_word(word, language):

    cache_key = (language, word)

    cache = st.session_state.reader_v02_meanings

    if cache_key in cache:

        return cache[cache_key]

    result = get_local_meaning(

        word,

        language

    )

    if not result.get("success"):

        result = lookup_word(

            word,

            language,

            enable_translation=True

        )

    if result.get("success"):

        cache[cache_key] = result

    return result


# ============================================================
# 6. 處理前端操作
# ============================================================

def process_reader_action(

    event,

    article,

    valid_words

):

    action = event.get("action")

    word = event.get("word", "")

    request_id = event.get("request_id", "")

    language = article.get("language", "")

    response = {

        "request_id": request_id,

        "action": action,

        "word": word,

        "success": False,

        "message": ""

    }

    if word not in valid_words:

        response["message"] = "無效的文章詞彙"

        return response

    try:

        # ----------------------------------------------------
        # A. 即時翻譯
        # ----------------------------------------------------

        if action == "lookup":

            result = resolve_word(

                word,

                language

            )

            response["data"] = result

            response["success"] = bool(

                result.get("success")

            )

            if not response["success"]:

                response["message"] = (

                    "暫時無法取得翻譯，請重新查詢。"

                )

        # ----------------------------------------------------
        # B. 單字發音
        # ----------------------------------------------------

        elif action == "audio":

            result = generate_word_audio(

                word,

                language,

                slow=False

            )

            if result.get("success"):

                audio_path = Path(

                    result["audio_path"]

                )

                if audio_path.is_file():

                    response["audio"] = (

                        base64.b64encode(

                            audio_path.read_bytes()

                        ).decode("ascii")

                    )

                    response["success"] = True

                    response["message"] = (

                        "語音已準備完成"

                    )

                else:

                    response["message"] = (

                        "找不到語音檔案"

                    )

            else:

                response["message"] = (

                    "語音生成失敗，請稍後再試。"

                )

        # ----------------------------------------------------
        # C. 收藏單字
        # ----------------------------------------------------

        elif action == "save":

            if is_collected(word, language):

                response["success"] = True

                response["message"] = "此詞彙已收藏"

                return response

            result = resolve_word(

                word,

                language

            )

            if not result.get("success"):

                response["message"] = (

                    "請先取得中文釋義"

                )

                return response

            success, message = add_vocabulary(

                word=word,

                meaning=result["meaning"],

                language=language,

                level=result.get("level", "中級"),

                source_title=article.get("title", ""),

                source_url=article.get("url", "")

            )

            response["success"] = bool(success)

            response["message"] = message

        else:

            response["message"] = "不支援的操作"

    except Exception as error:

        response["message"] = (

            "操作失敗：" + str(error)

        )

    return response


# ============================================================
# 7. 顯示沉浸式閱讀介面
# ============================================================

def show_interactive_reader(

    article,

    widget_key="reader",

    allow_full_text=False

):

    initialize_reader_state()

    language = article.get("language", "")

    if language not in ("English", "Vietnamese"):

        st.warning("目前不支援此語言")

        return

    reader_id = create_reader_id(article)

    content_key = (

        reader_id + "_" + str(allow_full_text)

    )

    if (

        content_key

        not in st.session_state.reader_v02_contents

    ):

        st.session_state.reader_v02_contents[

            content_key

        ] = get_reading_content(

            article,

            allow_full_text

        )

    result = st.session_state.reader_v02_contents[

        content_key

    ]

    text = result.get("content", "")

    if not text:

        st.warning("目前沒有可閱讀的文章")

        return

    content_hash = hashlib.sha256(

        text.encode("utf-8")

    ).hexdigest()[:12]

    component_key = (

        widget_key + "_" + reader_id

        + "_" + content_hash

    )

    st.subheader("📖 沉浸式閱讀")

    st.caption(

        "將游標停留在任意單字上，"

        "即可查詢翻譯、發音及收藏。"

    )

    if result.get("content_type") == "summary":

        st.info("目前顯示新聞摘要")

    else:

        st.caption("完整文章閱讀模式")

    st.markdown(

        "### " + article.get("title", "")

    )

    tokens = tokenize_reading_text(

        text,

        language

    )

    words = get_reading_words(tokens)

    valid_words = set(words)

    # --------------------------------------------------------
    # 建立本地釋義及已收藏詞彙
    # --------------------------------------------------------

    meanings = {}

    saved_words = []

    cache = st.session_state.reader_v02_meanings

    for word in words:

        cache_key = (language, word)

        if cache_key in cache:

            meanings[word] = cache[cache_key]

        else:

            local_result = get_local_meaning(

                word,

                language

            )

            if local_result.get("success"):

                meanings[word] = local_result

        if is_collected(word, language):

            saved_words.append(word)

    response = (

        st.session_state.reader_v02_responses.get(

            component_key,

            {}

        )

    )

    # --------------------------------------------------------
    # 呼叫 HTML 互動元件
    # --------------------------------------------------------

    event = reader_component(

        article_id=component_key,

        language=language,

        tokens=tokens,

        meanings=meanings,

        saved_words=saved_words,

        response=response,
 
        key=component_key,

        default=None

    )


    # --------------------------------------------------------
    # 處理新操作，避免重複執行
    # --------------------------------------------------------

    if isinstance(event, dict):

        request_id = event.get("request_id")

        last_processed = (

            st.session_state.reader_v02_processed.get(

                component_key

            )

        )

        if request_id and request_id != last_processed:

            st.session_state.reader_v02_processed[

                component_key

            ] = request_id

            new_response = process_reader_action(

                event,

                article,

                valid_words

            )

            st.session_state.reader_v02_responses[

                component_key

            ] = new_response

            st.rerun()

    st.caption(

        "詞彙數量："

        + str(len(words))

        + " ｜ 已收藏："

        + str(len(saved_words))

    )


# ============================================================
# 8. 基礎功能測試
# ============================================================

def run_tests():

    result = get_local_meaning(

        "is",

        "English"

    )

    assert result["success"]

    print("[PASS] 英文基礎詞彙補充")

    result = get_local_meaning(

        "technology",

        "English"

    )

    assert result["success"]

    print("[PASS] 英文原始詞彙庫")

    result = get_local_meaning(

        "đang",

        "Vietnamese"

    )

    assert result["success"]

    print("[PASS] 越南文基礎詞彙補充")

    result = get_local_meaning(

        "công nghệ",

        "Vietnamese"

    )

    assert result["success"]

    print("[PASS] 越南文原始詞彙庫")

    tokens = tokenize_reading_text(

        "Modern technology is changing.",

        "English"

    )

    words = get_reading_words(tokens)

    assert "is" in words

    assert "technology" in words

    print("[PASS] 所有英文單字可查詢")

    tokens = tokenize_reading_text(

        "Trí tuệ nhân tạo và công nghệ.",

        "Vietnamese"

    )

    words = get_reading_words(tokens)

    assert "trí tuệ nhân tạo" in words

    print("[PASS] 越南文多音節詞彙辨識")

    assert (

        COMPONENT_DIR / "index.html"

    ).is_file()

    print("[PASS] HTML 前端元件存在")

    print("=" * 60)

    print("基礎自動化測試：7 / 7 通過")

    print("=" * 60)


# ============================================================
# 9. 獨立測試網頁
# ============================================================

def demo_app():

    st.set_page_config(

        page_title="LinguaDaily Interactive Reader V02",

        page_icon="🌿",

        layout="wide"

    )

    st.title("🌿 LinguaDaily")

    st.caption("Read · Learn · Grow")

    st.sidebar.header("閱讀設定")

    language = st.sidebar.radio(

        "學習語言",

        ["English", "Vietnamese"]

    )

    articles = create_demo_articles()

    show_interactive_reader(

        articles[language],

        widget_key="demo_v02"

    )

    st.divider()

    st.caption(

        "LinguaDaily 互動閱讀模組 V02"

    )


if __name__ == "__main__":

    demo_app()
