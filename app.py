from chinese_utils import to_traditional_chinese

# ==========================================
# LinguaDaily V08 UI Integration
# 個人化雙語新聞與外語學習系統
# ==========================================
from html import escape
import hashlib
import streamlit as st
from news_ui import (
    apply_news_ui_style,
    show_news_header,
    show_news_analysis,
    show_recommendation_score,
    show_recommendation_reasons,
    show_recommendation_analysis,
    show_score_bar
)

from reading_articles import get_reading_articles

from ui_theme import (
    ASSETS_DIR,
    apply_brand_theme,
    show_sidebar_brand,
    format_page_label,
    show_section_title,
    show_learning_metrics,
    show_brand_footer,
    get_svg_data_uri,
    render_html
)

from learning_analytics import (
    get_today_statistics,
    calculate_learning_streak,
    analyze_quiz_progress
)
from reading_tracker import show_reading_completion
from quiz_tracker import create_quiz_id, save_quiz_result
from learning_dashboard import show_learning_dashboard
from interactive_reader import show_interactive_reader
from interactive_reader_v01 import (
    get_reading_content,
    create_demo_articles
)
from audio_player import (
    show_audio_player as render_audio_player
)
from news_audio import generate_audio
from news_manager import get_news
from news_storage import save_news, load_news
from news_classifier import analyze_news
from news_difficulty import analyze_difficulty
from news_recommender import recommend_news
from news_translator import translate_article
from news_vocabulary import extract_vocabulary
from news_audio import (
    generate_news_audio,
    generate_word_audio
)
from vocabulary_manager import (
    load_vocabulary,
    add_vocabulary,
    is_collected,
    update_status,
    delete_vocabulary,
    search_vocabulary,
    get_vocabulary_statistics
)
from vocabulary_quiz import (
    generate_quiz,
    calculate_quiz_result
)
# ==========================================
# 1. 網頁基本設定
# ==========================================
st.set_page_config(
    page_title="LinguaDaily",
    page_icon="📚",
    layout="wide"
)


# Cloud guest mode notice
with st.sidebar:
    st.info(
        "訪客體驗模式 Guest Mode\n\n"
        "單字收藏、測驗及學習紀錄僅供目前工作階段使用。"
        "重新整理、關閉頁面或伺服器重新啟動後，"
        "紀錄可能不會保留。"
    )
    st.caption(
        "Learning records are temporary "
        "and isolated by session."
    )

apply_brand_theme()
apply_news_ui_style()

# ==========================================
# 2. Session State 初始化
# ==========================================
default_states = {
    "translations": {},
    "article_vocabulary": {},
    "audio_results": {},
    "quiz_questions": [],
    "quiz_result": None,
    "quiz_round": 0,
    "v07_quiz_id": None,
    "flash_message": None
}
for key, value in default_states.items():
    if key not in st.session_state:
        st.session_state[key] = value
# ==========================================
# 3. 側邊欄功能導覽
# ==========================================
show_sidebar_brand()

st.sidebar.caption("LEARNING SPACE")
st.sidebar.subheader("學習空間")
page = st.sidebar.radio(
    "選擇學習功能",
    [
        "📰 新聞學習",
        "📚 我的單字庫",
        "📝 單字測驗",
        "🌱 雙語閱讀練習",
        "📊 我的學習旅程"
    ],
    format_func=format_page_label
)
st.sidebar.divider()
st.sidebar.caption("PREFERENCES")
st.sidebar.subheader("學習偏好設定")
language = st.sidebar.selectbox(
    "選擇學習語言",
    [
        "英文 English",
        "越南文 Tiếng Việt"
    ]
)
level = st.sidebar.selectbox(
    "選擇語言程度",
    ["不限", "初級", "中級", "高級"]
)
topic = st.sidebar.selectbox(
    "選擇文章主題",
    [
        "不限",
        "國際時事",
        "生活文化",
        "科技新知",
        "時尚設計",
        "旅遊探索",
        "商業經濟",
        "其他"
    ]
)
selected_language = (
    "English"
    if language == "英文 English"
    else "Vietnamese"
)
st.sidebar.divider()
st.sidebar.caption(
    "LinguaDaily V08 UI Integration"
)
st.sidebar.caption(
    "雙語新聞 × 個人化推薦 × 外語學習"
)
# ==========================================
# 4. 共用工具函式
# ==========================================
def create_id(*values):
    text = "|".join(
        str(value)
        for value in values
    )
    return hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()
def show_message(success, message):
    if success:
        st.success(message)
    else:
        st.warning(message)
def save_flash_message(success, message):
    st.session_state["flash_message"] = (
        success,
        message
    )
    st.rerun()
if st.session_state["flash_message"]:
    success, message = (
        st.session_state["flash_message"]
    )
    show_message(success, message)
    st.session_state["flash_message"] = None
# ==========================================
# 5. 新聞分類信心程度
# ==========================================
def calculate_classification_confidence(
    classification
):
    all_scores = classification.get(
        "all_scores", {}
    )
    total_score = sum(
        all_scores.values()
    )
    best_score = classification.get(
        "score", 0
    )
    if total_score == 0:
        return 0.0
    return round(
        best_score / total_score * 100,
        2
    )
# ==========================================
# 6. 新聞資料整合
# ==========================================
def prepare_articles(articles):
    prepared_articles = []
    for article in articles:
        new_article = article.copy()
        classification = analyze_news(
            new_article
        )
        new_article["topic"] = (
            classification["topic"]
        )
        new_article["category"] = (
            classification["topic"]
        )
        new_article["topic_score"] = (
            classification["score"]
        )
        new_article["matched_keywords"] = (
            classification["keywords"]
        )
        new_article["all_topic_scores"] = (
            classification["all_scores"]
        )
        new_article[
            "classification_confidence"
        ] = calculate_classification_confidence(
            classification
        )
        difficulty = analyze_difficulty(
            new_article
        )
        new_article["difficulty"] = difficulty
        if difficulty:
            new_article["difficulty_level"] = (
                difficulty["difficulty_level"]
            )
            new_article["difficulty_score"] = (
                difficulty["difficulty_score"]
            )
        else:
            new_article["difficulty_level"] = (
                "未分析"
            )
            new_article["difficulty_score"] = None
        prepared_articles.append(
            new_article
        )
    return prepared_articles
# ==========================================
# 7. 新聞原文連結
# ==========================================

def show_article_link(article):
    url = article.get("url", "")
    if url:
        st.link_button(
            "閱讀新聞原文 ↗",
            url
        )


