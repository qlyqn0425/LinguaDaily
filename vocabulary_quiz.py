
from chinese_utils import to_traditional_chinese

# ============================================================
# LinguaDaily 單字測驗系統 V02
# Independent Distractor Bank
# ============================================================

import json
import random
import re
import unicodedata

from pathlib import Path

from vocabulary_manager import load_vocabulary

from vocabulary_quiz_v01 import (
    filter_quiz_vocabulary,
    check_answer,
    calculate_quiz_result,
    display_quiz,
    display_quiz_result,
    create_test_vocabulary
)


# ============================================================
# 1. 基本設定
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

DISTRACTOR_FILE = (
    BASE_DIR / "data" / "distractor_bank.json"
)

LEVELS = ["初級", "中級", "高級"]

SUPPORTED_POS = [
    "noun",
    "verb",
    "adjective",
    "adverb",
    "function"
]


# ============================================================
# 2. 載入獨立干擾詞彙庫
# ============================================================

def load_distractor_bank():

    if not DISTRACTOR_FILE.is_file():

        raise FileNotFoundError(
            "找不到 distractor_bank.json"
        )

    with open(
        DISTRACTOR_FILE,
        "r",
        encoding="utf-8-sig"
    ) as file:

        data = json.load(file)

    entries = []

    for pos, levels in data["categories"].items():

        for level, meanings in levels.items():

            for meaning in meanings:

                entries.append({

                    "meaning": to_traditional_chinese(meaning),

                    "pos": pos,

                    "level": level

                })

    return entries


# ============================================================
# 3. 中文釋義正規化
# ============================================================

def normalize_meaning(text):

    text = unicodedata.normalize(
        "NFKC",
        str(text)
    )

    return re.sub(
        r"[\W_]+",
        "",
        text
    ).casefold()


def split_meaning(text):

    parts = re.split(
        r"[、，,；;/／|。]+",
        str(text)
    )

    return {

        normalize_meaning(part)

        for part in parts

        if normalize_meaning(part)

    }


# ============================================================
# 4. 排除相同或明顯相近的釋義
# ============================================================

def meanings_overlap(first, second):

    a = normalize_meaning(first)

    b = normalize_meaning(second)

    if not a or not b:

        return False

    if a == b:

        return True

    if split_meaning(first) & split_meaning(second):

        return True

    if min(len(a), len(b)) >= 2:

        if a in b or b in a:

            return True

    return False


# ============================================================
# 5. 詞性推估
# ============================================================

VERB_MEANINGS = {

    "閱讀", "學習", "工作", "改善", "提升",
    "增加", "減少", "改變", "發展", "建立",
    "使用", "創造", "分析", "比較", "解決",
    "管理", "提供", "保護", "調整", "評估",
    "執行", "支持", "幫助", "選擇", "購買",
    "販售", "開始", "結束", "整合", "推動",
    "考慮", "開發", "協助", "支援", "等待"

}

FUNCTION_WORDS = {

    "is", "am", "are", "was", "were", "be",
    "the", "a", "an", "and", "or", "but",
    "of", "to", "in", "on", "at", "for",
    "i", "you", "he", "she", "it", "we",
    "they", "our", "their", "my", "your",
    "his", "her", "this", "that",
    "và", "là", "của", "đang", "đã",
    "sẽ", "không", "tôi", "bạn", "nhưng",
    "để", "cho", "từ", "đến"

}


def infer_pos(item):

    supplied_pos = item.get("pos", "")

    if supplied_pos in SUPPORTED_POS:

        return supplied_pos

    word = item.get(
        "word",
        ""
    ).strip().casefold()

    meaning = item.get(
        "meaning",
        ""
    ).strip()

    if word in FUNCTION_WORDS:

        return "function"

    if meaning.endswith("地"):

        return "adverb"

    if meaning.endswith("的"):

        return "adjective"

    if (

        meaning.startswith("正在")

        or split_meaning(meaning) & VERB_MEANINGS

    ):

        return "verb"

    if item.get("language") == "English":

        if word.endswith("ly"):

            return "adverb"

        if word.endswith(
            ("able", "ible", "ous", "ive", "ful", "less")
        ):

            return "adjective"

    return "noun"


# ============================================================
# 6. 計算干擾選項適合程度
# ============================================================

def calculate_distractor_score(
    entry,
    target_pos,
    target_level
):

    score = 0

    if entry["pos"] == target_pos:

        score += 60

    if entry["level"] == target_level:

        score += 30

    elif (

        entry["level"] in LEVELS

        and target_level in LEVELS

    ):

        distance = abs(

            LEVELS.index(entry["level"])

            - LEVELS.index(target_level)

        )

        if distance == 1:

            score += 15

    # 增加隨機性，避免固定選項
    score += random.uniform(0, 10)

    return score


# ============================================================
# 7. 產生智慧干擾選項
# ============================================================

