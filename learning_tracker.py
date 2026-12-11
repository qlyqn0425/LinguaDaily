
from time_utils import taipei_now, taipei_today


# ============================================================
# LinguaDaily V07
# 學習紀錄管理系統 V01
# learning_tracker.py
# ============================================================

import json
import hashlib
import tempfile

from pathlib import Path
from datetime import datetime, timedelta
from uuid import uuid4
from collections import Counter

from cloud_config import (
    is_cloud_mode,
    get_learning_history_path
)
from streamlit.runtime.scriptrunner import get_script_run_ctx


# ============================================================
# 1. 基礎設定
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"

HISTORY_FILE = DATA_DIR / "learning_history.json"


def resolve_history_path(file_path=None):

    # 明確指定的測試路徑優先
    if file_path is not None:
        return Path(file_path)

    if is_cloud_mode():

        if get_script_run_ctx(suppress_warning=True) is None:
            raise RuntimeError(
                "雲端學習紀錄需要 Streamlit 工作階段，"
                "獨立測試請明確指定 file_path。"
            )

        return get_learning_history_path()

    return HISTORY_FILE


SUPPORTED_LANGUAGES = [
    "English",
    "Vietnamese"
]


# ============================================================
# 2. 建立預設資料結構
# ============================================================

def create_empty_history():

    return {
        "version": "1.0",
        "created_at": taipei_now().isoformat(
            timespec="seconds"
        ),
        "last_updated": None,
        "reading_history": [],
        "vocabulary_history": [],
        "quiz_history": []
    }


def current_time():

    return taipei_now().isoformat(
        timespec="seconds"
    )


# ============================================================
# 3. 儲存學習紀錄
# ============================================================

def save_history(history, file_path=None):

    path = resolve_history_path(file_path)

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    history["last_updated"] = current_time()

    temporary_path = path.with_suffix(".tmp")

    with open(
        temporary_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            history,
            file,
            ensure_ascii=False,
            indent=4
        )

    temporary_path.replace(path)

    return True


# ============================================================
# 4. 讀取學習紀錄
# ============================================================

def load_history(file_path=None):

    path = resolve_history_path(file_path)

    if not path.exists():

        history = create_empty_history()

        save_history(history, path)

        return history

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as file:

        history = json.load(file)

    required_keys = [
        "reading_history",
        "vocabulary_history",
        "quiz_history"
    ]

    if not isinstance(history, dict):

        raise ValueError(
            "學習紀錄格式錯誤"
        )

    for key in required_keys:

        if key not in history:

            raise ValueError(
                f"學習紀錄缺少欄位：{key}"
            )

        if not isinstance(history[key], list):

            raise ValueError(
                f"學習紀錄欄位格式錯誤：{key}"
            )

    return history


# ============================================================
# 5. 產生文章識別碼
# ============================================================

def create_article_id(article):

    language = article.get(
        "language", ""
    )

    identity = (

        article.get("url")

        or article.get("title")

        or ""

    )

    text = f"{language}|{identity}"

    return hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()


# ============================================================
# 6. 記錄文章閱讀
# ============================================================

def record_reading(article, file_path=None):

    language = article.get("language", "")

    title = article.get("title", "")

    if language not in SUPPORTED_LANGUAGES:

        return False, "不支援的學習語言"

    if not title.strip():

        return False, "文章名稱不可為空"

    history = load_history(file_path)

    article_id = create_article_id(article)

    today = taipei_now().date().isoformat()

    # 同一篇文章每天只記錄一次

    for record in history["reading_history"]:

        if (

            record["article_id"] == article_id

            and record["date"] == today

        ):

            return False, "今日已記錄此文章"

    record = {

        "id": uuid4().hex,

        "article_id": article_id,

        "title": title,

        "language": language,

        "category": article.get(
            "category", "其他"
        ),

        "difficulty_level": article.get(
            "difficulty_level", "不限"
        ),

        "source": article.get(
            "source", ""
        ),

        "url": article.get(
            "url", ""
        ),

        "date": today,

        "timestamp": current_time()

    }

    history["reading_history"].append(
        record
    )

    save_history(history, file_path)

    return True, "閱讀紀錄新增成功"


# ============================================================
# 7. 記錄詞彙學習活動
# ============================================================

def record_vocabulary(
    word,
    language,
    action="collect",
    file_path=None
):

    word = word.strip()

    if not word:

        return False, "詞彙不可為空"

    if language not in SUPPORTED_LANGUAGES:

        return False, "不支援的學習語言"

    if action not in [
        "collect",
        "review",
        "mastered"
    ]:

        return False, "不支援的學習活動"

    history = load_history(file_path)

    today = taipei_now().date().isoformat()

    for item in history["vocabulary_history"]:

        if (

            item["word"].casefold()
            == word.casefold()

            and item["language"] == language

            and item["action"] == action

            and item["date"] == today

        ):

            return False, "今日已記錄此活動"

    record = {

        "id": uuid4().hex,

        "word": word,

        "language": language,

        "action": action,

        "date": today,

        "timestamp": current_time()

    }

    history["vocabulary_history"].append(
        record
    )

    save_history(history, file_path)

    return True, "詞彙學習紀錄新增成功"


