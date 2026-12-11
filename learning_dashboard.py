
from time_utils import taipei_now, taipei_today


# ============================================================
# LinguaDaily V07
# 學習成果儀表板 V01
# learning_dashboard.py
# ============================================================

import tempfile

from pathlib import Path
from datetime import date, timedelta
from html import escape

import streamlit as st
import pandas as pd
import altair as alt

from learning_tracker import (
    load_history,
    save_history,
    record_reading,
    record_vocabulary,
    record_quiz
)

from learning_analytics import generate_learning_report

from reading_tracker import show_reading_history

from quiz_tracker import (
    show_quiz_history,
    show_frequent_wrong_words
)


# ============================================================
# 1. 基礎設定
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

DEMO_FILE = (
    BASE_DIR / "data" / "dashboard_demo_history.json"
)

COLORS = {
    "primary": "#507963",
    "secondary": "#A8C3B1",
    "light": "#DCE9DF",
    "accent": "#D5A35D",
    "english": "#507963",
    "vietnamese": "#B9D2C1"
}


# ============================================================
# 2. 儀表板樣式
# ============================================================


def apply_dashboard_style():

    st.markdown("""
    <style>

    /* ======================================
       學習旅程主標題
       ====================================== */

    .ld-dashboard-title {
        font-size: 34px;
        font-weight: 700;
        color: #5B3922;
        margin-bottom: 4px;
    }

    .ld-dashboard-subtitle {
        font-size: 15px;
        color: #89634D;
        margin-bottom: 24px;
    }

    /* ======================================
       連續學習紀錄卡片
       ====================================== */

    .ld-streak-card {
        background: #FCF6ED;
        border: 1px solid #EBD8C4;
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 15px;
        color: #79553C;
    }

    .ld-streak-number {
        font-size: 30px;
        font-weight: 700;
        color: #B94F36;
    }

    /* ======================================
       七日學習紀錄
       ====================================== */

    .ld-day {
        text-align: center;
        padding: 8px 2px;
        color: #89634D;
    }

    .ld-day-circle {
        width: 34px;
        height: 34px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 6px auto;
        font-size: 16px;
    }

    .ld-day-active {
        background: #B94F36;
        color: #FFFFFF;
        border: 1px solid #B94F36;
    }

    .ld-day-inactive {
        background: #FFF8F0;
        border: 1px solid #EBD8C4;
        color: #B99A7D;
    }

    /* ======================================
       學習儀表板成功提示訊息
       ====================================== */

    div[data-testid="stAlert"]
    div[data-baseweb="notification"]
    [data-testid="stMarkdownContainer"] {
        color: inherit;
    }

    </style>
    """, unsafe_allow_html=True)



# ============================================================
# 3. 累計學習成果
# ============================================================

def show_overview(report):

    overview = report["overview"]
    vocabulary = report["vocabulary"]
    progress = report["quiz_progress"]

    st.subheader("📊 累計學習成果")

    accuracy = (
        f"{progress['average_accuracy']:.1f}%"
        if progress["total_quizzes"] > 0
        else "尚無紀錄"
    )

    metrics = [
        ("累計閱讀", f"{overview['total_readings']} 篇"),
        ("收藏詞彙", f"{vocabulary['total']} 個"),
        ("完成測驗", f"{overview['total_quizzes']} 次"),
        ("整體正確率", accuracy)
    ]

    columns = st.columns(4)

    for column, (label, value) in zip(columns, metrics):
        with column:
            with st.container(border=True):
                st.metric(label, value)


# ============================================================
# 4. 今日學習成果
# ============================================================

