
# ==================================================
# LinguaDaily
# news_ui.py
# Version: V01
# 新聞卡片與演算法視覺化模組
# ==================================================

import math
import unicodedata
from html import escape

import streamlit as st

from ui_theme import (
    apply_brand_theme,
    render_html,
    show_article_tags,
    show_section_title
)


# ==================================================
# 1. 品牌色彩設定
# ==================================================

COLORS = {
    "primary": "#B94F36",
    "orange": "#E76F51",
    "yellow": "#E9B85F",
    "brown": "#89634D",
    "dark": "#5B3922",
    "muted": "#79553C",
    "track": "#EFE5DA",
    "border": "#EBD8C4",
    "background": "#FFF8F0",
    "white": "#FFFFFF"
}

RECOMMENDATION_INDICATORS = [
    (
        "閱讀程度符合度",
        "difficulty",
        40,
        COLORS["primary"]
    ),
    (
        "主題偏好符合度",
        "topic",
        35,
        COLORS["orange"]
    ),
    (
        "新聞時效性",
        "recency",
        15,
        COLORS["yellow"]
    ),
    (
        "分類信心程度",
        "confidence",
        10,
        COLORS["brown"]
    )
]


# ==================================================
# 2. 資料安全處理
# ==================================================

def safe_text(value):

    if value is None:
        return ""

    return escape(
        unicodedata.normalize(
            "NFC",
            str(value)
        )
    )


def safe_number(value, default=0):

    try:

        number = float(value)

        if not math.isfinite(number):
            return default

        return number

    except (TypeError, ValueError):

        return default


def calculate_percentage(value, maximum):

    value = safe_number(value)
    maximum = safe_number(maximum)

    if maximum <= 0:
        return 0.0

    return min(
        100.0,
        max(
            0.0,
            value / maximum * 100
        )
    )


def format_number(value):

    number = safe_number(value)

    if number == int(number):
        return str(int(number))

    return f"{number:.2f}".rstrip("0").rstrip(".")


# ==================================================
# 3. 新聞視覺化樣式
# ==================================================

def apply_news_ui_style():

    css = """
    <style>

    .ld-news-kicker {
        color: #B94F36;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.5px;
        margin-bottom: 8px;
    }

    .ld-news-title {
        color: #5B3922;
        font-size: clamp(20px, 2.4vw, 28px);
        font-weight: 700;
        line-height: 1.4;
        margin: 8px 0 10px;
        overflow-wrap: anywhere;
    }

    .ld-news-meta {
        color: #79553C;
        font-size: 12px;
        line-height: 1.6;
        margin-bottom: 12px;
        overflow-wrap: anywhere;
    }

    .ld-analysis-heading {
        color: #5B3922;
        font-size: 17px;
        font-weight: 700;
        margin: 14px 0 8px;
    }

    .ld-analysis-card {
        background: #FFF8F0;
        border: 1px solid #EBD8C4;
        border-radius: 12px;
        padding: 14px;
        margin: 8px 0;
    }

    .ld-analysis-label {
        color: #79553C;
        font-size: 12px;
        margin-bottom: 5px;
    }

    .ld-analysis-value {
        color: #5B3922;
        font-size: 24px;
        font-weight: 700;
        overflow-wrap: anywhere;
    }

    .ld-score-number {
        color: #B94F36;
        font-size: 30px;
        font-weight: 700;
    }

    .ld-score-unit {
        color: #79553C;
        font-size: 13px;
    }

    .ld-bar-label {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 12px;
        color: #79553C;
        font-size: 13px;
        margin-bottom: 6px;
    }

    .ld-bar-value {
        color: #5B3922;
        font-weight: 600;
        white-space: nowrap;
    }

    .ld-bar-track {
        background: #EFE5DA;
        height: 9px;
        border-radius: 20px;
        overflow: hidden;
    }

    .ld-bar-fill {
        height: 100%;
        border-radius: 20px;
    }

    .ld-bar-group {
        margin: 10px 0 14px;
    }

    .ld-keyword-chip {
        display: inline-block;
        color: #79553C;
        background: #F5E7D7;
        border: 1px solid #EBD8C4;
        border-radius: 20px;
        padding: 5px 10px;
        margin: 3px;
        font-size: 12px;
        overflow-wrap: anywhere;
        max-width: 100%;
    }

    .ld-reason-box {
        background: #FFF8F0;
        border-left: 3px solid #E9B85F;
        padding: 10px 14px;
        border-radius: 5px;
        margin: 10px 0;
        color: #79553C;
        font-size: 13px;
        line-height: 1.8;
    }

    </style>
    """

    st.markdown(
        css,
        unsafe_allow_html=True
    )