def show_translation_option(article, widget_key):

    article_id = create_id(
        article.get("language", ""),
        article.get("url", ""),
        article.get("title", ""),
        article.get("summary", "")
    )

    translation_enabled = st.checkbox(
        "需要時查看中文標題及摘要",
        key=f"translation_enabled_{widget_key}"
    )

    if translation_enabled:
        show_translation(
            article,
            article_id,
            widget_key
        )

# ==========================================
# 8. 共用語音播放元件
# ==========================================
def show_audio_player(
    audio_key,
    widget_key,
    generator,
    *args
):
    result_key = create_id(
        "audio_v06_final",
        audio_key
    )
    if st.button(
        "🔊 生成朗讀音訊",
        key=f"audio_{widget_key}"
    ):
        with st.spinner("正在準備語音..."):
            try:
                result = generator(
                    *args,
                    slow=False
                )
                st.session_state[
                    "audio_results"
                ][result_key] = result
            except Exception as error:
                st.error(
                    f"語音生成失敗：{error}"
                )
    result = st.session_state[
        "audio_results"
    ].get(result_key)
    if not result:
        return
    if not result.get("success"):
        st.warning(
            result.get(
                "error",
                "語音生成失敗"
            )
        )
        return
    playback_success = render_audio_player(
        result["audio_path"],
        title="語音朗讀",
        default_speed=1.0
    )
    if playback_success:
        st.caption(
            "支援 0.5×、0.75×、1.0×、"
            "1.25×、1.5× 播放速度。"
        )
        if result.get("cached"):
            st.caption("已使用語音快取")
# ==========================================
# 9. 新聞中文翻譯
# ==========================================
def show_translation(
    article,
    article_id,
    widget_key
):
    st.write("**中文翻譯**")
    if st.button(
        "🌐 翻譯新聞",
        key=f"translate_{widget_key}"
    ):
        with st.spinner(
            "正在翻譯新聞..."
        ):
            try:
                translated = translate_article(
                    article
                )
                st.session_state[
                    "translations"
                ][article_id] = translated
            except Exception as error:
                st.error(
                    f"翻譯失敗：{error}"
                )
    translated = st.session_state[
        "translations"
    ].get(article_id)
    if translated:
        if translated.get("title_zh"):
            st.write("**中文標題**")
            st.write(
                translated["title_zh"]
            )
        if translated.get("summary_zh"):
            st.write("**中文摘要**")
            st.write(
                translated["summary_zh"]
            )
        services = translated.get(
            "translation_service", {}
        )
        st.caption(
            "標題翻譯服務："
            + services.get("title", "None")
        )
        st.caption(
            "摘要翻譯服務："
            + services.get("summary", "None")
        )
        if not translated.get(
            "translation_success"
        ):
            st.warning(
                "部分內容翻譯未成功，"
                "請稍後重新嘗試。"
            )
        st.caption(
            "中文內容為機器翻譯，"
            "僅供語言學習參考。"
        )
# ==========================================
# 10. 重點詞彙與收藏
# ==========================================

@st.fragment
def show_article_vocabulary(
    article,
    article_id,
    widget_key
):

    from html import escape

    # ==========================================
    # 1. 詞彙學習區標題
    # ==========================================

    render_html(
        """
        <div class="ld-vocab-section-en">
            VOCABULARY ESSENTIALS
        </div>
        <div class="ld-vocab-section-title">
            TOP 5 重點學習詞彙
        </div>
        <div class="ld-vocab-section-description">
            從每篇文章中探索值得學習的詞彙，
            逐步累積你的語言能力。
        </div>
        """
    )

    vocabulary_key = create_id(
        article_id,
        level
    )

    # ==========================================
    # 2. 擷取重點詞彙
    # ==========================================

    if st.button(
        "📖 擷取重點單字",
        key=f"extract_{widget_key}",
        type="primary",
        use_container_width=True
    ):

        with st.spinner(
            "正在分析詞彙與中文釋義..."
        ):

            try:

                words = extract_vocabulary(
                    article,
                    user_level=level,
                    top_n=5,
                    enable_translation=True
                )

                st.session_state[
                    "article_vocabulary"
                ][vocabulary_key] = words

            except Exception as error:

                st.error(
                    f"詞彙擷取失敗：{error}"
                )

    words = st.session_state[
        "article_vocabulary"
    ].get(vocabulary_key)

    if words is None:
        return

    if not words:

        st.info(
            "目前沒有可學習的詞彙。"
        )

        return

    # ==========================================
    # 3. 難度標籤樣式
    # ==========================================

    level_styles = {

        "初級": "beginner",

        "中級": "intermediate",

        "高級": "advanced"

    }

    st.caption(
        f"本篇文章共推薦 {len(words)} 個重點詞彙"
    )

    # ==========================================
    # 4. 詞彙卡片
    # ==========================================

    for index, word in enumerate(
        words,
        start=1
    ):

        word_key = create_id(
            widget_key,
            index,
            word["word"]
        )

        word_text = escape(
            str(word["word"])
        )

        meaning_text = escape(
            str(
                word.get("meaning")
                or "暫無中文釋義"
            )
        )

        word_level = word.get(
            "level",
            "未分類"
        )

        level_class = level_styles.get(
            word_level,
            "default"
        )

        frequency = word.get(
            "frequency",
            0
        )

        score = word.get(
            "score",
            0
        )

        meaning_source = word.get(
            "meaning_source",
            ""
        )

        with st.container(border=True):

            # ----------------------------------
            # 單字標題、排名及難度
            # ----------------------------------

            render_html(
                f"""
                <div class="ld-vocab-header">

                    <div class="ld-vocab-rank">
                        {index:02d}
                    </div>

                    <div class="ld-vocab-main">

                        <div class="ld-vocab-word" lang="{'vi' if article.get('language') == 'Vietnamese' else 'en'}">
                            {word_text}
                        </div>

                        <div class="ld-vocab-meaning">
                            {meaning_text}
                        </div>

                    </div>

                    <span class="
                        ld-vocab-level
                        ld-vocab-level-{level_class}
                    ">
                        {escape(str(word_level))}
                    </span>

                </div>
                """
            )

            # ----------------------------------
            # 詞彙出現次數及重要性
            # ----------------------------------

            render_html(
                f"""
                <div class="ld-vocab-meta">

                    <span>
                        文章出現
                        {escape(str(frequency))}
                        次
                    </span>

                    <span>
                        重要性
                        <strong>
                            {escape(str(score))}
                            / 100
                        </strong>
                    </span>

                </div>
                """
            )

            show_score_bar(
                "詞彙重要性",
                score,
                100,
                suffix=f"{score} / 100"
            )

            if meaning_source:

                st.caption(
                    "釋義來源："
                    + str(meaning_source)
                )

            st.divider()

            # ==================================
            # 5. 單字收藏
            # ==================================

            meaning = word.get(
                "meaning", ""
            )

            valid_meaning = (
                bool(meaning)
                and meaning != "暫無中文釋義"
                and word.get("meaning_source")
                != "翻譯未成功"
            )

            try:

                collected = is_collected(
                    word["word"],
                    article["language"]
                )

                if collected:

                    render_html(
                        """
                        <div class="ld-vocab-saved">
                            ✓ 已加入我的單字庫
                        </div>
                        """
                    )

                elif not valid_meaning:

                    st.caption(
                        "尚無有效中文釋義，"
                        "暫時無法收藏。"
                    )

                elif st.button(
                    "☆ 收藏單字",
                    key=f"collect_{word_key}",
                    type="primary",
                    use_container_width=True
                ):

                    success, message = (
                        add_vocabulary(
                            word=word["word"],
                            meaning=meaning,
                            language=article["language"],
                            level=word["level"],
                            source_title=article["title"],
                            source_url=article.get(
                                "url", ""
                            )
                        )
                    )

                    if success:

                        st.rerun(
                            scope="fragment"
                        )

                    else:

                        st.warning(message)

            except Exception as error:

                st.error(
                    f"收藏功能錯誤：{error}"
                )

            # ==================================
            # 6. 單字發音
            # ==================================

            show_audio_player(
                create_id(
                    "word",
                    word["word"],
                    article["language"]
                ),
                word_key,
                generate_word_audio,
                word["word"],
                article["language"]
            )

            # ==================================
            # 7. 詞彙評分明細
            # ==================================

            with st.expander(
                "查看詞彙評分明細",
                expanded=False
            ):

                for name, detail_score in word.get(
                    "score_details", {}
                ).items():

                    st.write(
                        f"{name}：{detail_score}"
                    )

    render_html(
        """
        <div class="ld-vocab-footer">
            Learn a little. Grow every day.
        </div>
        """
    )

