
from time_utils import taipei_now, taipei_today

from chinese_utils import to_traditional_chinese

# ============================================================
# LinguaDaily V07
# 單字測驗歷史紀錄系統 V01
# quiz_tracker.py
# ============================================================

import tempfile

from pathlib import Path
from datetime import datetime, timedelta
from collections import Counter
from uuid import uuid4

import streamlit as st

from learning_tracker import (
    load_history,
    record_quiz
)


# ============================================================
# 1. 產生唯一測驗識別碼
# ============================================================

def create_quiz_id():

    return uuid4().hex


# ============================================================
# 2. 儲存測驗結果
# ============================================================

def save_quiz_result(
    result,
    language,
    quiz_id,
    file_path=None
):

    if not quiz_id:

        return False, "缺少測驗識別碼"

    return record_quiz(

        result,

        language,

        quiz_id=quiz_id,

        file_path=file_path

    )


# ============================================================
# 3. 取得測驗歷史
# ============================================================

def get_quiz_history(
    language="全部",
    start_date=None,
    end_date=None,
    file_path=None
):

    history = load_history(file_path)

    records = history["quiz_history"]

    results = []

    for record in records:

        if language not in ["全部", "不限"]:

            if record["language"] != language:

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
# 4. 判斷測驗是否已儲存
# ============================================================

def is_quiz_saved(
    quiz_id,
    file_path=None
):

    records = get_quiz_history(

        file_path=file_path

    )

    return any(

        item["id"] == quiz_id

        for item in records

    )


# ============================================================
# 5. 測驗成果統計
# ============================================================

def get_quiz_statistics(
    language="全部",
    file_path=None
):

    records = get_quiz_history(

        language=language,

        file_path=file_path

    )

    total_quizzes = len(records)

    total_questions = sum(

        item["total"]

        for item in records

    )

    total_correct = sum(

        item["correct_count"]

        for item in records

    )

    total_wrong = sum(

        item["wrong_count"]

        for item in records

    )

    total_unanswered = sum(

        item.get("unanswered_count", 0)

        for item in records

    )

    accuracies = [

        item["accuracy"]

        for item in records

    ]

    language_counts = Counter(

        item["language"]

        for item in records

    )

    today = taipei_now().date().isoformat()

    average_accuracy = (

        round(

            total_correct

            / total_questions

            * 100,

            2

        )

        if total_questions else 0

    )

    return {

        "total_quizzes": total_quizzes,

        "total_questions": total_questions,

        "total_correct": total_correct,

        "total_wrong": total_wrong,

        "total_unanswered": total_unanswered,

        "average_accuracy": average_accuracy,

        "highest_accuracy": (

            max(accuracies)

            if accuracies else 0

        ),

        "lowest_accuracy": (

            min(accuracies)

            if accuracies else 0

        ),

        "latest_accuracy": (

            accuracies[0]

            if accuracies else 0

        ),

        "perfect_quizzes": sum(

            accuracy == 100

            for accuracy in accuracies

        ),

        "today_quizzes": sum(

            item["date"] == today

            for item in records

        ),

        "english_quizzes": language_counts.get(

            "English", 0

        ),

        "vietnamese_quizzes": language_counts.get(

            "Vietnamese", 0

        ),

        "mixed_quizzes": language_counts.get(

            "全部", 0

        )

    }


# ============================================================
# 6. 分析經常答錯的詞彙
# ============================================================

def get_frequent_wrong_words(
    language="全部",
    top_n=10,
    file_path=None
):

    if type(top_n) is not int or top_n <= 0:

        return []

    records = get_quiz_history(

        file_path=file_path

    )

    wrong_words = {}

    for record in records:

        seen = set()

        for question in record.get(

            "wrong_questions", []

        ):

            word = question.get(

                "word", ""

            ).strip()

            word_language = question.get(

                "language",

                record["language"]

            )

            if not word:

                continue

            if language not in ["全部", "不限"]:

                if word_language != language:

                    continue

            # 未作答不列入答錯詞彙統計

            if question.get("result_status") in [

                "未作答",

                "unanswered"

            ]:

                continue

            if question.get("user_answer") in [

                None,

                "",

                "未作答"

            ]:

                continue

            key = (

                word_language,

                word.casefold()

            )

            # 同一次測驗的相同詞彙只計算一次

            if key in seen:

                continue

            seen.add(key)

            if key not in wrong_words:

                wrong_words[key] = {

                    "word": word,

                    "language": word_language,

                    "meaning": question.get(

                        "correct_answer", ""

                    ),

                    "wrong_count": 0

                }

            wrong_words[key]["wrong_count"] += 1

    results = sorted(

        wrong_words.values(),

        key=lambda item: (

            -item["wrong_count"],

            item["word"].casefold()

        )

    )

    return results[:top_n]