# ============================================================
# 8. 記錄單字測驗
# ============================================================

def record_quiz(
    result,
    language,
    quiz_id=None,
    file_path=None
):

    if language not in [
        "English",
        "Vietnamese",
        "全部"
    ]:

        return False, "不支援的測驗語言"

    total = result.get("total", 0)

    correct = result.get(
        "correct_count", 0
    )

    wrong = result.get(
        "wrong_count", 0
    )

    unanswered = result.get(
        "unanswered_count", 0
    )

    counts = [
        total,
        correct,
        wrong,
        unanswered
    ]

    if any(
        type(value) is not int
        for value in counts
    ):

        return False, "答題數量格式錯誤"

    if (

        total <= 0

        or min(counts) < 0

        or correct + wrong + unanswered
        != total

    ):

        return False, "測驗結果無效"

    history = load_history(file_path)

    quiz_id = quiz_id or uuid4().hex

    for item in history["quiz_history"]:

        if item["id"] == quiz_id:

            return False, "此測驗已記錄"

    accuracy = round(
        correct / total * 100,
        2
    )

    record = {

        "id": quiz_id,

        "language": language,

        "total": total,

        "correct_count": correct,

        "wrong_count": wrong,

        "unanswered_count": unanswered,

        "accuracy": accuracy,

        "wrong_questions": result.get(
            "wrong_questions", []
        ),

        "date": taipei_now().date().isoformat(),

        "timestamp": current_time()

    }

    history["quiz_history"].append(
        record
    )

    save_history(history, file_path)

    return True, "測驗紀錄新增成功"


# ============================================================
# 9. 基礎學習統計
# ============================================================

def get_learning_statistics(file_path=None):

    history = load_history(file_path)

    readings = history["reading_history"]

    vocabulary = history["vocabulary_history"]

    quizzes = history["quiz_history"]

    total_questions = sum(
        item["total"]
        for item in quizzes
    )

    total_correct = sum(
        item["correct_count"]
        for item in quizzes
    )

    average_accuracy = (

        round(
            total_correct
            / total_questions
            * 100,
            2
        )

        if total_questions

        else 0

    )

    reading_languages = Counter(

        item["language"]

        for item in readings

    )

    collection_events = [

        item

        for item in vocabulary

        if item["action"] == "collect"

    ]

    unique_words = {

        (
            item["language"],
            item["word"].casefold()
        )

        for item in collection_events

    }

    active_dates = {

        item["date"]

        for records in [
            readings,
            vocabulary,
            quizzes
        ]

        for item in records

    }

    return {

        "total_readings": len(readings),

        "unique_articles": len({

            item["article_id"]

            for item in readings

        }),

        "total_vocabulary_events": len(
            vocabulary
        ),

        "total_collected_words": len(
            unique_words
        ),

        "total_quizzes": len(quizzes),

        "total_questions": total_questions,

        "total_correct": total_correct,

        "average_accuracy": average_accuracy,

        "active_days": len(active_dates),

        "english_readings": reading_languages.get(
            "English", 0
        ),

        "vietnamese_readings": reading_languages.get(
            "Vietnamese", 0
        )

    }


# ============================================================
# 10. 最近七日學習活動
# ============================================================

def get_daily_activity(
    days=7,
    file_path=None
):

    if type(days) is not int or days <= 0:

        raise ValueError(
            "天數必須為正整數"
        )

    history = load_history(file_path)

    today = taipei_now().date()

    activity = []

    for offset in range(
        days - 1,
        -1,
        -1
    ):

        date = (
            today - timedelta(days=offset)
        ).isoformat()

        reading_count = sum(

            item["date"] == date

            for item in history["reading_history"]

        )

        vocabulary_count = sum(

            item["date"] == date

            for item in history["vocabulary_history"]

        )

        quiz_count = sum(

            item["date"] == date

            for item in history["quiz_history"]

        )

        activity.append({

            "date": date,

            "reading": reading_count,

            "vocabulary": vocabulary_count,

            "quiz": quiz_count,

            "total": (

                reading_count

                + vocabulary_count

                + quiz_count

            )

        })

    return activity


# ============================================================
# 11. 自動測試
# ============================================================