def show_today_activity(report):

    today = report["today"]

    st.subheader("☀️ 今日學習成果")

    st.caption(today["date"])

    columns = st.columns(3)

    columns[0].metric(
        "今日閱讀",
        f"{today['readings']} 篇"
    )

    columns[1].metric(
        "今日收藏",
        f"{today['collected_words']} 個"
    )

    columns[2].metric(
        "今日測驗",
        f"{today['quizzes']} 次"
    )

    # ======================================
    # 今日學習成果品牌提示框
    # ======================================

    total_activity = today["total_activity"]

    if total_activity == 0:

        message = (
            "今天尚未記錄學習活動，"
            "從一篇文章或一個單字開始吧！"
        )

        icon = "📖"

    else:

        message = (
            f"今天已完成 "
            f"<strong>{total_activity}</strong>"
            f" 項學習活動！"
            f"每天進步一點，累積更多可能。"
        )

        icon = "✦"

    st.html(
        f"""
        <div style="
            background: #F8E8CD;
            border: 1px solid #EBD8C4;
            border-left: 4px solid #E9B85F;
            border-radius: 10px;
            padding: 14px 16px;
            margin: 8px 0;
            color: #79553C;
            font-size: 14px;
            line-height: 1.7;
        ">
            <span style="
                color: #B94F36;
                font-weight: 700;
                margin-right: 6px;
            ">
                {icon}
            </span>
            {message}
        </div>
        """
    )


# ============================================================
# 5. 連續學習天數
# ============================================================