# ============================================================
# 7. 測驗成績趨勢
# ============================================================

def get_quiz_trend(
    language="全部",
    limit=10,
    file_path=None
):

    if type(limit) is not int or limit <= 0:

        return []

    records = get_quiz_history(

        language=language,

        file_path=file_path

    )[:limit]

    records.reverse()

    trend = []

    for index, record in enumerate(

        records, start=1

    ):

        trend.append({

            "quiz": f"第 {index} 次",

            "date": record["date"],

            "timestamp": record["timestamp"],

            "language": record["language"],

            "accuracy": record["accuracy"],

            "correct": record["correct_count"],

            "total": record["total"]

        })

    return trend


# ============================================================
# 8. 測驗成果統計介面
# ============================================================

def show_quiz_statistics(
    language="全部",
    file_path=None
):

    statistics = get_quiz_statistics(

        language=language,

        file_path=file_path

    )

    st.subheader("📊 測驗成果統計")

    columns = st.columns(4)

    metrics = [

        (

            "累計測驗",

            statistics["total_quizzes"]

        ),

        (

            "整體正確率",

            f"{statistics['average_accuracy']}%"

        ),

        (

            "最高正確率",

            f"{statistics['highest_accuracy']}%"

        ),

        (

            "累計答對",

            statistics["total_correct"]

        )

    ]

    for column, (label, value) in zip(

        columns, metrics

    ):

        column.metric(label, value)

    if statistics["total_quizzes"] == 0:

        st.info(

            "目前尚未完成測驗，"

            "開始學習後即可查看成果。"

        )

        return

    st.caption(

        f"累計答題：{statistics['total_questions']} 題 ｜ "

        f"答錯：{statistics['total_wrong']} 題 ｜ "

        f"未作答：{statistics['total_unanswered']} 題 ｜ "

        f"滿分測驗：{statistics['perfect_quizzes']} 次"

    )

    trend = get_quiz_trend(

        language=language,

        file_path=file_path

    )

    st.markdown("#### 📈 最近測驗成績趨勢")

    st.line_chart(

        trend,

        x="quiz",

        y="accuracy"

    )


# ============================================================
# 9. 常錯詞彙介面
# ============================================================


def show_frequent_wrong_words(
    language="全部",
    file_path=None
):

    st.subheader("🎯 需要加強的詞彙")

    st.caption("VOCABULARY REVIEW")

    words = get_frequent_wrong_words(
        language=language,
        top_n=10,
        file_path=file_path
    )

    if not words:

        st.info("目前沒有錯題詞彙紀錄")

        return

    # 每列顯示四張詞彙卡片
    cards_per_row = 4

    for start in range(
        0,
        len(words),
        cards_per_row
    ):

        columns = st.columns(
            cards_per_row,
            gap="small"
        )

        row_words = words[
            start:start + cards_per_row
        ]

        for offset, item in enumerate(row_words):

            rank = start + offset + 1

            with columns[offset]:

                with st.container(border=True):

                    st.caption(
                        f"TOP {rank:02d}"
                    )

                    st.markdown(
                        f"**{item['word']}**"
                    )

                    st.write(
                        to_traditional_chinese(
                            item["meaning"]
                        )
                    )

                    st.caption(
                        item["language"]
                    )

                    st.divider()

                    st.metric(
                        "答錯次數",
                        item["wrong_count"]
                    )




# ============================================================
# 10. 測驗歷史查詢介面
# ============================================================

