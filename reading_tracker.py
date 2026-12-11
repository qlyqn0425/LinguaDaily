
from time_utils import taipei_now, taipei_today


# ============================================================
# LinguaDaily V07
# 新聞閱讀紀錄系統 V01
# reading_tracker.py
# ============================================================

import tempfile

from pathlib import Path
from datetime import datetime, timedelta
from collections import Counter

import streamlit as st

from learning_tracker import (
    load_history,
    record_reading,
    create_article_id
)


# ============================================================
# 1. 取得閱讀紀錄
# ============================================================

def get_reading_history(
    language="全部",
    keyword="",
    start_date=None,
    end_date=None,
    file_path=None
):

    history = load_history(file_path)

    records = history["reading_history"]

    keyword = keyword.strip().casefold()

    results = []

    for record in records:

        if language not in ["全部", "不限"]:

            if record["language"] != language:

                continue

        if keyword:

            searchable_text = " ".join([

                record.get("title", ""),

                record.get("category", ""),

                record.get("source", "")

            ]).casefold()

            if keyword not in searchable_text:

                continue

        if start_date:

            if record["date"] < str(start_date):

                continue

        if end_date:

            if record["date"] > str(end_date):

                continue

        results.append(record)

    return sorted(

        results,

        key=lambda item: item["timestamp"],

        reverse=True

    )


# ============================================================
# 2. 判斷今日是否完成閱讀
# ============================================================

def is_read_today(article, file_path=None):

    article_id = create_article_id(article)

    today = taipei_now().date().isoformat()

    records = get_reading_history(

        start_date=today,

        end_date=today,

        file_path=file_path

    )

    return any(

        item["article_id"] == article_id

        for item in records

    )


# ============================================================
# 3. 取得單篇文章閱讀次數
# ============================================================

def get_article_read_count(
    article,
    file_path=None
):

    article_id = create_article_id(article)

    records = get_reading_history(

        file_path=file_path

    )

    return sum(

        item["article_id"] == article_id

        for item in records

    )


# ============================================================
# 4. 取得今日閱讀篇數
# ============================================================

def get_today_reading_count(
    language="全部",
    file_path=None
):

    today = taipei_now().date().isoformat()

    records = get_reading_history(

        language=language,

        start_date=today,

        end_date=today,

        file_path=file_path

    )

    return len(records)


# ============================================================
# 5. 閱讀成果統計
# ============================================================

def get_reading_statistics(file_path=None):

    records = get_reading_history(

        file_path=file_path

    )

    today = taipei_now().date()

    week_start = (

        today - timedelta(days=6)

    ).isoformat()

    today_text = today.isoformat()

    language_counts = Counter(

        item["language"]

        for item in records

    )

    category_counts = Counter(

        item.get("category", "其他")

        for item in records

    )

    difficulty_counts = Counter(

        item.get("difficulty_level", "不限")

        for item in records

    )

    today_count = sum(

        item["date"] == today_text

        for item in records

    )

    weekly_count = sum(

        week_start <= item["date"] <= today_text

        for item in records

    )

    unique_articles = {

        item["article_id"]

        for item in records

    }

    active_dates = {

        item["date"]

        for item in records

    }

    total = len(records)

    english = language_counts.get(
        "English", 0
    )

    vietnamese = language_counts.get(
        "Vietnamese", 0
    )

    return {

        "total_readings": total,

        "unique_articles": len(unique_articles),

        "today_readings": today_count,

        "weekly_readings": weekly_count,

        "reading_days": len(active_dates),

        "english_readings": english,

        "vietnamese_readings": vietnamese,

        "english_percentage": (

            round(english / total * 100, 1)

            if total else 0

        ),

        "vietnamese_percentage": (

            round(vietnamese / total * 100, 1)

            if total else 0

        ),

        "category_distribution": dict(
            category_counts
        ),

        "difficulty_distribution": dict(
            difficulty_counts
        )

    }


# ============================================================
# 6. 閱讀完成按鈕
# ============================================================

def show_reading_completion(
    article,
    widget_key="reading",
    file_path=None
):

    article_id = create_article_id(article)

    button_key = (

        f"complete_reading_{widget_key}_"

        f"{article_id[:16]}"

    )

    completed = is_read_today(

        article,

        file_path

    )

    with st.container(border=True):

        st.markdown("#### 📖 閱讀學習紀錄")

        if completed:

            st.success("✓ 今日已完成此篇閱讀")

        else:

            st.caption(

                "閱讀完畢後，請記錄你的學習成果。"

            )

        clicked = st.button(

            "✓ 今日已完成閱讀"

            if completed

            else "✓ 標記閱讀完成",

            key=button_key,

            disabled=completed,

            use_container_width=True

        )

        if clicked:

            success, message = record_reading(

                article,

                file_path

            )

            if success:

                st.rerun()

            else:

                st.warning(message)

        col1, col2 = st.columns(2)

        with col1:

            st.metric(

                "今日閱讀篇數",

                get_today_reading_count(

                    file_path=file_path

                )

            )

        with col2:

            st.metric(

                "此篇累計閱讀次數",

                get_article_read_count(

                    article,

                    file_path

                )

            )

    return completed