def generate_smart_distractors(

    item,

    bank,

    exam_answers,

    used_distractors

):

    correct_meaning = item["meaning"]

    target_pos = infer_pos(item)

    target_level = item.get(
        "level",
        "中級"
    )

    candidates = []

    for entry in bank:

        meaning = entry["meaning"]

        # 排除正確答案及明顯相近釋義
        if meanings_overlap(
            meaning,
            correct_meaning
        ):

            continue

        # 排除本次所有考題的正確答案
        if any(

            meanings_overlap(meaning, answer)

            for answer in exam_answers

        ):

            continue

        score = calculate_distractor_score(

            entry,

            target_pos,

            target_level

        )

        # 已出現的干擾選項降低優先順序
        if normalize_meaning(
            meaning
        ) in used_distractors:

            score -= 100

        candidates.append({

            "meaning": meaning,

            "score": score

        })

    candidates.sort(

        key=lambda entry: entry["score"],

        reverse=True

    )

    selected = []

    for candidate in candidates:

        meaning = candidate["meaning"]

        if any(

            meanings_overlap(meaning, existing)

            for existing in selected

        ):

            continue

        selected.append(meaning)

        if len(selected) == 3:

            break

    if len(selected) < 3:

        return []

    for meaning in selected:

        used_distractors.add(

            normalize_meaning(meaning)

        )

    return selected


# ============================================================
# 8. 建立單一測驗題目
# ============================================================

def create_smart_question(

    item,

    bank,

    exam_answers,

    used_distractors

):

    distractors = generate_smart_distractors(

        item,

        bank,

        exam_answers,

        used_distractors

    )

    if len(distractors) != 3:

        return None

    correct_answer = item["meaning"]

    options = [

        correct_answer,

        *distractors

    ]

    random.shuffle(options)

    return {

        "vocabulary_id": item["id"],

        "word": item["word"],

        "language": item["language"],

        "level": item["level"],

        "status": item["status"],

        "options": options,

        "correct_answer": correct_answer,

        "correct_index": options.index(
            correct_answer
        ),

        "distractor_source": "independent_bank",

        "estimated_pos": infer_pos(item)

    }


# ============================================================
# 9. 產生完整測驗
# ============================================================

def generate_quiz(

    vocabulary=None,

    language="全部",

    level="全部",

    status="全部",

    question_count=5

):

    if vocabulary is None:

        vocabulary = load_vocabulary()

    # 建立繁體中文測驗題庫副本
    vocabulary = [
        {
            **item,
            "meaning": to_traditional_chinese(
                item.get("meaning", "")
            )
        }
        for item in vocabulary
    ]

    if (

        type(question_count) is not int

        or question_count <= 0

    ):

        return []

    eligible = filter_quiz_vocabulary(

        vocabulary,

        language=language,

        level=level,

        status=status

    )

    eligible = [

        item

        for item in eligible

        if item.get("meaning", "").strip()

    ]

    if not eligible:

        return []

    # 先選定整份考卷的題目
    selected_items = random.sample(

        eligible,

        min(question_count, len(eligible))

    )

    # 蒐集所有考題正確答案
    exam_answers = [

        item["meaning"]

        for item in selected_items

    ]

    bank = load_distractor_bank()

    used_distractors = set()

    questions = []

    for item in selected_items:

        question = create_smart_question(

            item,

            bank,

            exam_answers,

            used_distractors

        )

        if question is not None:

            questions.append(question)

    return questions


# ============================================================
# 10. 建立測試用題庫
# ============================================================

def create_demo_vocabulary():

    rows = [

        ("technology", "科技", "English", "初級"),

        ("education", "教育", "English", "初級"),

        ("artificial intelligence", "人工智慧",
         "English", "中級"),

        ("daily life", "日常生活",
         "English", "初級"),

        ("improve", "改善", "English", "初級"),

        ("environment", "環境", "English", "中級"),

        ("công nghệ", "科技",
         "Vietnamese", "初級"),

        ("giáo dục", "教育",
         "Vietnamese", "初級"),

        ("trí tuệ nhân tạo", "人工智慧",
         "Vietnamese", "中級"),

        ("cuộc sống", "生活",
         "Vietnamese", "初級"),

        ("phát triển", "發展",
         "Vietnamese", "中級"),

        ("môi trường", "環境",
         "Vietnamese", "中級")

    ]

    return [

        {

            "id": f"demo_{index}",

            "word": word,

            "meaning": meaning,

            "language": language,

            "level": level,

            "status": "學習中"

        }

        for index, (
            word,
            meaning,
            language,
            level
        ) in enumerate(rows)

    ]


# ============================================================
# 11. 自動化測試
# ============================================================