def show_quiz_history(
    widget_key="quiz_history",
    file_path=None
):

    st.subheader("📚 我的測驗歷史")

    col1, col2, col3 = st.columns(3)

    with col1:

        selected_language = st.selectbox(

            "測驗語言",

            [

                "全部",

                "English",

                "Vietnamese",

                "混合測驗"

            ],

            key=f"{widget_key}_language"

        )

    with col2:

        start_date = st.date_input(

            "開始日期",

            value=None,

            key=f"{widget_key}_start"

        )

    with col3:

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

        st.warning(

            "開始日期不可晚於結束日期"

        )

        return

    language = (

        "全部"

        if selected_language == "混合測驗"

        else selected_language

    )

    records = get_quiz_history(

        language=language,

        start_date=start_date,

        end_date=end_date,

        file_path=file_path

    )

    if selected_language == "混合測驗":

        records = [

            item

            for item in records

            if item["language"] == "全部"

        ]

    st.caption(

        f"共找到 {len(records)} 筆測驗紀錄"

    )

    if not records:

        st.info("目前沒有符合條件的測驗紀錄")

        return

    for record in records:

        with st.container(border=True):

            col1, col2 = st.columns([4, 1])

            language_label = (

                "混合測驗"

                if record["language"] == "全部"

                else record["language"]

            )

            with col1:

                st.markdown(

                    f"**{language_label} 單字測驗**"

                )

                st.caption(

                    record["timestamp"].replace(

                        "T", " "

                    )

                )

                st.write(

                    f"總題數：{record['total']} ｜ "

                    f"答對：{record['correct_count']} ｜ "

                    f"答錯：{record['wrong_count']} ｜ "

                    f"未作答：{record['unanswered_count']}"

                )

            with col2:

                st.metric(

                    "正確率",

                    f"{record['accuracy']}%"

                )

            st.progress(min(max(record["accuracy"] / 100, 0), 1))


            wrong_questions = record.get(

                "wrong_questions", []

            )

            if wrong_questions:

                with st.expander(

                    "查看錯題與未作答題目"

                ):

                    for question in wrong_questions:

                        st.markdown(

                            f"**{question.get('word', '')}**"

                        )

                        st.write(

                            "你的答案：",

                            question.get(

                                "user_answer"

                            ) or "未作答"

                        )

                        st.write(

                            "正確答案：",

                            question.get(

                                "correct_answer", ""

                            )

                        )

                        st.divider()

            elif record["accuracy"] == 100:

                st.success("🎉 本次測驗全部答對！")

            else:

                st.caption("本次沒有可顯示的錯題明細")


# ============================================================
# 11. 建立模擬測驗資料
# ============================================================

def create_demo_quiz_results():

    return [

        {

            "language": "English",

            "result": {

                "total": 5,

                "correct_count": 3,

                "wrong_count": 2,

                "unanswered_count": 0,

                "wrong_questions": [

                    {

                        "word": "technology",

                        "language": "English",

                        "user_answer": "教育",

                        "correct_answer": "科技",

                        "is_correct": False

                    },

                    {

                        "word": "environment",

                        "language": "English",

                        "user_answer": "經濟",

                        "correct_answer": "環境",

                        "is_correct": False

                    }

                ]

            }

        },

        {

            "language": "Vietnamese",

            "result": {

                "total": 5,

                "correct_count": 4,

                "wrong_count": 1,

                "unanswered_count": 0,

                "wrong_questions": [

                    {

                        "word": "công nghệ",

                        "language": "Vietnamese",

                        "user_answer": "文化",

                        "correct_answer": "科技",

                        "is_correct": False

                    }

                ]

            }

        },

        {

            "language": "English",

            "result": {

                "total": 5,

                "correct_count": 4,

                "wrong_count": 1,

                "unanswered_count": 0,

                "wrong_questions": [

                    {

                        "word": "technology",

                        "language": "English",

                        "user_answer": "經濟",

                        "correct_answer": "科技",

                        "is_correct": False

                    }

                ]

            }

        },

        {

            "language": "Vietnamese",

            "result": {

                "total": 5,

                "correct_count": 4,

                "wrong_count": 1,

                "unanswered_count": 0,

                "wrong_questions": [

                    {

                        "word": "công nghệ",

                        "language": "Vietnamese",

                        "user_answer": "環境",

                        "correct_answer": "科技",

                        "is_correct": False

                    }

                ]

            }

        },

        {

            "language": "English",

            "result": {

                "total": 5,

                "correct_count": 5,

                "wrong_count": 0,

                "unanswered_count": 0,

                "wrong_questions": []

            }

        }

    ]