# ==========================================
# 11. 新聞學習輔助功能
# ==========================================
def show_learning_tools(
    article,
    widget_key
):
    article_id = create_id(
        article.get("language", ""),
        article.get("url", ""),
        article.get("title", ""),
        article.get("summary", "")
    )
    if "v06_reading_contents" not in st.session_state:
        st.session_state[
            "v06_reading_contents"
        ] = {}
    with st.expander(
        "📚 開啟沉浸式語言學習"
    ):
        reading_enabled = st.checkbox(
            "開啟互動閱讀與學習工具",
            key=f"reading_enabled_{widget_key}"
        )
        if not reading_enabled:
            st.caption(
                "開啟後即可使用懸浮翻譯、"
                "單字發音、收藏及文章朗讀。"
            )
            return
        # ----------------------------------------------------
        # 文章內容使用權限
        # ----------------------------------------------------
        authorized = bool(
            article.get("content_authorized")
            and article.get("content")
        )
        if authorized:
            allow_full_text = True
        else:
            allow_full_text = st.checkbox(
                "已確認此新聞來源允許全文擷取與使用",
                value=False,
                key=f"permission_{widget_key}",
                help=(
                    "只有確認來源授權或使用條款允許時，"
                    "才可開啟全文擷取。"
                    "否則使用新聞摘要。"
                )
            )
        content_key = create_id(
            article_id,
            allow_full_text
        )
        content_cache = st.session_state[
            "v06_reading_contents"
        ]
        if content_key not in content_cache:
            with st.spinner(
                "正在準備閱讀內容..."
            ):
                content_cache[content_key] = (
                    get_reading_content(
                        article,
                        allow_full_text=allow_full_text
                    )
                )
        content_result = content_cache[content_key]
        reading_text = (
            content_result.get("content")
            or article.get("summary")
            or article.get("title")
            or ""
        )
        if not reading_text:
            st.warning(
                "目前沒有可閱讀的文章內容。"
            )
            return
        # 建立閱讀用文章副本
        # 不修改原始新聞資料
        learning_article = article.copy()
        learning_article["content"] = reading_text
        learning_article["full_content"] = reading_text
        content_type = content_result.get(
            "content_type",
            "summary"
        )
        full_text_available = content_type in (
            "provided_article",
            "extracted_article"
        )
        learning_article[
            "content_authorized"
        ] = full_text_available
        if not full_text_available:
            st.info(
                "目前使用新聞摘要進行學習。"
                "完整文章須確認使用權限，"
                "並成功取得內文。"
            )
        else:
            st.success(
                "完整文章閱讀模式"
            )
        # ----------------------------------------------------
        # 沉浸式閱讀
        # ----------------------------------------------------
        show_interactive_reader(
            learning_article,
            widget_key=f"reader_{widget_key}",
            allow_full_text=allow_full_text
        )
        st.divider()
        # ----------------------------------------------------
        # 五段式文章朗讀
        # ----------------------------------------------------
        st.markdown("### 🎧 文章朗讀")
        audio_text = (
            article.get("title", "")
            + ". "
            + reading_text
        ).strip()
        show_audio_player(
            create_id(
                "reading_audio",
                article_id,
                audio_text
            ),
            f"reading_audio_{widget_key}",
            generate_audio,
            audio_text,
            article["language"]
        )
        st.caption(
            "朗讀範圍：目前顯示的閱讀內容。"
        )
        st.divider()
        # ----------------------------------------------------
        # 重點詞彙
        # ----------------------------------------------------
        show_article_vocabulary(
            learning_article,
            content_key,
            widget_key
        )
        st.caption(
            "重點詞彙依目前文章內容、"
            "出現頻率及學習程度進行分析。"
        )
        # 原創閱讀文章保留中文翻譯功能
        if not article.get("url"):
            st.divider()
            show_translation_option(
                article,
                widget_key
            )

        st.divider()

        show_reading_completion(
            article,
            widget_key=f"v07_{widget_key}"
        )
# ==========================================
# 12. 新聞分析資訊
# ==========================================
def show_analysis(article):

    show_news_analysis(article)