# ==================================================
# 4. 共用視覺元件
# ==================================================

def show_analysis_heading(title):

    render_html(
        f"""
        <div class="ld-analysis-heading">
            {safe_text(title)}
        </div>
        """
    )


def show_metric_card(label, value):

    render_html(
        f"""
        <div class="ld-analysis-card">
            <div class="ld-analysis-label">
                {safe_text(label)}
            </div>
            <div class="ld-analysis-value">
                {safe_text(value)}
            </div>
        </div>
        """
    )


def show_score_bar(
    label,
    value,
    maximum=100,
    color=None,
    suffix=None
):

    if color not in COLORS.values():
        color = COLORS["primary"]

    percentage = calculate_percentage(
        value,
        maximum
    )

    if suffix is None:

        display_value = (
            f"{format_number(value)}"
            f" / {format_number(maximum)}"
        )

    else:

        display_value = suffix

    render_html(
        f"""
        <div class="ld-bar-group">

            <div class="ld-bar-label">

                <span>
                    {safe_text(label)}
                </span>

                <span class="ld-bar-value">
                    {safe_text(display_value)}
                </span>

            </div>

            <div class="ld-bar-track">

                <div
                    class="ld-bar-fill"
                    style="
                        width:{percentage:.2f}%;
                        background:{color};
                    "
                ></div>

            </div>

        </div>
        """
    )


def normalize_keyword(item):

    if isinstance(item, dict):

        keyword = item.get(
            "keyword",
            item.get("word", "")
        )

        source = item.get(
            "source",
            item.get("location", "")
        )

        if keyword and source:

            return f"{keyword}（{source}）"

        if keyword:

            return str(keyword)

        return "、".join(
            str(value)
            for value in item.values()
        )

    if isinstance(item, (list, tuple)):

        return " · ".join(
            str(value)
            for value in item
        )

    return str(item)


def show_keyword_chips(
    keywords,
    empty_message="未偵測到相關詞彙"
):

    if not keywords:

        st.caption(empty_message)

        return

    if isinstance(keywords, str):

        keywords = [keywords]

    chips = []

    for item in keywords:

        keyword = normalize_keyword(item)

        if not keyword.strip():
            continue

        chips.append(
            f"""
            <span class="ld-keyword-chip">
                {safe_text(keyword)}
            </span>
            """
        )

    if chips:

        render_html(
            "".join(chips)
        )

    else:

        st.caption(empty_message)


# ==================================================
# 5. 新聞卡片標題
# ==================================================

def show_news_header(
    article,
    rank=None,
    index=None
):

    if rank is not None:

        kicker = f"TOP {rank:02d} · CURATED FOR YOU"

    elif index is not None:

        kicker = f"NEWS {index:02d} · DAILY NEWS"

    else:

        kicker = "THE DAILY LANGUAGE EDITION"

    title = article.get(
        "title",
        "未提供新聞標題"
    )

    source = article.get(
        "source",
        "未知來源"
    )

    published = article.get(
        "published",
        "未提供日期"
    )

    render_html(
        f"""
        <div class="ld-news-kicker">
            {safe_text(kicker)}
        </div>

        <div class="ld-news-title" lang="{'vi' if article.get('language') == 'Vietnamese' else 'en'}">
            {safe_text(title)}
        </div>

        <div class="ld-news-meta">
            {safe_text(source)}
            ·
            {safe_text(published)}
        </div>
        """
    )

    show_article_tags(
        article.get("language", "未知"),
        article.get("difficulty_level", "未分析"),
        article.get("topic", "未分類")
    )


# ==================================================
# 6. 新聞分類分析
# ==================================================