# ============================================================
# 12. 自動測試
# ============================================================

def run_tests():

    print("=" * 60)

    print("LinguaDaily V07 測驗紀錄系統測試")

    print("=" * 60)

    with tempfile.TemporaryDirectory() as folder:

        test_file = (

            Path(folder)

            / "quiz_history_test.json"

        )

        passed = 0

        def check(condition, description):

            nonlocal passed

            assert condition, description

            passed += 1

            print("[PASS]", description)

        # 測試 1

        statistics = get_quiz_statistics(

            file_path=test_file

        )

        check(

            statistics["total_quizzes"] == 0

            and statistics["average_accuracy"] == 0,

            "空白測驗紀錄處理"

        )

        # 測試 2

        check(

            create_quiz_id() != create_quiz_id(),

            "唯一測驗識別碼"

        )

        demo_results = create_demo_quiz_results()

        # 測試 3

        success, message = save_quiz_result(

            demo_results[0]["result"],

            "English",

            "test_001",

            test_file

        )

        check(success, "英文測驗紀錄新增")

        # 測試 4

        success, message = save_quiz_result(

            demo_results[1]["result"],

            "Vietnamese",

            "test_002",

            test_file

        )

        check(success, "越南文測驗紀錄新增")

        # 測試 5

        success, message = save_quiz_result(

            demo_results[0]["result"],

            "English",

            "test_001",

            test_file

        )

        check(

            not success,

            "防止重複測驗儲存"

        )

        # 測試 6

        check(

            is_quiz_saved(

                "test_001",

                test_file

            ),

            "測驗儲存狀態判斷"

        )

        # 加入剩餘模擬資料

        for index, item in enumerate(

            demo_results[2:], start=3

        ):

            success, message = save_quiz_result(

                item["result"],

                item["language"],

                f"test_{index:03d}",

                test_file

            )

            assert success, message

        # 測試 7

        records = get_quiz_history(

            file_path=test_file

        )

        check(

            len(records) == 5,

            "累計測驗次數正確"

        )

        # 測試 8

        check(

            len(get_quiz_history(

                language="English",

                file_path=test_file

            )) == 3,

            "英文測驗篩選"

        )

        # 測試 9

        check(

            len(get_quiz_history(

                language="Vietnamese",

                file_path=test_file

            )) == 2,

            "越南文測驗篩選"

        )

        statistics = get_quiz_statistics(

            file_path=test_file

        )

        # 測試 10

        check(

            statistics["total_questions"] == 25

            and statistics["total_correct"] == 20

            and statistics["total_wrong"] == 5,

            "累計答題統計"

        )

        # 測試 11

        check(

            statistics["average_accuracy"] == 80,

            "整體測驗正確率"

        )

        # 測試 12

        check(

            statistics["highest_accuracy"] == 100

            and statistics["lowest_accuracy"] == 60,

            "最高及最低正確率"

        )

        # 測試 13

        check(

            statistics["perfect_quizzes"] == 1,

            "滿分測驗統計"

        )

        # 測試 14

        check(

            statistics["today_quizzes"] == 5,

            "今日測驗次數統計"

        )

        # 測試 15

        words = get_frequent_wrong_words(

            file_path=test_file

        )

        word_counts = {

            item["word"]: item["wrong_count"]

            for item in words

        }

        check(

            word_counts["technology"] == 2

            and word_counts["công nghệ"] == 2

            and word_counts["environment"] == 1,

            "常錯詞彙分析"

        )

        # 測試 16

        english_words = get_frequent_wrong_words(

            language="English",

            file_path=test_file

        )

        check(

            len(english_words) == 2

            and all(

                item["language"] == "English"

                for item in english_words

            ),

            "常錯詞彙語言篩選"

        )

        # 測試 17

        trend = get_quiz_trend(

            limit=3,

            file_path=test_file

        )

        check(

            len(trend) == 3,

            "測驗趨勢資料"

        )

        # 測試 18

        today = taipei_now().date()

        check(

            len(get_quiz_history(

                start_date=today,

                end_date=today,

                file_path=test_file

            )) == 5,

            "測驗日期篩選"

        )

        # 測試 19

        tomorrow = today + timedelta(days=1)

        check(

            len(get_quiz_history(

                start_date=tomorrow,

                file_path=test_file

            )) == 0,

            "無符合日期資料處理"

        )

        # 測試 20

        success, message = save_quiz_result(

            {

                "total": 5,

                "correct_count": 8,

                "wrong_count": 0,

                "unanswered_count": 0

            },

            "English",

            "invalid_quiz",

            test_file

        )

        check(

            not success,

            "無效測驗結果防護"

        )

        # 測試 21

        success, message = save_quiz_result(

            {

                "total": 2,

                "correct_count": 1,

                "wrong_count": 0,

                "unanswered_count": 1,

                "wrong_questions": [

                    {

                        "word": "student",

                        "language": "English",

                        "user_answer": None,

                        "correct_answer": "學生",

                        "result_status": "未作答"

                    }

                ]

            },

            "全部",

            "mixed_quiz",

            test_file

        )

        check(

            success

            and get_quiz_statistics(

                file_path=test_file

            )["mixed_quizzes"] == 1,

            "混合語言測驗儲存"

        )

        # 測試 22

        words = get_frequent_wrong_words(

            file_path=test_file

        )

        check(

            all(

                item["word"] != "student"

                for item in words

            ),

            "未作答不列入常錯詞彙"

        )

        # 測試 23

        reloaded = load_history(test_file)

        check(

            len(reloaded["quiz_history"]) == 6,

            "測驗紀錄永久儲存"

        )

        print("\n" + "=" * 60)

        print("前五次模擬測驗成果")

        print("=" * 60)

        for key, value in statistics.items():

            print(f"{key}: {value}")

        print("\n常錯詞彙")

        for item in words:

            print(

                item["word"],

                "|",

                item["meaning"],

                "| 答錯",

                item["wrong_count"],

                "次"

            )

        print("\n" + "=" * 60)

        print(f"自動測試：{passed}/23 項通過")

        print("測試資料已隔離")

        print("=" * 60)


