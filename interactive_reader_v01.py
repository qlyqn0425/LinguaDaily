
# ============================================================
# LinguaDaily 沉浸式互動閱讀系統 V01
# Interactive Reading Module
# ============================================================

import re
import html
import hashlib
import unicodedata

from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from news_content import fetch_article_content

from news_vocabulary import (
    get_dictionary,
    lookup_word,
    normalize_text
)

from news_audio import generate_word_audio

from vocabulary_manager import (
    add_vocabulary,
    is_collected
)

try:
    from underthesea import word_tokenize
    SEGMENTATION_AVAILABLE = True

except ImportError:
    SEGMENTATION_AVAILABLE = False


# ============================================================
# 1. 基本語言設定
# ============================================================

LANGUAGE_SETTINGS = {

    "English": {
        "code": "en",
        "label": "英文"
    },

    "Vietnamese": {
        "code": "vi",
        "label": "越南文"
    }

}


# ============================================================
# 2. 建立閱讀識別碼
# ============================================================

def create_reader_id(article):

    text = (
        article.get("language", "")
        + "|"
        + article.get("url", "")
        + "|"
        + article.get("title", "")
    )

    return hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()[:16]


# ============================================================
# 3. 文章閱讀內容
# ============================================================

def get_reading_content(
    article,
    allow_full_text=False
):

    # 優先使用已提供且允許使用的內文
    if (
        article.get("content")
        and article.get("content_authorized")
    ):

        return {
            "content": article["content"],
            "content_type": "provided_article",
            "success": True
        }

    # 否則使用新聞擷取模組
    return fetch_article_content(
        article,
        allow_full_text=allow_full_text
    )


# ============================================================
# 4. 保留文章原始文字的斷詞
# ============================================================

def tokenize_reading_text(text, language):

    text = unicodedata.normalize(
        "NFC",
        text
    )

    dictionary = get_dictionary(language)

    phrases = sorted(
        dictionary.keys(),
        key=len,
        reverse=True
    )

    patterns = []

    # 優先辨識詞彙庫中的完整片語
    for phrase in phrases:

        pattern = re.escape(phrase)

        pattern = pattern.replace(
            r"\ ",
            r"[ \t]+"
        )

        patterns.append(pattern)

    # 越南文進階斷詞
    if (
        language == "Vietnamese"
        and SEGMENTATION_AVAILABLE
    ):

        try:

            tokens = word_tokenize(text)

            multi_words = []

            for token in tokens:

                token = token.replace("_", " ")

                if (
                    " " in token
                    and all(
                        part.isalpha()
                        for part in token.split()
                    )
                ):

                    multi_words.append(token)

            for token in sorted(
                set(multi_words),
                key=len,
                reverse=True
            ):

                pattern = re.escape(token)

                pattern = pattern.replace(
                    r"\ ",
                    r"[ \t]+"
                )

                patterns.append(pattern)

        except Exception:

            pass

    # 長片語優先
    patterns = sorted(
        set(patterns),
        key=len,
        reverse=True
    )

    # 一般英文或越南文詞彙
    patterns.append(
        r"[^\W\d_]+(?:[-'’][^\W\d_]+)*"
    )

    word_pattern = (
        r"(?<!\w)(?:"
        + "|".join(patterns)
        + r")(?!\w)"
    )

    results = []

    last_position = 0

    for match in re.finditer(
        word_pattern,
        text,
        flags=re.IGNORECASE
    ):

        start, end = match.span()

        if start > last_position:

            results.append({
                "text": text[last_position:start],
                "is_word": False
            })

        original_word = match.group()

        results.append({

            "text": original_word,

            "word": normalize_text(
                original_word
            ),

            "is_word": True

        })

        last_position = end

    if last_position < len(text):

        results.append({

            "text": text[last_position:],

            "is_word": False

        })

    return results


# ============================================================
# 5. 建立可學習詞彙清單
# ============================================================

def get_reading_words(tokens):

    words = []

    seen = set()

    for token in tokens:

        if not token.get("is_word"):
            continue

        word = token["word"]

        if word in seen:
            continue

        seen.add(word)

        words.append(word)

    return words


# ============================================================
# 6. 建立懸浮閱讀 HTML
# ============================================================