def show_category_analysis(article):

    st.caption("CATEGORY ANALYSIS")

    show_analysis_heading(
        "新聞主題分類"
    )

    topic = article.get(
        "topic",
        "未分類"
    )

    topic_score = article.get(
        "topic_score",
        0
    )

    confidence = safe_number(
        article.get(
            "classification_confidence",
            0
        )
    )

    col1, col2 = st.columns(2)

    with col1:

        show_metric_card(
            "新聞主題",
            topic
        )

    with col2:

        show_metric_card(
            "分類分數",
            format_number(topic_score)
        )

    show_score_bar(
        "分類信心程度",
        confidence,
        100,
        COLORS["primary"],
        suffix=f"{confidence:.2f}%"
    )

    show_analysis_heading(
        "各主題分類分數"
    )

    scores = article.get(
        "all_topic_scores",
        {}
    )

    if isinstance(scores, dict) and scores:

        ordered_scores = sorted(
            scores.items(),
            key=lambda item: safe_number(item[1]),
            reverse=True
        )

        maximum = max(
            [
                safe_number(score)
                for score in scores.values()
            ] + [1]
        )

        for name, score in ordered_scores:

            color = (
                COLORS["primary"]
                if name == topic
                else COLORS["yellow"]
            )

            show_score_bar(
                name,
                score,
                maximum,
                color,
                suffix=format_number(score)
            )

        st.caption(
            "長條圖以本篇新聞的最高分類分數"
            "作為相對比較基準。"
        )

    else:

        st.info(
            "目前沒有各主題分類分數。"
        )

    show_analysis_heading(
        "命中關鍵詞"
    )

    show_keyword_chips(
        article.get(
            "matched_keywords",
            []
        ),
        "未命中分類關鍵詞"
    )

    st.caption(
        "分類信心程度為關鍵字分數"
        "所估算的相對指標，"
        "並非實際分類正確率。"
    )


# ==================================================
# 7. 閱讀難度分析
# ==================================================

def show_difficulty_analysis(article):

    st.caption("READING DIFFICULTY")

    difficulty = article.get(
        "difficulty"
    )

    if not isinstance(difficulty, dict):

        st.info(
            "目前尚無閱讀難度分析資料。"
        )

        return

    if not difficulty:

        st.info(
            "目前尚無閱讀難度分析資料。"
        )

        return

    score = safe_number(
        difficulty.get(
            "difficulty_score",
            article.get("difficulty_score", 0)
        )
    )

    level = difficulty.get(
        "difficulty_level",
        article.get(
            "difficulty_level",
            "未分析"
        )
    )

    render_html(
        f"""
        <div class="ld-analysis-card">

            <div class="ld-analysis-label">
                閱讀難度 · {safe_text(level)}
            </div>

            <span class="ld-score-number">
                {format_number(score)}
            </span>

            <span class="ld-score-unit">
                / 100
            </span>

        </div>
        """
    )

    show_score_bar(
        "閱讀難度分數",
        score,
        100,
        COLORS["primary"]
    )

    unit = difficulty.get(
        "analysis_unit",
        "單字"
    )

    col1, col2 = st.columns(2)

    with col1:

        show_metric_card(
            f"{unit}數量",
            format_number(
                difficulty.get(
                    "word_count",
                    0
                )
            )
        )

    with col2:

        show_metric_card(
            "句子數量",
            format_number(
                difficulty.get(
                    "sentence_count",
                    0
                )
            )
        )

    col3, col4 = st.columns(2)

    with col3:

        show_metric_card(
            "平均句子長度",
            format_number(
                difficulty.get(
                    "avg_sentence_length",
                    0
                )
            )
        )

    with col4:

        ratio = safe_number(
            difficulty.get(
                "complex_ratio",
                0
            )
        )

        show_metric_card(
            "複雜詞彙比例",
            f"{ratio:.2f}%"
        )

    complex_count = format_number(
        difficulty.get(
            "complex_count",
            0
        )
    )

    show_analysis_heading(
        f"複雜詞彙（命中 {complex_count} 次）"
    )

    show_keyword_chips(
        difficulty.get(
            "complex_words",
            []
        )
    )

    st.caption(
        "閱讀難度為規則式演算法估算結果，"
        "並非正式語言能力分級認證。"
        "英文與越南文採用不同的分析方式。"
    )


# ==================================================
# 8. 推薦分數視覺化
# ==================================================


def show_recommendation_score(article):

    score = safe_number(
        article.get(
            "recommendation_score",
            0
        )
    )

    percentage = calculate_percentage(
        score,
        100
    )

    render_html(
        f"""
        <div class="ld-analysis-card"
             style="padding:12px 16px;">

            <div style="
                display:flex;
                align-items:center;
                justify-content:space-between;
                gap:12px;
                margin-bottom:10px;
            ">

                <div>

                    <div style="
                        color:#89634D;
                        font-size:11px;
                        letter-spacing:1px;
                        font-weight:600;
                    ">
                        PERSONALIZED MATCH
                    </div>

                    <div style="
                        color:#5B3922;
                        font-size:14px;
                        font-weight:600;
                    ">
                        個人化推薦分數
                    </div>

                </div>

                <div style="white-space:nowrap;">

                    <span class="ld-score-number">
                        {format_number(score)}
                    </span>

                    <span class="ld-score-unit">
                        / 100
                    </span>

                </div>

            </div>

            <div class="ld-bar-track">

                <div
                    class="ld-bar-fill"
                    style="
                        width:{percentage:.2f}%;
                        background:#B94F36;
                    "
                ></div>

            </div>

        </div>
        """
    )