# ============================================================
# 7. 閱讀歷史介面
# ============================================================

def show_reading_history(
    widget_key="history",
    file_path=None
):

    st.subheader("📚 我的閱讀歷史")

    col1, col2 = st.columns(2)

    with col1:

        language = st.selectbox(

            "學習語言",

            ["全部", "English", "Vietnamese"],

            key=f"{widget_key}_language"

        )

    with col2:

        keyword = st.text_input(

            "搜尋閱讀紀錄",

            placeholder="輸入文章名稱或主題",

            key=f"{widget_key}_keyword"

        )

    col3, col4 = st.columns(2)

    with col3:

        start_date = st.date_input(

            "開始日期",

            value=None,

            key=f"{widget_key}_start"

        )

    with col4:

        end_date = st.date_input(

            "結束日期",

            value=None,

            key=f"{widget_key}_end"

        )

    if (

        start_date

        and end_date

        and start_date > end_date

    ):

        st.warning("開始日期不可晚於結束日期")

        return

    records = get_reading_history(

        language=language,

        keyword=keyword,

        start_date=start_date,

        end_date=end_date,

        file_path=file_path

    )

    st.caption(

        f"共找到 {len(records)} 筆閱讀紀錄"

    )

    if not records:

        st.info("目前沒有符合條件的閱讀紀錄")

        return

    for record in records:

        with st.container(border=True):

            st.markdown(

                f"**{record['title']}**"

            )

            st.caption(

                f"{record['date']} ｜ "

                f"{record['language']} ｜ "

                f"{record.get('category', '其他')} ｜ "

                f"{record.get('difficulty_level', '不限')}"

            )

            if record.get("source"):

                st.caption(

                    "來源：" + record["source"]

                )

            url = record.get("url", "")

            if url.startswith(
                ("https://", "http://")
            ):

                st.link_button(

                    "查看原始文章",

                    url

                )


# ============================================================
# 8. 建立示範文章
# ============================================================

def create_demo_articles():

    return [

        {

            "title": "Technology and Daily Life",

            "language": "English",

            "category": "科技新知",

            "difficulty_level": "初級",

            "source": "LinguaDaily",

            "url": "",

            "content": (

                "Modern technology is changing "

                "our daily life. Students use "

                "digital tools to improve their "

                "learning efficiency. Technology "

                "also helps people communicate "

                "with friends around the world."

            )

        },

        {

            "title": "Công nghệ và cuộc sống",

            "language": "Vietnamese",

            "category": "科技新知",

            "difficulty_level": "初級",

            "source": "LinguaDaily",

            "url": "",

            "content": (

                "Công nghệ đang thay đổi "

                "cuộc sống của chúng ta. "

                "Sinh viên sử dụng các công cụ "

                "kỹ thuật số để học tập hiệu quả hơn. "

                "Công nghệ cũng giúp mọi người "

                "kết nối với bạn bè trên thế giới."

            )

        }

    ]


# ============================================================
# 9. 自動測試
# ============================================================