def run_tests():

    print("=" * 60)

    print("LinguaDaily V07 學習紀錄系統測試")

    print("=" * 60)

    with tempfile.TemporaryDirectory() as folder:

        test_file = (
            Path(folder)
            / "learning_history_test.json"
        )

        passed = 0

        def check(condition, description):

            nonlocal passed

            assert condition, description

            passed += 1

            print("[PASS]", description)

        # 測試 1：建立資料檔案

        history = load_history(test_file)

        check(
            test_file.exists(),
            "建立 JSON 學習紀錄"
        )

        # 測試 2：初始資料

        check(

            len(history["reading_history"]) == 0

            and len(history["quiz_history"]) == 0,

            "初始資料結構正常"

        )

        english_article = {

            "title": "Technology and Daily Life",

            "language": "English",

            "category": "科技新知",

            "difficulty_level": "初級"

        }

        vietnamese_article = {

            "title": "Công nghệ và cuộc sống",

            "language": "Vietnamese",

            "category": "生活文化",

            "difficulty_level": "初級"

        }

        # 測試 3：英文閱讀紀錄

        success, message = record_reading(
            english_article,
            test_file
        )

        check(success, "英文閱讀紀錄")

        # 測試 4：越南文閱讀紀錄

        success, message = record_reading(
            vietnamese_article,
            test_file
        )

        check(success, "越南文閱讀紀錄")

        # 測試 5：避免重複閱讀紀錄

        success, message = record_reading(
            english_article,
            test_file
        )

        check(
            not success,
            "防止同日重複閱讀紀錄"
        )

        # 測試 6：英文詞彙紀錄

        success, message = record_vocabulary(
            "technology",
            "English",
            file_path=test_file
        )

        check(success, "英文詞彙學習紀錄")

        # 測試 7：越南文詞彙紀錄

        success, message = record_vocabulary(
            "công nghệ",
            "Vietnamese",
            file_path=test_file
        )

        check(success, "越南文詞彙學習紀錄")

        # 測試 8：避免重複詞彙活動

        success, message = record_vocabulary(
            "technology",
            "English",
            file_path=test_file
        )

        check(
            not success,
            "防止同日重複詞彙活動"
        )

        # 測試 9：測驗紀錄

        result = {

            "total": 5,

            "correct_count": 4,

            "wrong_count": 1,

            "unanswered_count": 0,

            "wrong_questions": []

        }

        success, message = record_quiz(

            result,

            "English",

            quiz_id="test_quiz_001",

            file_path=test_file

        )

        check(success, "測驗紀錄新增")

        # 測試 10：避免重複測驗

        success, message = record_quiz(

            result,

            "English",

            quiz_id="test_quiz_001",

            file_path=test_file

        )

        check(
            not success,
            "防止重複測驗紀錄"
        )

        # 測試 11：統計分析

        statistics = get_learning_statistics(
            test_file
        )

        check(

            statistics["total_readings"] == 2

            and statistics["total_collected_words"] == 2

            and statistics["total_quizzes"] == 1

            and statistics["average_accuracy"] == 80,

            "學習成果統計正確"

        )

        # 測試 12：七日學習活動

        activity = get_daily_activity(
            7,
            test_file
        )

        check(

            len(activity) == 7

            and activity[-1]["total"] == 5,

            "七日學習活動統計"

        )

        # 測試 13：資料持久化

        reloaded = load_history(test_file)

        check(

            len(reloaded["reading_history"]) == 2

            and len(reloaded["quiz_history"]) == 1,

            "JSON 資料重新讀取正常"

        )

        # 測試 14：無效測驗結果

        success, message = record_quiz(

            {"total": 0},

            "English",

            file_path=test_file

        )

        check(
            not success,
            "無效測驗結果防護"
        )

        # 測試 15：不支援的語言

        success, message = record_vocabulary(

            "bonjour",

            "French",

            file_path=test_file

        )

        check(
            not success,
            "不支援語言防護"
        )

        # 顯示測試統計

        print("\n" + "=" * 60)

        print("學習成果統計")

        print("=" * 60)

        labels = {

            "total_readings": "累計閱讀篇數",

            "unique_articles": "不同文章數量",

            "total_vocabulary_events": "詞彙學習活動",

            "total_collected_words": "累計收藏詞彙",

            "total_quizzes": "累計測驗次數",

            "total_questions": "累計答題數",

            "total_correct": "累計答對數",

            "average_accuracy": "整體測驗正確率 (%)",

            "active_days": "累計學習天數",

            "english_readings": "英文閱讀篇數",

            "vietnamese_readings": "越南文閱讀篇數"

        }

        for key, value in statistics.items():

            print(
                f"{labels[key]}：{value}"
            )

        print("\n近七日學習活動")

        for item in activity:

            print(

                item["date"],

                "| 閱讀：", item["reading"],

                "| 詞彙：", item["vocabulary"],

                "| 測驗：", item["quiz"],

                "| 合計：", item["total"]

            )

        print("\n" + "=" * 60)

        print(f"自動測試：{passed}/15 項通過")

        print("測試資料已隔離，不影響正式紀錄")

        print("=" * 60)


# ============================================================
# 12. 主程式入口
# ============================================================

if __name__ == "__main__":

    run_tests()

    if not is_cloud_mode():
        load_history()
        print(
            "\n正式學習紀錄檔案：",
            HISTORY_FILE
        )
    else:
        print("\n雲端版測試完成，未建立共用學習紀錄。")