def show_recommendation_reasons(article):

    reasons = article.get(
        "recommendation_reasons",
        []
    )

    if not reasons:

        return

    if isinstance(reasons, str):

        reasons = [reasons]

    content = "<br>".join(
        f"• {safe_text(reason)}"
        for reason in reasons
    )

    render_html(
        f"""
        <div class="ld-reason-box">
            <strong>為什麼推薦這篇新聞？</strong>
            <br>
            {content}
        </div>
        """
    )


def show_recommendation_analysis(article):

    st.caption(
        "PERSONALIZED RECOMMENDATION"
    )

    details = article.get(
        "recommendation_details",
        {}
    )

    if not isinstance(details, dict):

        st.info(
            "目前尚無推薦分數分析資料。"
        )

        return

    if not details:

        st.info(
            "目前尚無推薦分數分析資料。"
        )

        return

    show_analysis_heading(
        "推薦分數組成"
    )

    for label, key, maximum, color in (
        RECOMMENDATION_INDICATORS
    ):

        if key not in details:

            st.caption(
                f"{label}：未提供資料"
            )

            continue

        show_score_bar(
            label,
            details[key],
            maximum,
            color
        )

    st.caption(
        "推薦分數由閱讀程度（40%）、"
        "主題偏好（35%）、"
        "新聞時效性（15%）及"
        "分類信心程度（10%）組成，"
        "不代表語言能力測驗成績。"
    )


# ==================================================
# 9. 整合新聞分析介面
# ==================================================

def show_news_analysis(article):

    with st.expander(
        "查看分類與難度分析依據"
    ):

        tab1, tab2 = st.tabs([
            "新聞分類",
            "閱讀難度"
        ])

        with tab1:

            show_category_analysis(article)

        with tab2:

            show_difficulty_analysis(article)


# ==================================================
# 10. 建立預覽測試資料
# ==================================================

def create_demo_article(
    language="English"
):

    article = {

        "title":
            "How Technology Changes Our Daily Lives",

        "source":
            "LinguaDaily Preview",

        "published":
            "2026-12-10",

        "language":
            language,

        "topic":
            "科技新知",

        "topic_score":
            8,

        "difficulty_level":
            "中級",

        "difficulty_score":
            58,

        "classification_confidence":
            80.0,

        "matched_keywords": [
            "technology",
            "digital tools",
            "innovation"
        ],

        "all_topic_scores": {
            "科技新知": 8,
            "生活文化": 2,
            "國際時事": 0,
            "商業經濟": 0,
            "時尚設計": 0,
            "旅遊探索": 0
        },

        "summary":
            "Technology creates new opportunities "
            "for learning and communication.",

        "difficulty": {

            "analysis_unit": "單字",

            "word_count": 37,

            "sentence_count": 2,

            "avg_sentence_length": 18.5,

            "complex_count": 7,

            "complex_ratio": 18.92,

            "complex_words": [
                "technology",
                "communication",
                "opportunities",
                "innovation"
            ],

            "difficulty_score": 58,

            "difficulty_level": "中級"
        },

        "recommendation_score":
            92,

        "recommendation_details": {
            "difficulty": 40,
            "topic": 35,
            "recency": 9,
            "confidence": 8
        },

        "recommendation_reasons": [
            "符合目前的閱讀程度",
            "符合偏好的科技主題",
            "新聞具有一定時效性"
        ]
    }

    if language == "Vietnamese":

        article["title"] = (
            "Công nghệ thay đổi "
            "cuộc sống hằng ngày"
        )

        article["summary"] = (
            "Công nghệ mang đến nhiều "
            "cơ hội học tập và giao tiếp."
        )

        article["matched_keywords"] = [
            "công nghệ",
            "kỹ thuật số"
        ]

        article["difficulty"] = {

            "analysis_unit": "文字單位",

            "word_count": 120,

            "sentence_count": 8,

            "avg_sentence_length": 15,

            "complex_count": 4,

            "complex_ratio": 3.33,

            "complex_words": [
                "công nghệ",
                "phát triển",
                "quản lý"
            ],

            "difficulty_score": 47,

            "difficulty_level": "中級"
        }

        article["difficulty_score"] = 47

    return article


# ==================================================
# 11. 自動化測試
# ==================================================