def show_learning_streak(report):

    streak = report["streak"]
    weekly = report["weekly"]

    st.subheader("🔥 連續學習紀錄")

    current = streak["current_streak"]
    longest = streak["longest_streak"]
    active_days = streak["active_days"]

    st.markdown(f"""
    <div class="ld-streak-card">
        <div>LEARNING STREAK</div>
        <div class="ld-streak-number">
            連續學習 {current} 天
        </div>
        <div>
            最長紀錄：{longest} 天
            ｜ 累計學習：{active_days} 天
        </div>
    </div>
    """, unsafe_allow_html=True)

    columns = st.columns(7)

    for column, item in zip(
        columns, weekly["daily_activity"]
    ):

        active = item["total"] > 0

        css_class = (
            "ld-day-active"
            if active
            else "ld-day-inactive"
        )

        symbol = "✓" if active else "–"

        day_label = escape(
            item["date"][5:].replace("-", "/")
        )

        with column:
            st.markdown(f"""
            <div class="ld-day">
                <div>{day_label}</div>
                <div class="ld-day-circle {css_class}">
                    {symbol}
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.caption(
        f"近七日學習活躍度："
        f"{weekly['activity_rate']:.1f}%"
    )


# ============================================================
# 6. 近七日學習活動圖表
# ============================================================

# ==========================================
# V08 學習成果圖表品牌配色
# ==========================================

CHART_COLORS = {

    "primary": "#B94F36",

    "secondary": "#E9B85F",

    "accent": "#89634D",

    "english": "#B94F36",

    "vietnamese": "#E9B85F",

    "not_started": "#B99A7D",

    "learning": "#E9B85F",

    "mastered": "#B94F36",

    "background": "#FCF6ED",

    "grid": "#E5D7C9",

    "text": "#89634D",

    "title": "#5B3922",

    "track": "#EFE5DA"

}


# ==========================================
# 共用 Altair 圖表品牌樣式
# ==========================================

def apply_chart_theme(chart):

    return (

        chart

        .configure(
            background=CHART_COLORS["background"],
            font="Microsoft JhengHei"
        )

        .configure_view(
            stroke=None
        )

        .configure_axis(

            labelColor=CHART_COLORS["text"],

            titleColor=CHART_COLORS["title"],

            labelFontSize=12,

            titleFontSize=13,

            labelPadding=8,

            titlePadding=12,

            gridColor=CHART_COLORS["grid"],

            gridDash=[3, 3],

            domainColor=CHART_COLORS["grid"],

            tickColor=CHART_COLORS["grid"]

        )

        .configure_legend(

            labelColor=CHART_COLORS["text"],

            titleColor=CHART_COLORS["title"],

            labelFontSize=12,

            titleFontSize=13,

            symbolSize=110,

            padding=12

        )

        .configure_title(

            color=CHART_COLORS["title"],

            fontSize=16,

            anchor="start"

        )

    )

def build_weekly_dataframe(report):

    rows = []

    for item in report["weekly"]["daily_activity"]:

        for key, label in [
            ("reading", "閱讀"),
            ("vocabulary", "詞彙"),
            ("quiz", "測驗")
        ]:

            rows.append({
                "日期": item["date"],
                "學習類型": label,
                "活動次數": item[key]
            })

    return pd.DataFrame(
        rows,
        columns=["日期", "學習類型", "活動次數"]
    )



def show_weekly_chart(report):

    st.subheader("📅 近七日學習活動")

    st.caption(
        "WEEKLY LEARNING ACTIVITY"
    )

    dataframe = build_weekly_dataframe(
        report
    )

    chart = alt.Chart(dataframe).mark_bar(

        cornerRadiusTopLeft=4,

        cornerRadiusTopRight=4

    ).encode(

        x=alt.X(

            "日期:O",

            title=None,

            sort="ascending",

            axis=alt.Axis(
                labelAngle=0,
                grid=False
            )

        ),

        xOffset=alt.XOffset(

            "學習類型:N",

            sort=[
                "閱讀",
                "詞彙",
                "測驗"
            ]

        ),

        y=alt.Y(

            "活動次數:Q",

            title="活動次數",

            scale=alt.Scale(
                zero=True
            ),

            axis=alt.Axis(
                tickMinStep=1
            )

        ),

        color=alt.Color(

            "學習類型:N",

            scale=alt.Scale(

                domain=[
                    "閱讀",
                    "詞彙",
                    "測驗"
                ],

                range=[
                    CHART_COLORS["primary"],
                    CHART_COLORS["secondary"],
                    CHART_COLORS["accent"]
                ]

            ),

            legend=alt.Legend(

                title=None,

                orient="bottom",

                direction="horizontal"

            )

        ),

        tooltip=[

            alt.Tooltip(
                "日期:O",
                title="日期"
            ),

            alt.Tooltip(
                "學習類型:N",
                title="學習類型"
            ),

            alt.Tooltip(
                "活動次數:Q",
                title="活動次數",
                format=".0f"
            )

        ]

    ).properties(

        height=280

    )

    chart = apply_chart_theme(
        chart
    )

    st.altair_chart(

        chart,

        use_container_width=True

    )

    if dataframe["活動次數"].sum() == 0:

        st.caption(
            "目前尚無近七日學習活動。"
        )



# ============================================================
# 7. 雙語學習分布
# ============================================================

def build_language_dataframe(report):

    languages = report["languages"]

    rows = []

    for language in ["English", "Vietnamese"]:

        item = languages[language]

        rows.append({
            "語言": language,
            "閱讀": item["readings"],
            "收藏詞彙": item["vocabulary"],
            "詞彙活動": item["vocabulary_events"],
            "測驗": item["quizzes"],
            "活動次數": item["activity"],
            "比例": item["percentage"]
        })

    return pd.DataFrame(rows)



def show_language_distribution(report):

    st.subheader("🌏 雙語學習分布")

    st.caption(
        "LANGUAGE DISTRIBUTION"
    )

    dataframe = build_language_dataframe(
        report
    )

    total = dataframe["活動次數"].sum()

    if total == 0:

        st.info(
            "尚無可分類的雙語學習活動。"
        )

    else:

        chart = alt.Chart(dataframe).mark_arc(

            innerRadius=65,

            outerRadius=105,

            cornerRadius=4,

            padAngle=0.025

        ).encode(

            theta=alt.Theta(
                "活動次數:Q"
            ),

            color=alt.Color(

                "語言:N",

                scale=alt.Scale(

                    domain=[
                        "English",
                        "Vietnamese"
                    ],

                    range=[
                        CHART_COLORS["english"],
                        CHART_COLORS["vietnamese"]
                    ]

                ),

                legend=alt.Legend(

                    title=None,

                    orient="bottom",

                    direction="horizontal"

                )

            ),

            tooltip=[

                alt.Tooltip(
                    "語言:N",
                    title="學習語言"
                ),

                alt.Tooltip(
                    "活動次數:Q",
                    title="活動次數",
                    format=".0f"
                ),

                alt.Tooltip(
                    "比例:Q",
                    title="比例 (%)",
                    format=".1f"
                )

            ]

        )

        center_data = pd.DataFrame({

            "total": [
                str(int(total))
            ],

            "label": [
                "學習活動"
            ]

        })

        center_number = alt.Chart(
            center_data
        ).mark_text(

            fontSize=32,

            fontWeight="bold",

            color=CHART_COLORS["title"],

            dy=-9

        ).encode(

            text="total:N"

        )

        center_label = alt.Chart(
            center_data
        ).mark_text(

            fontSize=12,

            color=CHART_COLORS["text"],

            dy=17

        ).encode(

            text="label:N"

        )

        chart = (

            chart

            + center_number

            + center_label

        ).properties(

            height=260

        )

        chart = apply_chart_theme(
            chart
        )

        st.altair_chart(

            chart,

            use_container_width=True

        )

    # ======================================
    # 保留原有雙語學習統計
    # ======================================

    columns = st.columns(2)

    for column, (_, item) in zip(

        columns,

        dataframe.iterrows()

    ):

        with column:

            st.metric(

                item["語言"],

                f"{item['比例']:.1f}%"

            )

            st.caption(

                f"閱讀 {item['閱讀']} 篇"

                f"｜收藏 {item['收藏詞彙']} 個"

                f"｜測驗 {item['測驗']} 次"

            )

    st.caption(

        "比例依學習活動次數計算，"

        "不代表實際學習時間；"

        "混合語言測驗不列入此比例。"

    )


# ============================================================
# 8. 詞彙掌握程度
# ============================================================



def show_vocabulary_mastery(report):

    st.subheader("📚 詞彙掌握程度")

    st.caption(
        "VOCABULARY MASTERY"
    )

    vocabulary = report["vocabulary"]

    total = vocabulary["total"]

    if total == 0:

        st.info(
            "目前尚未收藏詞彙。"
        )

        return

    # ======================================
    # 1. 詞彙掌握率
    # ======================================

    st.metric(
        "詞彙掌握率",
        f"{vocabulary['mastery_rate']:.1f}%"
    )

    # ======================================
    # 2. 學習狀態及品牌配色
    # ======================================

    statuses = [
        (
            "未學習",
            vocabulary["not_started"],
            CHART_COLORS["not_started"]
        ),
        (
            "學習中",
            vocabulary["learning"],
            CHART_COLORS["learning"]
        ),
        (
            "已熟悉",
            vocabulary["mastered"],
            CHART_COLORS["mastered"]
        )
    ]

    # ======================================
    # 3. 自訂 HTML 進度條
    # ======================================

    for label, count, color in statuses:

        ratio = count / total

        percentage = ratio * 100

        bar_width = min(
            max(percentage, 0.0),
            100.0
        )

        html_content = f"""
        <div class="ld-mastery-group">

            <div class="ld-mastery-label">
                <strong>{label}</strong>
                <span>
                    {count} 個（{percentage:.1f}%）
                </span>
            </div>

            <div class="ld-mastery-track"
                 role="progressbar"
                 aria-label="{label}"
                 aria-valuemin="0"
                 aria-valuemax="100"
                 aria-valuenow="{bar_width:.2f}">

                <div class="ld-mastery-fill"
                     style="width:{bar_width:.2f}%;
                            background:{color};">
                </div>

            </div>

        </div>
        """

        # 直接渲染 HTML，避免 Markdown 誤判

        st.html(html_content)

    # ======================================
    # 4. 統計說明
    # ======================================

    st.caption(
        "掌握率依單字庫中自行標記為"
        "「已熟悉」的詞彙比例計算。"
    )


# ============================================================
# 9. 測驗成績趨勢
# ============================================================

def build_quiz_dataframe(
    file_path=None,
    limit=10
):

    history = load_history(file_path)

    records = list(
        enumerate(history["quiz_history"])
    )

    records.sort(
        key=lambda pair: (
            pair[1]["timestamp"],
            pair[0]
        )
    )

    start_index = max(
        len(records) - limit,
        0
    )

    rows = []

    for index, (_, record) in enumerate(
        records[start_index:],
        start=start_index + 1
    ):

        rows.append({
            "測驗次數": index,
            "日期": record["date"],
            "語言": record["language"],
            "正確率": record["accuracy"],
            "答對": record["correct_count"],
            "總題數": record["total"]
        })

    return pd.DataFrame(
        rows,
        columns=[
            "測驗次數",
            "日期",
            "語言",
            "正確率",
            "答對",
            "總題數"
        ]
    )



def show_quiz_progress(

    report,

    file_path=None

):

    st.subheader("📈 測驗成績趨勢")

    st.caption(
        "QUIZ PERFORMANCE TREND"
    )

    progress = report["quiz_progress"]

    if progress["total_quizzes"] == 0:

        st.info(
            "完成單字測驗後，"
            "即可查看成績趨勢。"
        )

        return

    # ======================================
    # 保留原有測驗統計卡片
    # ======================================

    columns = st.columns(3)

    improvement = progress["improvement"]

    delta = (

        f"{improvement:+.1f} 個百分點"

        if improvement is not None

        else None

    )

    columns[0].metric(

        "最近一次",

        f"{progress['latest_accuracy']:.1f}%",

        delta=delta

    )

    columns[1].metric(

        "最高正確率",

        f"{progress['highest_accuracy']:.1f}%"

    )

    columns[2].metric(

        "整體正確率",

        f"{progress['average_accuracy']:.1f}%"

    )

    dataframe = build_quiz_dataframe(

        file_path=file_path

    )

    if dataframe.empty:

        st.info(
            "目前沒有可顯示的測驗紀錄。"
        )

        return

    # ======================================
    # 建立測驗趨勢共用資料
    # ======================================

    base = alt.Chart(dataframe).encode(

        x=alt.X(

            "測驗次數:O",

            title="測驗次數",

            sort="ascending",

            axis=alt.Axis(

                labelAngle=0,

                grid=False

            )

        ),

        y=alt.Y(

            "正確率:Q",

            title="正確率 (%)",

            scale=alt.Scale(

                domain=[0, 100]

            ),

            axis=alt.Axis(

                values=[
                    0,
                    25,
                    50,
                    75,
                    100
                ]

            )

        ),

        tooltip=[

            alt.Tooltip(
                "測驗次數:O",
                title="測驗次數"
            ),

            alt.Tooltip(
                "日期:O",
                title="日期"
            ),

            alt.Tooltip(
                "語言:N",
                title="語言"
            ),

            alt.Tooltip(
                "正確率:Q",
                title="正確率 (%)",
                format=".1f"
            ),

            alt.Tooltip(
                "答對:Q",
                title="答對題數"
            ),

            alt.Tooltip(
                "總題數:Q",
                title="總題數"
            )

        ]

    )

    # ======================================
    # 品牌折線
    # ======================================

    line = base.mark_line(

        color=CHART_COLORS["primary"],

        strokeWidth=3

    )

    # ======================================
    # 暖金色測驗節點
    # ======================================

    points = base.mark_point(

        filled=True,

        fill=CHART_COLORS["secondary"],

        stroke=CHART_COLORS["primary"],

        strokeWidth=2,

        size=100,

        opacity=1

    )

    # ======================================
    # 整合折線及節點
    # ======================================

    chart = (

        line

        + points

    ).properties(

        height=280

    )

    chart = apply_chart_theme(
        chart
    )

    st.altair_chart(

        chart,

        use_container_width=True

    )

    st.caption(

        "顯示最近十次測驗，"

        "進步幅度為相鄰兩次測驗的正確率差值。"

    )

# ============================================================
# 10. 個人化學習建議
# ============================================================

def show_learning_suggestions(report):

    st.subheader("💡 個人化學習建議")

    for index, suggestion in enumerate(
        report["suggestions"],
        start=1
    ):

        with st.container(border=True):

            st.markdown(
                f"**建議 {index:02d}**"
            )

            st.write(suggestion)


# ============================================================
# 11. 完整學習儀表板
# ============================================================

def show_learning_dashboard(
    vocabulary=None,
    file_path=None,
    widget_key="learning_dashboard"
):

    apply_dashboard_style()

    report = generate_learning_report(
        vocabulary=vocabulary,
        file_path=file_path
    )

    st.markdown("""
    <div class="ld-dashboard-title">
        🌿 我的學習旅程
    </div>
    <div class="ld-dashboard-subtitle">
        Small steps every day,
        big changes over time.
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs([
        "📊 學習總覽",
        "📖 閱讀歷史",
        "📝 測驗歷史"
    ])

    with tab1:

        show_overview(report)

        st.divider()

        show_today_activity(report)

        st.divider()

        show_learning_streak(report)

        show_weekly_chart(report)

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            show_language_distribution(report)

        with col2:

            show_vocabulary_mastery(report)

        st.divider()

        show_quiz_progress(
            report,
            file_path=file_path
        )

        st.divider()

        show_frequent_wrong_words(
            file_path=file_path
        )

        st.divider()

        show_learning_suggestions(report)

    with tab2:

        show_reading_history(
            widget_key=f"{widget_key}_reading",
            file_path=file_path
        )

    with tab3:

        show_quiz_history(
            widget_key=f"{widget_key}_quiz",
            file_path=file_path
        )

    st.caption(
        "LinguaDaily V07 ｜ My Learning Journey"
    )

    return report


# ============================================================
# 12. 建立模擬單字庫
# ============================================================

def create_demo_vocabulary():

    vocabulary = []

    for index in range(25):

        if index < 8:
            status = "未學習"

        elif index < 15:
            status = "學習中"

        else:
            status = "已熟悉"

        language = (
            "English"
            if index < 15
            else "Vietnamese"
        )

        vocabulary.append({
            "word": f"demo_word_{index + 1}",
            "language": language,
            "status": status
        })

    return vocabulary


# ============================================================
# 13. 建立模擬學習紀錄
# ============================================================

def create_demo_history(file_path):

    history = load_history(file_path)

    history["reading_history"] = []
    history["vocabulary_history"] = []
    history["quiz_history"] = []

    save_history(history, file_path)

    # 建立 12 筆閱讀紀錄

    for index in range(12):

        language = (
            "English"
            if index % 2 == 0
            else "Vietnamese"
        )

        article = {
            "title": f"Practice Article {index + 1}",
            "language": language,
            "category": "生活文化",
            "difficulty_level": "初級",
            "source": "LinguaDaily Demo"
        }

        record_reading(
            article,
            file_path=file_path
        )

    # 建立 15 筆詞彙活動

    for index in range(15):

        language = (
            "English"
            if index < 9
            else "Vietnamese"
        )

        record_vocabulary(
            f"demo_word_{index + 1}",
            language,
            file_path=file_path
        )

    # 建立五次測驗

    scores = [3, 4, 4, 4, 5]

    for index, correct in enumerate(scores):

        language = (
            "English"
            if index % 2 == 0
            else "Vietnamese"
        )

        wrong = 5 - correct

        wrong_questions = []

        if wrong > 0:

            wrong_questions.append({
                "word": (
                    "technology"
                    if language == "English"
                    else "công nghệ"
                ),
                "language": language,
                "user_answer": "文化",
                "correct_answer": "科技",
                "is_correct": False,
                "result_status": "答錯"
            })

        result = {
            "total": 5,
            "correct_count": correct,
            "wrong_count": wrong,
            "unanswered_count": 0,
            "wrong_questions": wrong_questions
        }

        record_quiz(
            result,
            language,
            quiz_id=f"dashboard_demo_{index + 1}",
            file_path=file_path
        )

    # 將模擬資料分布至最近五日

    history = load_history(file_path)

    today = taipei_today()

    for key in [
        "reading_history",
        "vocabulary_history",
        "quiz_history"
    ]:

        records = history[key]

        for index, item in enumerate(records):

            offset = 4 - (index % 5)

            activity_date = (
                today - timedelta(days=offset)
            ).isoformat()

            item["date"] = activity_date

            item["timestamp"] = (
                activity_date + "T12:00:00"
            )

    save_history(history, file_path)


# ============================================================
# 14. 自動測試
# ============================================================

def run_tests():

    print("=" * 60)
    print("LinguaDaily V07 學習儀表板測試")
    print("=" * 60)

    with tempfile.TemporaryDirectory() as folder:

        test_file = (
            Path(folder) / "dashboard_test.json"
        )

        passed = 0

        def check(condition, description):

            nonlocal passed

            assert condition, description

            passed += 1

            print("[PASS]", description)

        # 空白資料測試

        empty = generate_learning_report(
            [],
            test_file
        )

        check(
            empty["overview"]["total_readings"] == 0,
            "空白學習成果處理"
        )

        check(
            len(build_weekly_dataframe(empty)) == 21,
            "空白七日圖表資料"
        )

        check(
            build_quiz_dataframe(test_file).empty,
            "空白測驗趨勢資料"
        )

        check(
            build_language_dataframe(empty)[
                "活動次數"
            ].sum() == 0,
            "空白雙語分布處理"
        )

        # 建立模擬資料

        create_demo_history(test_file)

        vocabulary = create_demo_vocabulary()

        report = generate_learning_report(
            vocabulary,
            test_file
        )

        check(
            report["overview"]["total_readings"] == 12,
            "累計閱讀數據"
        )

        check(
            report["vocabulary"]["total"] == 25,
            "單字庫數據"
        )

        check(
            report["overview"]["total_quizzes"] == 5,
            "累計測驗數據"
        )

        check(
            report["quiz_progress"]["average_accuracy"] == 80,
            "整體測驗正確率"
        )

        check(
            report["streak"]["current_streak"] == 5,
            "連續學習天數"
        )

        check(
            report["vocabulary"]["mastery_rate"] == 40,
            "詞彙掌握率"
        )

        check(
            report["vocabulary"]["not_started"] == 8
            and report["vocabulary"]["learning"] == 7
            and report["vocabulary"]["mastered"] == 10,
            "詞彙狀態分布"
        )

        weekly = build_weekly_dataframe(report)

        check(
            len(weekly) == 21,
            "七日三類活動資料"
        )

        check(
            weekly["活動次數"].sum() == 32,
            "七日活動次數正確"
        )

        languages = build_language_dataframe(report)

        check(
            len(languages) == 2,
            "雙語圖表資料"
        )

        check(
            abs(languages["比例"].sum() - 100) < 0.2,
            "雙語比例計算"
        )

        trend = build_quiz_dataframe(test_file)

        check(
            len(trend) == 5,
            "測驗趨勢資料"
        )

        check(
            trend["正確率"].tolist()
            == [60, 80, 80, 80, 100],
            "測驗成績順序正確"
        )

        check(
            len(report["suggestions"]) > 0,
            "個人化建議資料"
        )

        # 確認重新建立不會累加模擬資料

        create_demo_history(test_file)

        reloaded = generate_learning_report(
            vocabulary,
            test_file
        )

        check(
            reloaded["overview"]["total_readings"] == 12
            and reloaded["overview"]["total_quizzes"] == 5,
            "模擬資料重建不重複累加"
        )

        print("\n" + "=" * 60)

        print("模擬儀表板成果")

        print("累計閱讀：", report["overview"]["total_readings"])
        print("收藏詞彙：", report["vocabulary"]["total"])
        print("累計測驗：", report["overview"]["total_quizzes"])
        print("整體正確率：", report["quiz_progress"]["average_accuracy"])
        print("連續學習：", report["streak"]["current_streak"])
        print("詞彙掌握率：", report["vocabulary"]["mastery_rate"])

        print("\n" + "=" * 60)

        print(f"自動測試：{passed}/19 項通過")

        print("測試資料已隔離")

        print("=" * 60)


# ============================================================
# 15. Streamlit 獨立測試網頁
# ============================================================

def demo_app():

    st.set_page_config(
        page_title="LinguaDaily 學習儀表板",
        page_icon="🌿",
        layout="wide"
    )

    st.sidebar.header("儀表板測試控制")

    mode = st.sidebar.radio(
        "資料模式",
        [
            "模擬學習成果",
            "空白學習成果",
            "正式學習成果"
        ]
    )

    if mode == "模擬學習成果":

        st.sidebar.caption(
            "使用獨立模擬資料，不影響正式紀錄。"
        )

        if not DEMO_FILE.exists():

            create_demo_history(DEMO_FILE)

        if st.sidebar.button("重新建立模擬資料"):

            create_demo_history(DEMO_FILE)

            st.rerun()

        st.info("目前顯示模擬學習成果。")

        show_learning_dashboard(
            vocabulary=create_demo_vocabulary(),
            file_path=DEMO_FILE,
            widget_key="demo_dashboard"
        )

    elif mode == "空白學習成果":

        empty_file = (
            BASE_DIR
            / "data"
            / "dashboard_empty_history.json"
        )

        load_history(empty_file)

        st.info("目前顯示空白測試資料。")

        show_learning_dashboard(
            vocabulary=[],
            file_path=empty_file,
            widget_key="empty_dashboard"
        )

    else:

        st.info(
            "目前讀取正式學習紀錄及個人單字庫。"
        )

        show_learning_dashboard(
            widget_key="real_dashboard"
        )


# ============================================================
# 16. 主程式入口
# ============================================================

if __name__ == "__main__":

    demo_app()