# ==========================================
# 13. 個人化推薦卡片
# ==========================================
def show_recommendation_card(
    article,
    rank
):

    with st.container(border=True):

        show_news_header(
            article,
            rank=rank
        )

        show_recommendation_score(
            article
        )

        show_recommendation_reasons(
            article
        )

        with st.expander(
            "查看推薦分數分析",
            expanded=False
        ):

            show_recommendation_analysis(
                article
            )

        st.markdown("**新聞摘要**")

        st.write(
            article.get("summary")
            or "此新聞未提供摘要。"
        )

        
        
        widget_key = (
            f"recommendation_{rank}_"
            + create_id(
                article.get("title", ""),
                article.get("url", ""),
                article.get("summary", "")
            )
        )

        show_article_link(article)

        if article.get("url"):
            show_translation_option(
                article,
                widget_key
            )

        show_analysis(article)

        show_learning_tools(
            article,
            widget_key
        )

# ==========================================
# 14. 一般新聞卡片
# ==========================================
def show_news_card(
    article,
    index
):

    with st.container(border=True):

        show_news_header(
            article,
            index=index
        )

        score = article.get(
            "difficulty_score"
        )

        if score is not None:

            show_score_bar(
                "閱讀難度分數",
                score,
                100
            )

        else:

            st.caption(
                "閱讀難度：尚未分析"
            )

        st.markdown("**新聞摘要**")

        st.write(
            article.get("summary")
            or "此新聞未提供摘要。"
        )

        
        widget_key = (
            f"article_{index}_"
            + create_id(
                article.get("title", ""),
                article.get("url", ""),
                article.get("summary", "")
            )
        )

        show_article_link(article)

        if article.get("url"):
            show_translation_option(
                article,
                widget_key
            )

        show_analysis(article)

        show_learning_tools(
            article,
            widget_key
        )

# ==========================================
# 15. 新聞學習頁面
# ==========================================

def show_v08_home():

    hero_uri = get_svg_data_uri(
        ASSETS_DIR / "hero_landscape.svg"
    )

    artwork = ""

    if hero_uri:
        artwork = (
            '<div class="ld-hero-art">'
            f'<img src="{hero_uri}" alt="">'
            '</div>'
        )

    render_html(
        '<div class="ld-hero ld-formal-hero">'
        '<div class="ld-hero-copy">'
        '<div class="ld-eyebrow">'
        'THE DAILY LANGUAGE EDITION'
        '</div>'
        '<div class="ld-hero-title">'
        'Discover your <em>world.</em>'
        '</div>'
        '<div class="ld-hero-description">'
        '透過每日新聞，探索世界與語言。<br>'
        'Learn a little. Grow every day.'
        '</div>'
        '</div>'
        + artwork +
        '</div>'
    )

    show_section_title(
        "今天也學一點",
        "YOUR LEARNING JOURNEY"
    )

    try:

        today = get_today_statistics()
        streak = calculate_learning_streak()
        vocabulary = load_vocabulary()
        quiz = analyze_quiz_progress()

        accuracy = (
            quiz["average_accuracy"]
            if quiz["total_quizzes"] > 0
            else None
        )

        show_learning_metrics(
            readings=today["readings"],
            vocabulary=len(vocabulary),
            streak=streak["current_streak"],
            accuracy=accuracy
        )

        st.caption(
            "學習數據包含英文及越南文；"
            "測驗正確率為歷次測驗的整體答對比例。"
        )

    except Exception as error:

        st.warning(
            f"暫時無法讀取學習數據：{error}"
        )


def show_news_page():
    show_v08_home()

    show_section_title(
        "今日學習計畫",
        "PERSONALIZED LEARNING PLAN"
    )
    col1, col2, col3 = st.columns(3)
    col1.metric(
        "學習語言",
        language
    )
    col2.metric(
        "語言程度",
        level
    )
    col3.metric(
        "文章主題",
        topic
    )
    st.divider()
    
    if st.button("🔄 更新最新新聞"):
        with st.spinner(
            "正在擷取雙語新聞，請稍候..."
        ):
            try:
                new_articles = get_news("All", 5)

                english_count = sum(
                    1 for article in new_articles
                    if article.get("language") == "English"
                )

                vietnamese_count = sum(
                    1 for article in new_articles
                    if article.get("language") == "Vietnamese"
                )

                if english_count > 0 and vietnamese_count > 0:

                    if save_news(new_articles):
                        st.success(
                            f"新聞更新成功！"
                            f"取得英文新聞 {english_count} 篇、"
                            f"越南文新聞 {vietnamese_count} 篇。"
                        )
                    else:
                        st.warning(
                            "新聞已取得，但儲存失敗。"
                            "請稍後重新嘗試。"
                        )

                elif english_count > 0:

                    st.warning(
                        f"已取得英文新聞 {english_count} 篇，"
                        "但暫時無法取得越南文新聞。"
                        "本次未更新新聞資料，"
                        "將繼續使用原有新聞（若有）。"
                    )

                elif vietnamese_count > 0:

                    st.warning(
                        f"已取得越南文新聞 {vietnamese_count} 篇，"
                        "但暫時無法取得英文新聞。"
                        "本次未更新新聞資料，"
                        "將繼續使用原有新聞（若有）。"
                    )

                else:

                    st.warning(
                        "目前無法取得英文及越南文新聞。"
                        "請確認網路連線，或稍後重新嘗試。"
                        "本次未更新新聞資料。"
                    )

            except Exception as error:

                print(
                    "[News Update Error]",
                    type(error).__name__,
                    str(error)
                )

                st.error(
                    "新聞更新時發生異常，"
                    "請稍後重新嘗試。"
                )

    try:
        news_data = load_news()
    except Exception as error:
        st.error(
            f"新聞資料讀取失敗：{error}"
        )
        return
    if not news_data:
        st.warning(
            "目前尚無新聞資料，"
            "請點擊上方按鈕更新新聞。"
        )
        return
    prepared_articles = prepare_articles(
        news_data.get("articles", [])
    )
    language_articles = [
        article
        for article in prepared_articles
        if article["language"]
        == selected_language
    ]
    st.divider()
    show_section_title(
        "今日為你推薦 TOP 3",
        "CURATED FOR YOU"
    )
    st.caption(
        "依據語言、閱讀程度、主題偏好"
        "及新聞時效性進行個人化推薦。"
    )
    recommendations = recommend_news(
        language_articles,
        selected_language,
        level,
        topic,
        top_n=3
    )
    if recommendations:
        col1, col2, col3 = st.columns(3)
        col1.metric(
            "推薦新聞",
            f"{len(recommendations)} 篇"
        )
        col2.metric(
            "最高推薦分數",
            f"{recommendations[0]['recommendation_score']:.1f}"
        )
        average_score = sum(
            article["recommendation_score"]
            for article in recommendations
        ) / len(recommendations)
        col3.metric(
            "平均推薦分數",
            f"{average_score:.1f}"
        )
        for rank, article in enumerate(
            recommendations,
            start=1
        ):
            show_recommendation_card(
                article,
                rank
            )
    else:
        st.info(
            "目前沒有符合所選語言的推薦新聞。"
        )
    st.divider()
    show_section_title(
        "今日新聞閱讀",
        "DAILY NEWS"
    )
    st.caption(
        "依照語言、閱讀程度及主題"
        "進行嚴格篩選。"
    )
    filtered_articles = []
    for article in language_articles:
        if (
            topic != "不限"
            and article["topic"] != topic
        ):
            continue
        if (
            level != "不限"
            and article["difficulty_level"] != level
        ):
            continue
        filtered_articles.append(article)
    col1, col2 = st.columns(2)
    col1.metric(
        "可閱讀新聞",
        f"{len(filtered_articles)} 篇"
    )
    col2.metric(
        "新聞來源",
        "BBC News"
        if selected_language == "English"
        else "VnExpress"
    )
    updated_time = news_data.get(
        "last_updated", ""
    )
    st.caption(
        "最後更新時間："
        + str(updated_time).replace("T", " ")
    )
    if not filtered_articles:
        st.warning(
            "目前沒有符合篩選條件的新聞，"
            "請將主題或程度改為不限。"
        )
    else:
        for index, article in enumerate(
            filtered_articles,
            start=1
        ):
            show_news_card(
                article,
                index
            )