def run_tests():

    tests = [

        (
            "正常數值處理",
            safe_number("58") == 58
        ),

        (
            "空值處理",
            safe_number(None) == 0
        ),

        (
            "無效數值處理",
            safe_number("abc") == 0
        ),

        (
            "無限值處理",
            safe_number(float("inf")) == 0
        ),

        (
            "NaN 處理",
            safe_number(float("nan")) == 0
        ),

        (
            "一般百分比",
            calculate_percentage(40, 100) == 40
        ),

        (
            "滿分百分比",
            calculate_percentage(40, 40) == 100
        ),

        (
            "零分百分比",
            calculate_percentage(0, 100) == 0
        ),

        (
            "負數百分比限制",
            calculate_percentage(-10, 100) == 0
        ),

        (
            "超出滿分限制",
            calculate_percentage(120, 100) == 100
        ),

        (
            "除以零保護",
            calculate_percentage(10, 0) == 0
        ),

        (
            "HTML 安全轉換",
            safe_text("<script>")
            == "&lt;script&gt;"
        ),

        (
            "關鍵詞字典處理",
            normalize_keyword({
                "keyword": "technology",
                "source": "標題"
            }) == "technology（標題）"
        ),

        (
            "推薦權重總和",
            sum(
                item[2]
                for item in RECOMMENDATION_INDICATORS
            ) == 100
        ),

        (
            "推薦測試分數一致",
            sum(
                create_demo_article()[
                    "recommendation_details"
                ].values()
            ) == 92
        ),

        (
            "英文分析單位",
            create_demo_article()[
                "difficulty"
            ]["analysis_unit"] == "單字"
        ),

        (
            "越南文分析單位",
            create_demo_article("Vietnamese")[
                "difficulty"
            ]["analysis_unit"] == "文字單位"
        )
    ]

    passed = 0

    print("=" * 60)
    print("LinguaDaily 新聞視覺化模組測試")
    print("=" * 60)

    for name, result in tests:

        if result:

            passed += 1

            print(f"[PASS] {name}")

        else:

            print(f"[FAIL] {name}")

    print("=" * 60)

    print(
        f"測試結果：{passed}/{len(tests)}"
    )

    print("=" * 60)

    assert passed == len(tests), (
        "新聞視覺化模組存在未通過項目"
    )

    return passed


# ==================================================
# 12. 獨立網頁預覽
# ==================================================

def demo_app():

    st.set_page_config(
        page_title="LinguaDaily News UI Preview",
        page_icon="📰",
        layout="wide"
    )

    apply_brand_theme()

    apply_news_ui_style()

    show_section_title(
        "新聞視覺化預覽",
        "NEWS EXPERIENCE"
    )

    st.info(
        "此頁面使用模擬資料，"
        "不會修改正式新聞或學習紀錄。"
    )

    language = st.sidebar.radio(
        "預覽語言",
        [
            "English",
            "Vietnamese"
        ]
    )

    mode = st.sidebar.radio(
        "預覽模式",
        [
            "推薦新聞",
            "一般新聞",
            "零分測試",
            "缺少分析資料"
        ]
    )

    article = create_demo_article(
        language
    )

    if mode == "零分測試":

        article["topic_score"] = 0

        article["classification_confidence"] = 0

        article["all_topic_scores"] = {
            key: 0
            for key in article[
                "all_topic_scores"
            ]
        }

        article["matched_keywords"] = []

        article["recommendation_score"] = 0

        article["recommendation_details"] = {
            key: 0
            for key in article[
                "recommendation_details"
            ]
        }

        article["recommendation_reasons"] = []

        article["difficulty"][
            "difficulty_score"
        ] = 0

        article["difficulty"][
            "complex_count"
        ] = 0

        article["difficulty"][
            "complex_ratio"
        ] = 0

        article["difficulty"][
            "complex_words"
        ] = []

    elif mode == "缺少分析資料":

        article.pop(
            "difficulty",
            None
        )

        article.pop(
            "all_topic_scores",
            None
        )

        article.pop(
            "recommendation_details",
            None
        )

    with st.container(border=True):

        if mode == "一般新聞":

            show_news_header(
                article,
                index=1
            )

        else:

            show_news_header(
                article,
                rank=1
            )

            show_recommendation_score(
                article
            )

            show_recommendation_reasons(
                article
            )

            with st.expander(
                "查看推薦分數分析",
                expanded=True
            ):

                show_recommendation_analysis(
                    article
                )

        st.markdown("**新聞摘要**")

        st.write(
            article.get("summary", "")
        )

        show_news_analysis(
            article
        )

        st.caption(
            "正式整合後，此處將保留原有的"
            "新聞連結及語言學習功能。"
        )

    st.divider()

    st.caption(
        "LinguaDaily · News UI V01"
    )


# ==================================================
# 13. 程式執行入口
# ==================================================

if __name__ == "__main__":

    demo_app()
