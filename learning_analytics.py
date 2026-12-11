
from time_utils import taipei_now, taipei_today


# ============================================================
# LinguaDaily V07
# 學習成果統計演算法 V01
# learning_analytics.py
# ============================================================

import tempfile

from pathlib import Path
from datetime import datetime, timedelta, date
from collections import Counter

from learning_tracker import (
    load_history,
    save_history,
    record_reading,
    record_vocabulary,
    record_quiz,
    get_learning_statistics,
    get_daily_activity
)

from vocabulary_manager import load_vocabulary


# ============================================================
# 1. 取得所有學習活動日期
# ============================================================

def get_active_dates(file_path=None):
    history = load_history(file_path)
    active_dates = set()

    for key in [
        "reading_history",
        "vocabulary_history",
        "quiz_history"
    ]:
        for item in history[key]:
            try:
                activity_date = date.fromisoformat(
                    item.get("date", "")
                )

                if activity_date <= taipei_today():
                    active_dates.add(activity_date)

            except (ValueError, TypeError):
                continue

    return sorted(active_dates)


# ============================================================
# 2. 連續學習天數分析
# ============================================================

def calculate_learning_streak(file_path=None):
    dates = get_active_dates(file_path)

    if not dates:
        return {
            "current_streak": 0,
            "longest_streak": 0,
            "active_days": 0,
            "learned_today": False
        }

    active_set = set(dates)
    today = taipei_today()
    yesterday = today - timedelta(days=1)

    current_streak = 0

    if today in active_set:
        check_date = today

    elif yesterday in active_set:
        check_date = yesterday

    else:
        check_date = None

    while check_date in active_set:
        current_streak += 1
        check_date -= timedelta(days=1)

    longest_streak = 1
    temporary_streak = 1

    for index in range(1, len(dates)):
        difference = (
            dates[index] - dates[index - 1]
        ).days

        if difference == 1:
            temporary_streak += 1

        else:
            temporary_streak = 1

        longest_streak = max(
            longest_streak,
            temporary_streak
        )

    return {
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "active_days": len(dates),
        "learned_today": today in active_set
    }


# ============================================================
# 3. 今日學習成果
# ============================================================

def get_today_statistics(file_path=None):
    history = load_history(file_path)
    today = taipei_today().isoformat()

    readings = [
        item
        for item in history["reading_history"]
        if item["date"] == today
    ]

    vocabulary = [
        item
        for item in history["vocabulary_history"]
        if item["date"] == today
    ]

    quizzes = [
        item
        for item in history["quiz_history"]
        if item["date"] == today
    ]

    total_questions = sum(
        item["total"] for item in quizzes
    )

    total_correct = sum(
        item["correct_count"] for item in quizzes
    )

    accuracy = (
        round(total_correct / total_questions * 100, 2)
        if total_questions else 0
    )

    return {
        "date": today,
        "readings": len(readings),
        "vocabulary_events": len(vocabulary),
        "collected_words": sum(
            item["action"] == "collect"
            for item in vocabulary
        ),
        "quizzes": len(quizzes),
        "total_questions": total_questions,
        "total_correct": total_correct,
        "accuracy": accuracy,
        "total_activity": (
            len(readings)
            + len(vocabulary)
            + len(quizzes)
        )
    }


# ============================================================
# 4. 單字庫掌握程度分析
# ============================================================

def analyze_vocabulary_mastery(vocabulary=None):
    if vocabulary is None:
        vocabulary = load_vocabulary()

    total = len(vocabulary)

    status_counts = Counter(
        item.get("status", "未學習")
        for item in vocabulary
    )

    language_counts = Counter(
        item.get("language", "")
        for item in vocabulary
    )

    mastered = status_counts.get("已熟悉", 0)

    mastery_rate = (
        round(mastered / total * 100, 2)
        if total else 0
    )

    return {
        "total": total,
        "not_started": status_counts.get("未學習", 0),
        "learning": status_counts.get("學習中", 0),
        "mastered": mastered,
        "mastery_rate": mastery_rate,
        "english": language_counts.get("English", 0),
        "vietnamese": language_counts.get("Vietnamese", 0)
    }


# ============================================================
# 5. 雙語學習分布
# ============================================================