def run_tests():

    print("=" * 60)

    print("LinguaDaily V07 閱讀紀錄系統測試")

    print("=" * 60)

    with tempfile.TemporaryDirectory() as folder:

        test_file = (

            Path(folder)

            / "reading_test.json"

        )

        english, vietnamese = create_demo_articles()

        passed = 0

        def check(condition, description):

            nonlocal passed

            assert condition, description

            passed += 1

            print("[PASS]", description)

        # 測試 1

        check(

            not is_read_today(
                english, test_file
            ),

            "初始閱讀狀態正常"

        )

        # 測試 2

        success, message = record_reading(

            english, test_file

        )

        check(success, "英文閱讀紀錄新增")

        # 測試 3

        success, message = record_reading(

            vietnamese, test_file

        )

        check(success, "越南文閱讀紀錄新增")

        # 測試 4

        check(

            is_read_today(
                english, test_file
            ),

            "今日閱讀狀態判斷"

        )

        # 測試 5

        success, message = record_reading(

            english, test_file

        )

        check(

            not success,

            "防止同日重複閱讀"

        )

        # 測試 6

        check(

            get_today_reading_count(

                file_path=test_file

            ) == 2,

            "今日閱讀篇數正確"

        )

        # 測試 7

        check(

            get_article_read_count(

                english, test_file

            ) == 1,

            "單篇文章閱讀次數正確"

        )

        # 測試 8

        check(

            len(get_reading_history(

                language="English",

                file_path=test_file

            )) == 1,

            "英文閱讀紀錄篩選"

        )

        # 測試 9

        check(

            len(get_reading_history(

                language="Vietnamese",

                file_path=test_file

            )) == 1,

            "越南文閱讀紀錄篩選"

        )

        # 測試 10

        check(

            len(get_reading_history(

                keyword="technology",

                file_path=test_file

            )) == 1,

            "關鍵字搜尋"

        )

        # 測試 11

        today = taipei_now().date()

        check(

            len(get_reading_history(

                start_date=today,

                end_date=today,

                file_path=test_file

            )) == 2,

            "日期篩選"

        )

        # 測試 12

        tomorrow = today + timedelta(days=1)

        check(

            len(get_reading_history(

                start_date=tomorrow,

                file_path=test_file

            )) == 0,

            "無符合日期紀錄處理"

        )

        # 測試 13

        statistics = get_reading_statistics(

            test_file

        )

        check(

            statistics["total_readings"] == 2

            and statistics["unique_articles"] == 2

            and statistics["weekly_readings"] == 2,

            "閱讀成果統計"

        )

        # 測試 14

        check(

            statistics["english_percentage"] == 50

            and statistics["vietnamese_percentage"] == 50,

            "雙語閱讀比例統計"

        )

        # 測試 15

        check(

            statistics["category_distribution"]

            .get("科技新知") == 2,

            "閱讀主題分布統計"

        )

        # 測試 16

        check(

            statistics["difficulty_distribution"]

            .get("初級") == 2,

            "閱讀難度分布統計"

        )

        # 測試 17

        check(

            len(get_reading_history(

                keyword="不存在的文章",

                file_path=test_file

            )) == 0,

            "無符合搜尋結果處理"

        )

        # 測試 18

        from learning_tracker import save_history

        history = load_history(test_file)

        yesterday = (

            today - timedelta(days=1)

        ).isoformat()

        for item in history["reading_history"]:

            if item["article_id"] == create_article_id(
                english
            ):

                item["date"] = yesterday

                item["timestamp"] = (

                    yesterday + "T12:00:00"

                )

        save_history(history, test_file)

        success, message = record_reading(

            english, test_file

        )

        check(

            success

            and get_article_read_count(

                english, test_file

            ) == 2,

            "跨日重新閱讀紀錄"

        )

        print("\n" + "=" * 60)

        print("初始閱讀成果統計")

        print("=" * 60)

        for key, value in statistics.items():

            print(f"{key}: {value}")

        print("\n" + "=" * 60)

        print(f"自動測試：{passed}/18 項通過")

        print("測試資料已隔離")

        print("=" * 60)


# ============================================================
# 10. Streamlit 獨立測試網頁
# ============================================================

def demo_app():

    st.set_page_config(

        page_title="LinguaDaily 閱讀紀錄測試",

        page_icon="🌿",

        layout="wide"

    )

    st.title("🌿 LinguaDaily")

    st.subheader("V07 閱讀紀錄系統測試")

    st.caption(

        "此頁面使用獨立測試資料，"

        "不影響正式學習紀錄。"

    )

    demo_file = (

        Path(__file__).resolve().parent

        / "data"

        / "reading_demo_history.json"

    )

    statistics = get_reading_statistics(

        demo_file

    )

    cols = st.columns(4)

    metrics = [

        ("今日閱讀", statistics["today_readings"]),

        ("累計閱讀", statistics["total_readings"]),

        ("英文閱讀", statistics["english_readings"]),

        ("越南文閱讀", statistics["vietnamese_readings"])

    ]

    for column, (label, value) in zip(

        cols, metrics

    ):

        column.metric(label, value)

    language = st.sidebar.radio(

        "學習語言",

        ["English", "Vietnamese"]

    )

    if st.sidebar.button("清除示範紀錄"):

        if demo_file.exists():

            demo_file.unlink()

        st.rerun()

    articles = create_demo_articles()

    for article in articles:

        if article["language"] != language:

            continue

        with st.container(border=True):

            st.header(article["title"])

            st.caption(

                f"{article['language']} ｜ "

                f"{article['difficulty_level']} ｜ "

                f"{article['category']}"

            )

            st.write(article["content"])

            show_reading_completion(

                article,

                widget_key="demo",

                file_path=demo_file

            )

    st.divider()

    show_reading_history(

        widget_key="demo_history",

        file_path=demo_file

    )


# ============================================================
# 11. 主程式入口
# ============================================================

if __name__ == "__main__":

    demo_app()