# ==========================================
# 16. 個人單字庫頁面
# ==========================================

def show_vocabulary_page():

    from html import escape

    # ==========================================
    # 1. 單字庫品牌標題
    # ==========================================

    show_section_title(
        "我的單字庫",
        "MY VOCABULARY"
    )

    st.write(
        "每一個收藏的單字，"
        "都是語言成長的累積。"
    )

    st.caption(
        "管理收藏詞彙、追蹤熟悉程度，"
        "建立個人專屬的雙語學習資料庫。"
    )

    # ==========================================
    # 2. 讀取詞彙統計資料
    # ==========================================

    try:

        statistics = (
            get_vocabulary_statistics()
        )

    except Exception as error:

        st.error(
            f"單字資料讀取失敗：{error}"
        )

        return

    # ==========================================
    # 3. 單字庫統計卡片
    # ==========================================

    def show_library_metric(
        label,
        english_label,
        value,
        color
    ):

        render_html(
            f"""
            <div class="ld-library-metric">

                <div
                    class="ld-library-metric-line"
                    style="background:{color};"
                ></div>

                <div class="ld-library-metric-en">
                    {escape(str(english_label))}
                </div>

                <div
                    class="ld-library-metric-value"
                    style="color:{color};"
                >
                    {escape(str(value))}
                </div>

                <div class="ld-library-metric-label">
                    {escape(str(label))}
                </div>

            </div>
            """
        )

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        show_library_metric(
            "收藏總數",
            "TOTAL WORDS",
            statistics["total"],
            "#5B3922"
        )

    with col2:

        show_library_metric(
            "英文詞彙",
            "ENGLISH",
            statistics["english"],
            "#B94F36"
        )

    with col3:

        show_library_metric(
            "越南文詞彙",
            "TIẾNG VIỆT",
            statistics["vietnamese"],
            "#A87828"
        )

    with col4:

        show_library_metric(
            "詞彙熟悉率",
            "MASTERY RATE",
            f"{statistics['mastery_rate']}%",
            "#89634D"
        )

    # ==========================================
    # 4. 學習狀態統計
    # ==========================================

    show_section_title(
        "學習狀態統計",
        "LEARNING STATUS"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        show_library_metric(
            "未學習",
            "NOT STARTED",
            statistics["not_started"],
            "#89634D"
        )

    with col2:

        show_library_metric(
            "學習中",
            "LEARNING",
            statistics["learning"],
            "#A87828"
        )

    with col3:

        show_library_metric(
            "已熟悉",
            "MASTERED",
            statistics["mastered"],
            "#B94F36"
        )

    # ==========================================
    # 5. 詞彙熟悉度進度
    # ==========================================

    with st.container(border=True):

        show_score_bar(
            "詞彙熟悉度",
            statistics["mastery_rate"],
            100,
            color="#B94F36",
            suffix="%"
        )

        st.caption(
            f"已熟悉 {statistics['mastered']} / "
            f"{statistics['total']} 個收藏詞彙"
        )

        if statistics["total"] == 0:

            st.caption(
                "從收藏第一個單字開始，"
                "建立你的學習旅程。"
            )

        elif statistics["mastery_rate"] >= 100:

            st.caption(
                "太棒了！目前收藏的詞彙"
                "都已標記為熟悉。"
            )

        else:

            st.caption(
                "每天複習一點，"
                "讓詞彙逐漸成為你的語言能力。"
            )

    st.divider()

    # ==========================================
    # 6. 搜尋與篩選
    # ==========================================

    show_section_title(
        "探索我的詞彙",
        "EXPLORE YOUR WORDS"
    )

    keyword = st.text_input(
        "搜尋單字或中文釋義",
        placeholder="輸入想尋找的單字或中文意思..."
    )

    col1, col2, col3 = st.columns(3)

    filter_language = col1.selectbox(
        "詞彙語言",
        ["全部", "English", "Vietnamese"]
    )

    filter_level = col2.selectbox(
        "詞彙難度",
        ["全部", "初級", "中級", "高級"]
    )

    filter_status = col3.selectbox(
        "熟悉程度",
        ["全部", "未學習", "學習中", "已熟悉"]
    )

    try:

        words = search_vocabulary(
            keyword=keyword,
            language=filter_language,
            level=filter_level,
            status=filter_status
        )

    except Exception as error:

        st.error(
            f"搜尋失敗：{error}"
        )

        return

    render_html(
        f"""
        <div class="ld-library-results">

            <span>SEARCH RESULTS</span>

            <strong>
                符合條件的詞彙：{len(words)} 筆
            </strong>

        </div>
        """
    )

    # ==========================================
    # 7. 空白單字庫及搜尋結果
    # ==========================================

    if not words:

        if statistics["total"] == 0:

            st.info(
                "你的單字庫目前還沒有收藏詞彙。"
                "可以前往新聞學習或雙語閱讀練習，"
                "收藏想學習的單字。"
            )

        else:

            st.info(
                "目前沒有符合搜尋條件的詞彙，"
                "請嘗試調整關鍵字或篩選條件。"
            )

        return

    # ==========================================
    # 8. 學習狀態及難度標籤
    # ==========================================

    statuses = [
        "未學習",
        "學習中",
        "已熟悉"
    ]

    status_styles = {

        "未學習": "not-started",

        "學習中": "learning",

        "已熟悉": "mastered"

    }

    level_styles = {

        "初級": "beginner",

        "中級": "intermediate",

        "高級": "advanced"

    }

    language_labels = {

        "English": "English",

        "Vietnamese": "Tiếng Việt"

    }

    # ==========================================
    # 9. 個人收藏詞彙卡片
    # ==========================================

    for word in words:

        word_id = word["id"]

        word_text = escape(
            str(word["word"])
        )

        meaning_text = escape(
            str(to_traditional_chinese(word["meaning"]))
        )

        word_language = word["language"]

        language_label = language_labels.get(
            word_language,
            word_language
        )

        word_level = word["level"]

        current_status = word["status"]

        status_class = status_styles.get(
            current_status,
            "not-started"
        )

        level_class = level_styles.get(
            word_level,
            "default"
        )

        source_title = escape(
            str(
                word.get("source_title")
                or "未提供來源"
            )
        )

        created_at = escape(
            str(
                word.get("created_at")
                or "未提供日期"
            )
        )

        with st.container(border=True):

            # ----------------------------------
            # 單字、釋義及狀態標籤
            # ----------------------------------

            render_html(
                f"""
                <div class="ld-library-word-header">

                    <div class="ld-library-word-main">

                        <div class="ld-library-word" lang="{'vi' if word_language == 'Vietnamese' else 'en'}">
                            {word_text}
                        </div>

                        <div class="ld-library-meaning">
                            {meaning_text}
                        </div>

                    </div>

                    <span class="
                        ld-library-status
                        ld-library-status-{status_class}
                    ">
                        {escape(str(current_status))}
                    </span>

                </div>

                <div class="ld-library-tags">

                    <span class="ld-library-language">
                        {escape(str(language_label))}
                    </span>

                    <span class="
                        ld-vocab-level
                        ld-vocab-level-{level_class}
                    ">
                        {escape(str(word_level))}
                    </span>

                </div>

                <div class="ld-library-source">

                    <div>
                        收藏來源：{source_title}
                    </div>

                    <div>
                        收藏日期：{created_at}
                    </div>

                </div>
                """
            )

            st.divider()

            # ==================================
            # 10. 更新學習狀態
            # ==================================

            new_status = st.selectbox(
                "熟悉程度",
                statuses,
                index=(
                    statuses.index(current_status)
                    if current_status in statuses
                    else 0
                ),
                key=f"status_{word_id}"
            )

            col1, col2 = st.columns(2)

            with col1:

                if st.button(
                    "💾 更新熟悉程度",
                    key=f"update_{word_id}",
                    type="primary",
                    use_container_width=True
                ):

                    try:

                        success, message = (
                            update_status(
                                word_id,
                                new_status
                            )
                        )

                        save_flash_message(
                            success,
                            message
                        )

                    except Exception as error:

                        st.error(str(error))

            # ==================================
            # 11. 安全刪除收藏
            # ==================================

            
            with col2:

                delete_button_slot = st.empty()

                confirm_delete = st.checkbox(
                    "確認刪除此詞彙",
                    key=f"confirm_{word_id}"
                )

                if delete_button_slot.button(
                    "🗑️ 刪除收藏",
                    key=f"delete_{word_id}",
                    disabled=not confirm_delete,
                    use_container_width=True
                ):


                    try:

                        success, message = (
                            delete_vocabulary(
                                word_id
                            )
                        )

                        save_flash_message(
                            success,
                            message
                        )

                    except Exception as error:

                        st.error(str(error))

            # ==================================
            # 12. 單字發音
            # ==================================

            show_audio_player(
                create_id(
                    "word",
                    word["word"],
                    word["language"]
                ),
                f"library_{word_id}",
                generate_word_audio,
                word["word"],
                word["language"]
            )

            # ==================================
            # 13. 原始新聞連結
            # ==================================

            if word.get("source_url"):

                st.link_button(
                    "查看來源新聞 ↗",
                    word["source_url"]
                )

    # ==========================================
    # 14. 品牌頁尾
    # ==========================================

    render_html(
        """
        <div class="ld-vocab-footer">
            Small words. Big progress.
        </div>
        """
    )
# ==========================================
# 17. 單字測驗頁面
# ==========================================
def show_quiz_page():
    st.header("📝 單字練習測驗")
    st.write(
        "從個人收藏詞彙中隨機出題，"
        "透過四選一測驗檢視學習成果。"
    )
    try:
        vocabulary = load_vocabulary()
    except Exception as error:
        st.error(
            f"題庫讀取失敗：{error}"
        )
        return
    st.metric(
        "目前收藏題庫",
        f"{len(vocabulary)} 筆"
    )
    if not vocabulary:
        st.info(
            "請先收藏學習詞彙，"
            "再開始單字測驗。"
        )
        return
    st.subheader("測驗設定")
    col1, col2 = st.columns(2)
    quiz_language = col1.selectbox(
        "測驗語言",
        ["全部", "English", "Vietnamese"]
    )
    quiz_level = col2.selectbox(
        "測驗難度",
        ["全部", "初級", "中級", "高級"]
    )
    col3, col4 = st.columns(2)
    quiz_status = col3.selectbox(
        "詞彙熟悉程度",
        ["全部", "未學習", "學習中", "已熟悉"]
    )
    question_count = col4.selectbox(
        "測驗題數",
        [5, 10, 15]
    )
    if st.button("🚀 開始新測驗"):
        st.session_state["v07_quiz_id"] = create_quiz_id()
        questions = generate_quiz(
            vocabulary=vocabulary,
            language=quiz_language,
            level=quiz_level,
            status=quiz_status,
            question_count=question_count
        )
        st.session_state[
            "quiz_questions"
        ] = questions
        st.session_state[
            "quiz_result"
        ] = None
        st.session_state[
            "quiz_round"
        ] += 1
        if not questions:
            st.warning(
                "目前沒有符合條件的題目，"
                "請調整測驗設定。"
            )
        elif len(questions) < question_count:
            st.info(
                "符合條件的題庫數量不足，"
                f"本次提供 {len(questions)} 題。"
            )
    questions = st.session_state[
        "quiz_questions"
    ]
    result = st.session_state[
        "quiz_result"
    ]
    if questions and result is None:
        st.divider()
        st.subheader(
            f"本次測驗：共 {len(questions)} 題"
        )
        answers = []
        round_id = st.session_state[
            "quiz_round"
        ]
        with st.form(
            key=f"quiz_form_{round_id}"
        ):
            for index, question in enumerate(
                questions
            ):
                st.markdown(
                    f"### 第 {index + 1} 題｜"
                    f"{question['word']}"
                )
                st.caption(
                    f"{question['language']}｜"
                    f"{question['level']}"
                )
                options = question["options"]
                answer = st.radio(
                    "請選擇正確的中文釋義",
                    list(range(len(options))),
                    index=None,
                    format_func=lambda i, opts=options: (
                        f"{chr(65 + i)}. {opts[i]}"
                    ),
                    key=f"quiz_{round_id}_{index}"
                )
                answers.append(answer)
                st.divider()
            submitted = st.form_submit_button(
                "提交測驗"
            )
        if submitted:
            st.session_state[
                "quiz_result"
            ] = calculate_quiz_result(
                questions,
                answers
            )
            st.rerun()
    result = st.session_state[
        "quiz_result"
    ]
    if result:
        quiz_id = st.session_state.get("v07_quiz_id")

        if not quiz_id:
            quiz_id = create_quiz_id()
            st.session_state["v07_quiz_id"] = quiz_id

        quiz_languages = {
            item["language"] for item in questions
        }

        saved_language = (
            next(iter(quiz_languages))
            if len(quiz_languages) == 1
            else "全部"
        )

        try:
            from quiz_tracker import is_quiz_saved

            if not is_quiz_saved(quiz_id):
                saved, message = save_quiz_result(
                    result,
                    saved_language,
                    quiz_id
                )

                if saved:
                    st.success("測驗成果已儲存至學習紀錄。")
                else:
                    st.warning(message)

            else:
                st.caption("此測驗成果已儲存。")

        except Exception as error:
            st.warning(f"測驗紀錄儲存失敗：{error}")

        st.divider()
        st.header("🏆 測驗結果")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric(
            "總題數",
            result["total"]
        )
        col2.metric(
            "答對題數",
            result["correct_count"]
        )
        col3.metric(
            "答錯題數",
            result["wrong_count"]
        )
        col4.metric(
            "未作答",
            result["unanswered_count"]
        )
        st.metric(
            "測驗正確率",
            f"{result['accuracy']}%"
        )
        st.progress(
            result["accuracy"] / 100
        )
        st.info(
            result["feedback"]
        )
        st.subheader("完整作答紀錄")
        for detail in result["details"]:
            with st.container(border=True):
                st.write(
                    f"**{detail['word']}**"
                )
                st.caption(
                    detail["language"]
                )
                st.write(
                    "你的答案：",
                    to_traditional_chinese(
                        detail["user_answer"]
                    )
                )
                st.write(
                    "正確答案：",
                    to_traditional_chinese(
                        detail["correct_answer"]
                    )
                )
                
                if detail["is_correct"]:

                    st.markdown(
                        '<div class="ld-quiz-result ld-quiz-correct">'
                        '✓ 答對'
                        '</div>',
                        unsafe_allow_html=True
                    )

                elif detail["result_status"] == "未作答":

                    st.markdown(
                        '<div class="ld-quiz-result ld-quiz-unanswered">'
                        '－ 未作答'
                        '</div>',
                        unsafe_allow_html=True
                    )

                else:

                    st.markdown(
                        '<div class="ld-quiz-result ld-quiz-wrong">'
                        '✕ 答錯'
                        '</div>',
                        unsafe_allow_html=True
                    )

        st.subheader("錯題與未作答回顧")
        wrong_questions = result[
            "wrong_questions"
        ]
        if not wrong_questions:
            st.success(
                "所有題目全部答對！"
            )
        else:
            for detail in wrong_questions:
                st.write(
                    f"**{detail['word']}**"
                    f"：{to_traditional_chinese(detail['correct_answer'])}"
                )
        st.caption(
            "測驗結果可於我的學習旅程中查看；"
            "請留意上方的儲存狀態提示。"
        )
        if st.button("🔄 重新練習"):
            st.session_state[
                "quiz_questions"
            ] = []
            st.session_state[
                "quiz_result"
            ] = None
            st.rerun()



def show_reading_demo():

    # ==========================================
    # 1. 取得閱讀教材
    # ==========================================

    
    # 將側邊欄語言名稱轉換為教材使用的語言代碼
    language_mapping = {
        "英文 English": "English",
        "越南文 Tiếng Việt": "Vietnamese",
        "English": "English",
        "Vietnamese": "Vietnamese"
    }

    selected_language = language_mapping.get(
        language,
        language
    )


    all_articles = get_reading_articles()

    articles = get_reading_articles(
        selected_language
    )

    if not articles:

        st.warning(
            "目前沒有符合此語言的閱讀文章。"
        )

        return

    language_name = {
        "English": "英文 English",
        "Vietnamese": "越南文 Tiếng Việt"
    }.get(
        selected_language,
        selected_language
    )

    display_language = (
        "vi"
        if selected_language == "Vietnamese"
        else "en"
    )

    total_articles = len(all_articles)

    total_languages = len({
        article["language"]
        for article in all_articles
    })

    total_levels = len({
        article["difficulty_level"]
        for article in all_articles
    })

    # ==========================================
    # 2. Reading Lab 品牌橫幅
    # ==========================================

    render_html(
        f"""
        <div class="ld-reading-hero">

            <div class="ld-reading-hero-en">
                LINGUADAILY ORIGINAL
            </div>

            <div class="ld-reading-hero-icon">
                📖
            </div>

            <div class="ld-reading-hero-title">
                雙語閱讀練習
            </div>

            <div class="ld-reading-hero-subtitle">
                Reading Lab
            </div>

            <div class="ld-reading-hero-description">
                從一篇文章開始，探索語言與世界。
                <br>
                從日常生活到世界議題，
                循序漸進地提升語言能力。
            </div>

            <div class="ld-reading-hero-stats">

                <div class="ld-reading-hero-stat">
                    <strong>{total_articles}</strong>
                    <span>原創文章</span>
                </div>

                <div class="ld-reading-hero-stat">
                    <strong>{total_languages}</strong>
                    <span>學習語言</span>
                </div>

                <div class="ld-reading-hero-stat">
                    <strong>{total_levels}</strong>
                    <span>閱讀難度</span>
                </div>

            </div>

        </div>
        """
    )

    # ==========================================
    # 3. 目前學習語言
    # ==========================================

    show_section_title(
        "選擇你的閱讀文章",
        "CHOOSE YOUR READING"
    )

    render_html(
        f"""
        <div class="ld-reading-language">

            <span>目前學習語言</span>

            <strong>
                {escape(str(language_name))}
            </strong>

        </div>
        """
    )

    st.caption(
        f"目前提供 {len(articles)} 篇閱讀教材。"
        "點擊開始閱讀，即可於文章下方展開學習內容。"
        "如需切換語言，請使用左側學習偏好設定。"
    )

    # ==========================================
    # 4. 建立文章資料對照表
    # ==========================================

    article_map = {
        article["id"]: article
        for article in articles
    }

    level_styles = {

        "初級": "beginner",

        "中級": "intermediate",

        "高級": "advanced"

    }

    level_english = {

        "初級": "BEGINNER",

        "中級": "INTERMEDIATE",

        "高級": "ADVANCED"

    }

    level_description = {

        "初級": "從生活情境建立閱讀基礎。",

        "中級": "拓展主題詞彙與文章理解能力。",

        "高級": "探索較複雜的句型與世界議題。"

    }

    # ==========================================
    # 5. 閱讀文章展開狀態
    # ==========================================

    selection_key = (
        "reading_lab_inline_"
        + selected_language
    )

    if selection_key not in st.session_state:

        st.session_state[selection_key] = None

    if (
        st.session_state[selection_key]
        is not None

        and st.session_state[selection_key]
        not in article_map
    ):

        st.session_state[selection_key] = None

    # ==========================================
    # 6. 展開與收合回呼函式
    # ==========================================

    def toggle_reading_article(article_id):

        current_article = (
            st.session_state.get(selection_key)
        )

        if current_article == article_id:

            st.session_state[
                selection_key
            ] = None

        else:

            st.session_state[
                selection_key
            ] = article_id

    # ==========================================
    # 7. 分級閱讀文章卡片
    # ==========================================

    for index, item in enumerate(
        articles,
        start=1
    ):

        article_id = item["id"]

        difficulty = item["difficulty_level"]

        level_class = level_styles.get(
            difficulty,
            "default"
        )

        is_selected = (
            st.session_state[selection_key]
            == article_id
        )

        selected_class = (
            "ld-reading-selected"
            if is_selected
            else ""
        )

        with st.container(border=True):

            render_html(
                f"""
                <div class="
                    ld-reading-card
                    {selected_class}
                ">

                    <div class="ld-reading-card-top">

                        <span class="
                            ld-vocab-level
                            ld-vocab-level-{level_class}
                        ">
                            {escape(str(difficulty))}
                        </span>

                        <span class="ld-reading-level-en">
                            {escape(
                                level_english.get(
                                    difficulty,
                                    ""
                                )
                            )}
                        </span>

                        <span class="ld-reading-number">
                            {index:02d}
                        </span>

                    </div>

                    <div
                        class="ld-reading-card-title"
                        lang="{display_language}"
                    >
                        {escape(str(item["title"]))}
                    </div>

                    <div class="ld-reading-card-zh">
                        {escape(str(item["title_zh"]))}
                    </div>

                    <div class="ld-reading-card-description">
                        {escape(
                            level_description.get(
                                difficulty,
                                ""
                            )
                        )}
                    </div>

                    <div class="ld-reading-card-category">
                        主題：
                        {escape(str(item["category"]))}
                    </div>

                </div>
                """
            )

            # ==================================
            # 8. 開始閱讀／收合閱讀按鈕
            # ==================================

            st.button(

                "收合閱讀 ↑"
                if is_selected
                else "開始閱讀 ↓",

                key=f"reading_toggle_{article_id}",

                type=(
                    "secondary"
                    if is_selected
                    else "primary"
                ),

                use_container_width=True,

                on_click=toggle_reading_article,

                args=(article_id,)

            )

            # ==================================
            # 9. 原地展開閱讀內容
            # ==================================

            if is_selected:

                article = item

                st.divider()

                show_section_title(
                    "正在閱讀",
                    "NOW READING"
                )

                render_html(
                    f"""
                    <div class="ld-reading-current">

                        <div class="ld-reading-current-en">
                            LINGUADAILY ORIGINAL
                        </div>

                        <div
                            class="ld-reading-current-title"
                            lang="{display_language}"
                        >
                            {escape(str(article["title"]))}
                        </div>

                        <div class="ld-reading-current-zh">
                            {escape(str(article["title_zh"]))}
                        </div>

                        <div class="ld-reading-current-tags">

                            <span class="ld-library-language">
                                {escape(str(language_name))}
                            </span>

                            <span class="
                                ld-vocab-level
                                ld-vocab-level-{level_class}
                            ">
                                {escape(str(difficulty))}
                            </span>

                            <span class="ld-library-language">
                                {escape(str(article["category"]))}
                            </span>

                        </div>

                        <div class="ld-reading-tools">

                            <span>📖 互動閱讀</span>

                            <span>🎧 文章朗讀</span>

                            <span>⭐ 詞彙收藏</span>

                            <span>✓ 閱讀紀錄</span>

                        </div>

                    </div>
                    """
                )

                st.caption(
                    "LinguaDaily 原創分級閱讀教材"
                )

                st.divider()

                # ==============================
                # 10. 整合原有學習功能
                # ==============================

                show_learning_tools(

                    article,

                    "authorized_demo_"
                    + article["id"]

                )

    # ==========================================
    # 11. 品牌頁尾
    # ==========================================

    render_html(
        """
        <div class="ld-vocab-footer">
            Read a little. Discover a lot.
        </div>
        """
    )



# ==========================================
# 18. 頁面切換
# ==========================================
try:
    if page == "📰 新聞學習":
        show_news_page()
    elif page == "📚 我的單字庫":
        show_vocabulary_page()
    elif page == "🌱 雙語閱讀練習":
        show_reading_demo()
    elif page == "📝 單字測驗":
        st.caption("PRACTICE & GROW")
        show_quiz_page()

    elif page == "📊 我的學習旅程":
        st.caption("MY LEARNING JOURNEY")
        show_learning_dashboard()
except Exception as error:
    st.error(
        f"頁面執行發生錯誤：{error}"
    )
# ==========================================
# 19. 網頁頁尾
# ==========================================
st.divider()
st.caption(
    "LinguaDaily V08｜Python 期末專題"
)
st.caption(
    "新聞資料來源：BBC News、VnExpress。"
    "本站提供新聞摘要、互動閱讀與原文連結，"
    "完整文章僅於取得使用權限時提供。"
)
st.caption(
    "系統結合 Python 新聞分類、難度分析、"
    "加權推薦演算法、機器翻譯、"
    "詞彙擷取、語音合成、"
    "JSON 資料管理與隨機測驗。"
)

show_brand_footer()