def analyze_language_distribution(
    vocabulary=None,
    file_path=None
):
    history = load_history(file_path)

    if vocabulary is None:
        vocabulary = load_vocabulary()

    distribution = {}

    for language in ["English", "Vietnamese"]:
        readings = sum(
            item["language"] == language
            for item in history["reading_history"]
        )

        words = sum(
            item.get("language") == language
            for item in vocabulary
        )

        vocabulary_events = sum(
            item["language"] == language
            for item in history["vocabulary_history"]
        )

        quizzes = [
            item
            for item in history["quiz_history"]
            if item["language"] == language
        ]

        questions = sum(
            item["total"] for item in quizzes
        )

        correct = sum(
            item["correct_count"] for item in quizzes
        )

        accuracy = (
            round(correct / questions * 100, 2)
            if questions else 0
        )

        distribution[language] = {
            "readings": readings,
            "vocabulary": words,
            "vocabulary_events": vocabulary_events,
            "quizzes": len(quizzes),
            "quiz_questions": questions,
            "quiz_accuracy": accuracy,
            "activity": (
                readings
                + vocabulary_events
                + len(quizzes)
            )
        }

    total_activity = sum(
        item["activity"]
        for item in distribution.values()
    )

    for item in distribution.values():
        item["percentage"] = (
            round(
                item["activity"] / total_activity * 100,
                1
            )
            if total_activity else 0
        )

    return distribution


# ============================================================
# 6. 測驗進步幅度分析
# ============================================================

def analyze_quiz_progress(
    language="全部",
    file_path=None
):
    history = load_history(file_path)

    records = history["quiz_history"]

    if language not in ["全部", "不限"]:
        records = [
            item for item in records
            if item["language"] == language
        ]

    # 時間相同時，以新增順序區分先後
    indexed_records = list(enumerate(records))

    indexed_records.sort(
        key=lambda pair: (
            pair[1]["timestamp"],
            pair[0]
        )
    )

    records = [
        item for index, item in indexed_records
    ]

    if not records:
        return {
            "total_quizzes": 0,
            "latest_accuracy": 0,
            "previous_accuracy": None,
            "improvement": None,
            "highest_accuracy": 0,
            "average_accuracy": 0,
            "trend": "尚無測驗紀錄"
        }

    latest = records[-1]["accuracy"]

    previous = (
        records[-2]["accuracy"]
        if len(records) >= 2 else None
    )

    improvement = (
        round(latest - previous, 2)
        if previous is not None else None
    )

    total_questions = sum(
        item["total"] for item in records
    )

    total_correct = sum(
        item["correct_count"] for item in records
    )

    average_accuracy = (
        round(total_correct / total_questions * 100, 2)
        if total_questions else 0
    )

    if improvement is None:
        trend = "首次測驗"

    elif improvement > 0:
        trend = "較上次進步"

    elif improvement < 0:
        trend = "較上次下降"

    else:
        trend = "維持穩定"

    return {
        "total_quizzes": len(records),
        "latest_accuracy": latest,
        "previous_accuracy": previous,
        "improvement": improvement,
        "highest_accuracy": max(
            item["accuracy"] for item in records
        ),
        "average_accuracy": average_accuracy,
        "trend": trend
    }


# ============================================================
# 7. 近七日學習活躍度
# ============================================================

def analyze_weekly_activity(file_path=None):
    activity = get_daily_activity(
        days=7,
        file_path=file_path
    )

    active_days = sum(
        item["total"] > 0
        for item in activity
    )

    total_activity = sum(
        item["total"]
        for item in activity
    )

    return {
        "active_days": active_days,
        "inactive_days": 7 - active_days,
        "activity_rate": round(active_days / 7 * 100, 2),
        "total_activity": total_activity,
        "average_daily_activity": round(
            total_activity / 7, 2
        ),
        "daily_activity": activity
    }


# ============================================================
# 8. 個人化學習建議
# ============================================================