def build_reader_html(
    text,
    language,
    learned_meanings=None
):

    if learned_meanings is None:
        learned_meanings = {}

    tokens = tokenize_reading_text(
        text,
        language
    )

    dictionary = get_dictionary(language)

    fragments = []

    for token in tokens:

        original = html.escape(
            token["text"]
        )

        if not token.get("is_word"):

            fragments.append(original)

            continue

        word = token["word"]

        meaning = ""

        if word in learned_meanings:

            meaning = learned_meanings[word]

        elif word in dictionary:

            meaning = dictionary[word][0]

        if meaning:

            tooltip = html.escape(
                meaning,
                quote=True
            )

            fragment = (
                '<span class="word known" '
                'tabindex="0" '
                f'data-meaning="{tooltip}">'
                f'{original}</span>'
            )

        else:

            fragment = (
                '<span class="word unknown" '
                'tabindex="0" '
                'data-meaning="請於下方查詢詞彙">'
                f'{original}</span>'
            )

        fragments.append(fragment)

    article_html = "".join(fragments)

    return """
    <!DOCTYPE html>
    <html lang="zh-Hant">
    <head>
    <meta charset="UTF-8">

    <style>

        body {
            margin: 0;
            padding: 8px;
            background: transparent;
            font-family: Arial, sans-serif;
        }

        .reader {
            background: #FAFAF7;
            color: #253B38;
            border: 1px solid #DDE5E0;
            border-radius: 16px;
            padding: 28px;
            font-size: 20px;
            line-height: 2.2;
            white-space: pre-wrap;
            overflow-wrap: anywhere;
        }

        .word {
            cursor: help;
            border-radius: 4px;
            transition: background 0.15s;
        }

        .word:hover,
        .word:focus {
            background: #D8E9DF;
            color: #245B47;
            outline: none;
        }

        .known {
            border-bottom:
                1px dotted #7AA18D;
        }

        #tooltip {
            display: none;
            position: fixed;
            z-index: 9999;
            max-width: 240px;
            background: #243F36;
            color: white;
            padding: 10px 14px;
            border-radius: 9px;
            font-size: 15px;
            line-height: 1.5;
            box-shadow:
                0 4px 12px #00000020;
            pointer-events: none;
        }

        .note {
            font-size: 13px;
            color: #738078;
            margin-top: 12px;
        }

    </style>

    </head>

    <body>

    <div class="reader">
    """ + article_html + """
    </div>

    <div id="tooltip"></div>

    <div class="note">
        LinguaDaily · Read, Learn, Grow
    </div>

    <script>

        const tooltip =
            document.getElementById("tooltip");

        function showTooltip(element) {

            tooltip.textContent =
                element.dataset.meaning;

            tooltip.style.display = "block";

            const rect =
                element.getBoundingClientRect();

            let left = rect.left;

            let top =
                rect.top
                - tooltip.offsetHeight
                - 8;

            if (top < 4) {
                top = rect.bottom + 8;
            }

            left = Math.max(
                4,
                Math.min(
                    left,
                    window.innerWidth
                    - tooltip.offsetWidth
                    - 8
                )
            );

            tooltip.style.left =
                left + "px";

            tooltip.style.top =
                top + "px";
        }

        function hideTooltip() {

            tooltip.style.display = "none";

        }

        document.querySelectorAll(".word")
            .forEach(element => {

                element.addEventListener(
                    "mouseenter",
                    () => showTooltip(element)
                );

                element.addEventListener(
                    "mouseleave",
                    hideTooltip
                );

                element.addEventListener(
                    "focus",
                    () => showTooltip(element)
                );

                element.addEventListener(
                    "blur",
                    hideTooltip
                );

                element.addEventListener(
                    "click",
                    () => showTooltip(element)
                );

            });

        window.addEventListener(
            "scroll",
            hideTooltip
        );

    </script>

    </body>
    </html>
    """


# ============================================================
# 7. 初始化閱讀狀態
# ============================================================

def initialize_reader_state():

    if "reader_meanings" not in st.session_state:

        st.session_state.reader_meanings = {}

    if "reader_audio" not in st.session_state:

        st.session_state.reader_audio = {}

    if "reader_contents" not in st.session_state:

        st.session_state.reader_contents = {}


# ============================================================
# 8. 顯示沉浸式閱讀介面
# ============================================================