def run_tests():

    random.seed(42)

    vocabulary = create_demo_vocabulary()

    bank = load_distractor_bank()

    assert len(bank) >= 200

    print("[PASS] 獨立干擾詞彙庫")

    print("詞彙庫總數：", len(bank))

    english_quiz = generate_quiz(

        vocabulary,

        language="English",

        question_count=5

    )

    assert len(english_quiz) == 5

    print("[PASS] 英文測驗出題")

    vietnamese_quiz = generate_quiz(

        vocabulary,

        language="Vietnamese",

        question_count=5

    )

    assert len(vietnamese_quiz) == 5

    print("[PASS] 越南文測驗出題")

    all_questions = (

        english_quiz + vietnamese_quiz

    )

    assert all(

        len(q["options"]) == 4

        and len(set(q["options"])) == 4

        for q in all_questions

    )

    print("[PASS] 四個不重複選項")

    assert all(

        q["options"][q["correct_index"]]

        == q["correct_answer"]

        for q in all_questions

    )

    print("[PASS] 正確答案索引")

    # 確認其他考題答案不會成為干擾選項
    for quiz in [english_quiz, vietnamese_quiz]:

        answers = [

            q["correct_answer"]

            for q in quiz

        ]

        for q in quiz:

            wrong_options = [

                option

                for index, option

                in enumerate(q["options"])

                if index != q["correct_index"]

            ]

            assert not any(

                meanings_overlap(option, answer)

                for option in wrong_options

                for answer in answers

            )

    print("[PASS] 排除所有考題正確答案")

    # 確認干擾選項來自獨立詞彙庫
    bank_meanings = {

        entry["meaning"]

        for entry in bank

    }

    for q in all_questions:

        for index, option in enumerate(q["options"]):

            if index != q["correct_index"]:

                assert option in bank_meanings

    print("[PASS] 獨立干擾選項來源")

    assert meanings_overlap(
        "改善",
        "改善、提升"
    )

    assert meanings_overlap(
        "人工智慧",
        "人工智慧技術"
    )

    print("[PASS] 相近釋義文字排除")

    assert infer_pos({

        "word": "improve",

        "meaning": "改善",

        "language": "English"

    }) == "verb"

    print("[PASS] 基礎詞性推估")

    beginner_quiz = generate_quiz(

        vocabulary,

        language="English",

        level="初級",

        question_count=10

    )

    assert len(beginner_quiz) == 4

    assert all(

        q["level"] == "初級"

        for q in beginner_quiz

    )

    print("[PASS] 難度篩選")

    small_quiz = generate_quiz(

        vocabulary[:1],

        question_count=5

    )

    assert len(small_quiz) == 1

    assert len(small_quiz[0]["options"]) == 4

    print("[PASS] 僅有一個收藏單字仍可出題")

    assert generate_quiz([]) == []

    assert generate_quiz(
        vocabulary,
        question_count=0
    ) == []

    print("[PASS] 空題庫及無效題數處理")

    # 模擬答對三題、答錯兩題
    answers = [

        q["correct_index"]

        if index < 3

        else (q["correct_index"] + 1) % 4

        for index, q in enumerate(english_quiz)

    ]

    result = calculate_quiz_result(

        english_quiz,

        answers

    )

    assert result["correct_count"] == 3

    assert result["wrong_count"] == 2

    assert result["accuracy"] == 60.0

    print("[PASS] 測驗計分相容性")

    assert len(result["wrong_questions"]) == 2

    print("[PASS] 錯題回顧相容性")

    # 統計跨題干擾選項重複率
    wrong_options = [

        normalize_meaning(option)

        for q in english_quiz

        for index, option in enumerate(q["options"])

        if index != q["correct_index"]

    ]

    unique_count = len(set(wrong_options))

    repeat_count = len(wrong_options) - unique_count

    repeat_rate = (

        repeat_count / len(wrong_options) * 100

    )

    print("\n【干擾選項統計】")

    print("干擾選項總數：", len(wrong_options))

    print("不重複選項數：", unique_count)

    print("重複選項數：", repeat_count)

    print("重複率：", round(repeat_rate, 1), "%")

    print("\n【英文測驗示範】")

    print_questions(english_quiz)

    print("\n【越南文測驗示範】")

    print_questions(vietnamese_quiz)

    print("\n【模擬計分結果】")

    print("正確題數：", result["correct_count"])

    print("錯誤題數：", result["wrong_count"])

    print("正確率：", result["accuracy"], "%")

    print("=" * 60)

    print("基礎自動化測試：14 / 14 通過")

    print("=" * 60)


# ============================================================
# 12. 顯示測驗示範
# ============================================================

def print_questions(questions):

    for index, question in enumerate(
        questions,
        start=1
    ):

        print(

            f"\n第 {index} 題："

            f"{question['word']}"

        )

        for label, option in zip(

            ["A", "B", "C", "D"],

            question["options"]

        ):

            print(f"  {label}. {option}")

        print(

            "正確答案：",

            question["correct_answer"]

        )

        print(

            "推估詞性：",

            question["estimated_pos"]

        )


if __name__ == "__main__":

    run_tests()