def generate_learning_suggestions(
    vocabulary=None,
    file_path=None
):
    if vocabulary is None:
        vocabulary = load_vocabulary()

    statistics = get_learning_statistics(file_path)
    mastery = analyze_vocabulary_mastery(vocabulary)

    streak = calculate_learning_streak(file_path)

    languages = analyze_language_distribution(
        vocabulary,
        file_path
    )

    progress = analyze_quiz_progress(
        file_path=file_path
    )

    suggestions = []

    if statistics["total_readings"] == 0:
        suggestions.append(
            "從一篇感興趣的英文或越南文文章開始學習。"
        )

    if mastery["total"] == 0:
        suggestions.append(
            "閱讀時收藏有興趣的詞彙，建立個人單字庫。"
        )

    elif mastery["not_started"] >= 5:
        suggestions.append(
            "單字庫中仍有未學習詞彙，建議安排時間複習。"
        )

    if progress["total_quizzes"] == 0:
        suggestions.append(
            "完成第一次單字測驗，建立學習成果紀錄。"
        )

    elif progress["average_accuracy"] < 60:
        suggestions.append(
            "建議先複習錯題，再進行下一次單字測驗。"
        )

    elif progress["average_accuracy"] >= 80:
        suggestions.append(
            "目前測驗表現良好，可以嘗試更高難度的詞彙。"
        )

    if (
        progress["improvement"] is not None
        and progress["improvement"] > 0
    ):
        suggestions.append(
            "最近一次測驗正確率有所提升，請繼續保持。"
        )

    english = languages["English"]["activity"]
    vietnamese = languages["Vietnamese"]["activity"]

    total = english + vietnamese

    if total >= 5:
        if english / total >= 0.75:
            suggestions.append(
                "英文學習活動較多，若希望均衡發展，"
                "可以增加越南文學習。"
            )

        elif vietnamese / total >= 0.75:
            suggestions.append(
                "越南文學習活動較多，若希望均衡發展，"
                "可以增加英文學習。"
            )

    if streak["current_streak"] >= 3:
        suggestions.append(
            f"已連續學習 {streak['current_streak']} 天，"
            "持續累積良好的學習習慣。"
        )

    elif not streak["learned_today"]:
        suggestions.append(
            "今天尚未記錄學習活動，可以安排短時間閱讀或複習。"
        )

    if not suggestions:
        suggestions.append(
            "持續閱讀、收藏及測驗，逐步提升語言能力。"
        )

    return suggestions[:5]


# ============================================================
# 9. 整合學習成果報告
# ============================================================

def generate_learning_report(
    vocabulary=None,
    file_path=None
):
    if vocabulary is None:
        vocabulary = load_vocabulary()

    return {
        "generated_at": taipei_now().isoformat(
            timespec="seconds"
        ),
        "overview": get_learning_statistics(file_path),
        "today": get_today_statistics(file_path),
        "streak": calculate_learning_streak(file_path),
        "vocabulary": analyze_vocabulary_mastery(vocabulary),
        "languages": analyze_language_distribution(
            vocabulary,
            file_path
        ),
        "quiz_progress": analyze_quiz_progress(
            file_path=file_path
        ),
        "weekly": analyze_weekly_activity(file_path),
        "suggestions": generate_learning_suggestions(
            vocabulary,
            file_path
        )
    }


# ============================================================
# 10. 自動測試
# ============================================================