def show_interactive_reader(
    article,
    widget_key="reader",
    allow_full_text=False
):

    initialize_reader_state()

    language = article.get(
        "language", ""
    )

    if language not in LANGUAGE_SETTINGS:

        st.warning("目前不支援此閱讀語言")

        return

    reader_id = create_reader_id(article)

    state_key = (
        reader_id
        + "_"
        + str(allow_full_text)
    )

    key = (
        widget_key
        + "_"
        + reader_id
    )

    st.subheader("📖 沉浸式閱讀")

    st.caption(
        "閱讀原文，將游標移至詞彙上查看釋義。"
    )

    # 避免每次 Streamlit 重新執行
    # 都重新擷取新聞
    if (
        state_key
        not in st.session_state.reader_contents
    ):

        st.session_state.reader_contents[
            state_key
        ] = get_reading_content(
            article,
            allow_full_text
        )

    result = st.session_state.reader_contents[
        state_key
    ]

    text = result.get("content", "")

    if not text:

        st.warning("目前沒有可閱讀的文章內容")

        return

    content_type = result.get(
        "content_type"
    )

    if content_type == "summary":

        st.info(
            "目前顯示新聞摘要。"
            "完整內文須確認使用權限。"
        )

    elif content_type == "provided_article":

        st.caption("已提供的授權或自製文章")

    else:

        st.caption("新聞內文閱讀模式")

    st.markdown(
        "### " + article.get("title", "")
    )

    # 已查詢的詞彙釋義
    meanings = {}

    for (saved_language, word), data in (
        st.session_state.reader_meanings.items()
    ):

        if (
            saved_language == language
            and data.get("success")
        ):

            meanings[word] = data["meaning"]

    reader_html = build_reader_html(
        text,
        language,
        meanings
    )

    reader_height = min(
        650,
        max(
            220,
            len(text) // 3 + 100
        )
    )

    components.html(
        reader_html,
        height=reader_height,
        scrolling=True
    )

    # --------------------------------------------------------
    # 9. 單字查詢區
    # --------------------------------------------------------

    st.markdown("#### 🔍 詞彙查詢")

    tokens = tokenize_reading_text(
        text,
        language
    )

    words = get_reading_words(tokens)

    if not words:

        st.info("目前沒有可查詢的詞彙")

        return

    selected_word = st.selectbox(

        "選擇文章中的單字或片語",

        options=words,

        index=None,

        placeholder="輸入或選擇想學習的詞彙",

        key=key + "_word"

    )

    if not selected_word:

        return

    word_key = (
        language,
        selected_word
    )

    # 優先查詢本地詞彙庫
    lookup_result = (
        st.session_state.reader_meanings.get(
            word_key
        )
    )

    if lookup_result is None:

        lookup_result = lookup_word(

            selected_word,

            language,

            enable_translation=False

        )

    # --------------------------------------------------------
    # 10. 線上即時翻譯
    # --------------------------------------------------------

    if not lookup_result.get("success"):

        if st.button(

            "取得中文翻譯",

            key=key + "_translate"

        ):

            with st.spinner("正在查詢詞彙..."):

                lookup_result = lookup_word(

                    selected_word,

                    language,

                    enable_translation=True

                )

            if lookup_result.get("success"):

                st.session_state.reader_meanings[
                    word_key
                ] = lookup_result

                st.rerun()

            else:

                st.warning(
                    "暫時無法取得翻譯，"
                    "請稍後再試。"
                )

    # --------------------------------------------------------
    # 11. 顯示單字學習卡片
    # --------------------------------------------------------

    with st.container(border=True):

        st.markdown(
            "### " + selected_word
        )

        if lookup_result.get("success"):

            st.write(
                lookup_result["meaning"]
            )

            st.caption(
                "詞彙程度："
                + lookup_result["level"]
            )

            st.caption(
                "釋義來源："
                + lookup_result["meaning_source"]
            )

        else:

            st.caption("尚未取得中文釋義")

        audio_column, save_column = st.columns(2)

        # ----------------------------------------------------
        # 12. 單字發音
        # ----------------------------------------------------

        with audio_column:

            if st.button(

                "🔊 取得發音",

                key=key + "_audio"

            ):

                with st.spinner("正在生成語音..."):

                    audio_result = generate_word_audio(

                        selected_word,

                        language,

                        slow=False

                    )

                st.session_state.reader_audio[
                    word_key
                ] = audio_result

        # ----------------------------------------------------
        # 13. 收藏單字
        # ----------------------------------------------------

        with save_column:

            collected = is_collected(
                selected_word,
                language
            )

            if collected:

                st.button(

                    "✓ 已收藏",

                    disabled=True,

                    key=key + "_collected"

                )

            else:

                if st.button(

                    "⭐ 收藏單字",

                    disabled=not lookup_result.get(
                        "success"
                    ),

                    key=key + "_save"

                ):

                    success, message = add_vocabulary(

                        word=selected_word,

                        meaning=lookup_result["meaning"],

                        language=language,

                        level=lookup_result["level"],

                        source_title=article.get(
                            "title", ""
                        ),

                        source_url=article.get(
                            "url", ""
                        )

                    )

                    if success:

                        st.success(message)

                    else:

                        st.warning(message)

        # ----------------------------------------------------
        # 14. 播放語音
        # ----------------------------------------------------

        audio_result = (
            st.session_state.reader_audio.get(
                word_key
            )
        )

        if audio_result:

            if audio_result.get("success"):

                audio_path = Path(
                    audio_result["audio_path"]
                )

                if audio_path.exists():

                    st.audio(

                        audio_path.read_bytes(),

                        format="audio/mp3"

                    )

            else:

                st.warning(
                    audio_result.get(
                        "error",
                        "語音生成失敗"
                    )
                )