# ============================================================
# 13. Streamlit 獨立測試網頁
# ============================================================

def demo_app():

    st.set_page_config(

        page_title="LinguaDaily 測驗紀錄測試",

        page_icon="🌿",

        layout="wide"

    )

    st.title("🌿 LinguaDaily")

    st.subheader("V07 測驗紀錄系統測試")

    st.caption(

        "此頁面使用獨立測試資料，"

        "不影響正式學習紀錄。"

    )

    demo_file = (

        Path(__file__).resolve().parent

        / "data"

        / "quiz_demo_history.json"

    )

    st.sidebar.header("測試控制")

    if st.sidebar.button("載入五筆模擬測驗"):

        demo_results = create_demo_quiz_results()

        for index, item in enumerate(

            demo_results, start=1

        ):

            save_quiz_result(

                item["result"],

                item["language"],

                f"demo_quiz_{index:03d}",

                demo_file

            )

        st.rerun()

    if st.sidebar.button("新增一次英文滿分測驗"):

        result = {

            "total": 5,

            "correct_count": 5,

            "wrong_count": 0,

            "unanswered_count": 0,

            "wrong_questions": []

        }

        save_quiz_result(

            result,

            "English",

            create_quiz_id(),

            demo_file

        )

        st.rerun()

    if st.sidebar.button("清除示範紀錄"):

        if demo_file.exists():

            demo_file.unlink()

        st.rerun()

    language = st.sidebar.radio(

        "成果統計語言",

        [

            "全部",

            "English",

            "Vietnamese"

        ]

    )

    show_quiz_statistics(

        language=language,

        file_path=demo_file

    )

    st.divider()

    show_frequent_wrong_words(

        language=language,

        file_path=demo_file

    )

    st.divider()

    show_quiz_history(

        widget_key="demo_quiz_history",

        file_path=demo_file

    )


# ============================================================
# 14. 主程式入口
# ============================================================

if __name__ == "__main__":

    demo_app()