def run_tests():
    print("=" * 60)
    print("LinguaDaily V07 學習成果分析系統測試")
    print("=" * 60)

    with tempfile.TemporaryDirectory() as folder:
        test_file = Path(folder) / "analytics_test.json"

        passed = 0

        def check(condition, description):
            nonlocal passed
            assert condition, description
            passed += 1
            print("[PASS]", description)

        empty = generate_learning_report([], test_file)

        check(
            empty["overview"]["total_readings"] == 0,
            "空白學習紀錄處理"
        )

        check(
            empty["streak"]["current_streak"] == 0,
            "空白連續學習紀錄"
        )

        check(
            empty["vocabulary"]["mastery_rate"] == 0,
            "空白單字庫防止除以零"
        )

        check(
            empty["quiz_progress"]["improvement"] is None,
            "無測驗進步幅度處理"
        )

        vocabulary = [
            {
                "word": "technology",
                "language": "English",
                "status": "已熟悉"
            },
            {
                "word": "environment",
                "language": "English",
                "status": "學習中"
            },
            {
                "word": "student",
                "language": "English",
                "status": "未學習"
            },
            {
                "word": "công nghệ",
                "language": "Vietnamese",
                "status": "已熟悉"
            },
            {
                "word": "văn hóa",
                "language": "Vietnamese",
                "status": "學習中"
            }
        ]

        mastery = analyze_vocabulary_mastery(vocabulary)

        check(
            mastery["total"] == 5,
            "單字庫總數統計"
        )

        check(
            mastery["mastered"] == 2
            and mastery["learning"] == 2
            and mastery["not_started"] == 1,
            "詞彙熟悉程度統計"
        )

        check(
            mastery["mastery_rate"] == 40,
            "詞彙掌握率計算"
        )

        check(
            mastery["english"] == 3
            and mastery["vietnamese"] == 2,
            "雙語單字庫統計"
        )

        english_article = {
            "title": "Technology and Daily Life",
            "language": "English",
            "category": "科技新知"
        }

        vietnamese_article = {
            "title": "Công nghệ và cuộc sống",
            "language": "Vietnamese",
            "category": "科技新知"
        }

        assert record_reading(
            english_article, test_file
        )[0]

        assert record_reading(
            vietnamese_article, test_file
        )[0]

        assert record_vocabulary(
            "technology",
            "English",
            file_path=test_file
        )[0]

        assert record_vocabulary(
            "công nghệ",
            "Vietnamese",
            file_path=test_file
        )[0]

        first_quiz = {
            "total": 5,
            "correct_count": 3,
            "wrong_count": 2,
            "unanswered_count": 0
        }

        second_quiz = {
            "total": 5,
            "correct_count": 4,
            "wrong_count": 1,
            "unanswered_count": 0
        }

        assert record_quiz(
            first_quiz,
            "English",
            "analytics_001",
            test_file
        )[0]

        assert record_quiz(
            second_quiz,
            "English",
            "analytics_002",
            test_file
        )[0]

        today = get_today_statistics(test_file)

        check(
            today["readings"] == 2,
            "今日閱讀成果統計"
        )

        check(
            today["collected_words"] == 2,
            "今日收藏詞彙統計"
        )

        check(
            today["quizzes"] == 2,
            "今日測驗次數統計"
        )

        check(
            today["accuracy"] == 70,
            "今日測驗正確率"
        )

        check(
            today["total_activity"] == 6,
            "今日總學習活動"
        )

        languages = analyze_language_distribution(
            vocabulary,
            test_file
        )

        check(
            languages["English"]["readings"] == 1
            and languages["Vietnamese"]["readings"] == 1,
            "雙語閱讀分布"
        )

        check(
            languages["English"]["activity"] == 4
            and languages["Vietnamese"]["activity"] == 2,
            "雙語學習活動統計"
        )

        check(
            languages["English"]["percentage"] == 66.7
            and languages["Vietnamese"]["percentage"] == 33.3,
            "雙語學習活動比例"
        )

        progress = analyze_quiz_progress(
            file_path=test_file
        )

        check(
            progress["latest_accuracy"] == 80
            and progress["previous_accuracy"] == 60,
            "最近及前次測驗成績"
        )

        check(
            progress["improvement"] == 20,
            "測驗進步幅度計算"
        )

        check(
            progress["average_accuracy"] == 70,
            "累計測驗正確率"
        )

        weekly = analyze_weekly_activity(test_file)

        check(
            len(weekly["daily_activity"]) == 7
            and weekly["active_days"] == 1,
            "近七日學習活躍度"
        )

        # 模擬連續三日學習

        history = load_history(test_file)

        for offset in [1, 2]:
            activity_date = (
                taipei_today() - timedelta(days=offset)
            ).isoformat()

            history["reading_history"].append({
                "id": f"mock_{offset}",
                "article_id": f"article_{offset}",
                "title": f"Practice Article {offset}",
                "language": "English",
                "category": "生活文化",
                "difficulty_level": "初級",
                "date": activity_date,
                "timestamp": activity_date + "T12:00:00"
            })

        save_history(history, test_file)

        streak = calculate_learning_streak(test_file)

        check(
            streak["current_streak"] == 3,
            "目前連續學習天數"
        )

        check(
            streak["longest_streak"] == 3,
            "最長連續學習天數"
        )

        check(
            streak["learned_today"],
            "今日學習狀態"
        )

        suggestions = generate_learning_suggestions(
            vocabulary,
            test_file
        )

        check(
            len(suggestions) > 0,
            "個人化學習建議生成"
        )

        report = generate_learning_report(
            vocabulary,
            test_file
        )

        check(
            len(report) == 9
            and report["overview"]["total_readings"] == 4,
            "完整學習成果報告整合"
        )

        print("\n" + "=" * 60)
        print("模擬學習成果")
        print("=" * 60)

        print("累計閱讀：", report["overview"]["total_readings"])
        print("收藏詞彙：", report["vocabulary"]["total"])
        print("累計測驗：", report["overview"]["total_quizzes"])
        print("整體正確率：", report["quiz_progress"]["average_accuracy"], "%")
        print("詞彙掌握率：", report["vocabulary"]["mastery_rate"], "%")
        print("連續學習：", report["streak"]["current_streak"], "天")
        print("測驗進步：", report["quiz_progress"]["improvement"], "個百分點")

        print("\n個人化學習建議：")

        for index, suggestion in enumerate(
            report["suggestions"], start=1
        ):
            print(f"{index}. {suggestion}")

        print("\n" + "=" * 60)
        print(f"自動測試：{passed}/25 項通過")
        print("測試資料已隔離，不影響正式紀錄")
        print("=" * 60)


# ============================================================
# 11. 主程式入口
# ============================================================

if __name__ == "__main__":
    run_tests()