# ============================================================
# 15. 建立自製雙語示範文章
# ============================================================

def create_demo_articles():

    return {

        "English": {

            "title": "Technology and Daily Life",

            "language": "English",

            "source": "LinguaDaily Demo",

            "url": "",

            "content_authorized": True,

            "content": (

                "Modern technology is changing "
                "our daily life. Students use "
                "artificial intelligence to improve "
                "their learning efficiency.\n\n"

                "Education creates new opportunities "
                "for people around the world. "
                "Digital technology also helps "
                "businesses develop innovative "
                "products and services.\n\n"

                "However, people should consider "
                "the importance of privacy and "
                "environmental protection."

            )

        },

        "Vietnamese": {

            "title": "Công nghệ và cuộc sống",

            "language": "Vietnamese",

            "source": "LinguaDaily Demo",

            "url": "",

            "content_authorized": True,

            "content": (

                "Công nghệ đang thay đổi cuộc sống "
                "của con người. Sinh viên sử dụng "
                "trí tuệ nhân tạo để hỗ trợ học tập.\n\n"

                "Giáo dục tạo ra nhiều cơ hội việc làm "
                "và phát triển kinh tế. Các doanh nghiệp "
                "ứng dụng công nghệ để cải thiện "
                "sản phẩm và dịch vụ.\n\n"

                "Bảo vệ môi trường và phát triển "
                "bền vững cũng là những vấn đề "
                "quan trọng đối với xã hội."

            )

        }

    }


# ============================================================
# 16. 基礎自動化測試
# ============================================================

def run_tests():

    english_text = (
        "Artificial intelligence improves technology."
    )

    english_tokens = tokenize_reading_text(
        english_text,
        "English"
    )

    english_words = get_reading_words(
        english_tokens
    )

    assert "artificial intelligence" in english_words

    print("[PASS] 英文片語辨識")

    vietnamese_text = (
        "Trí tuệ nhân tạo và công nghệ."
    )

    vietnamese_tokens = tokenize_reading_text(
        vietnamese_text,
        "Vietnamese"
    )

    vietnamese_words = get_reading_words(
        vietnamese_tokens
    )

    assert "trí tuệ nhân tạo" in vietnamese_words

    assert "công nghệ" in vietnamese_words

    print("[PASS] 越南文多音節詞彙辨識")

    reconstructed = "".join(
        token["text"]
        for token in english_tokens
    )

    assert reconstructed == english_text

    print("[PASS] 原文保留")

    assert len(english_words) == len(
        set(english_words)
    )

    print("[PASS] 重複詞彙排除")

    reader_html = build_reader_html(
        english_text,
        "English"
    )

    assert "人工智慧" in reader_html

    print("[PASS] 懸浮翻譯 HTML")

    safe_html = build_reader_html(
        "<script>alert(1)</script>",
        "English"
    )

    assert "<script>alert(1)</script>" not in safe_html

    print("[PASS] HTML 特殊字元處理")

    articles = create_demo_articles()

    result = get_reading_content(
        articles["English"]
    )

    assert result["success"]

    assert result["content_type"] == "provided_article"

    print("[PASS] 自製完整文章閱讀")

    print("=" * 60)

    print("基礎自動化測試：7 / 7 通過")

    print("=" * 60)


# ============================================================
# 17. 獨立測試網頁
# ============================================================

def demo_app():

    st.set_page_config(

        page_title="LinguaDaily Interactive Reader",

        page_icon="📖",

        layout="wide"

    )

    st.title("🌿 LinguaDaily")

    st.caption(
        "Read · Learn · Grow"
    )

    st.sidebar.header("閱讀設定")

    language = st.sidebar.radio(

        "學習語言",

        ["English", "Vietnamese"]

    )

    articles = create_demo_articles()

    article = articles[language]

    show_interactive_reader(

        article,

        widget_key="demo"

    )

    st.divider()

    st.caption(
        "LinguaDaily 互動閱讀模組 V01"
    )


if __name__ == "__main__":

    demo_app()
