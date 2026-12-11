import random
from vocabulary_manager import load_vocabulary


# ==========================================
# LinguaDaily 單字練習測驗系統 V01
# 雙語選擇題、隨機出題、計分與錯題回顧
# ==========================================


# 備用中文選項
FALLBACK_MEANINGS = [
    "科技", "文化", "經濟", "教育",
    "環境", "健康", "旅遊", "交通",
    "發展", "研究", "新聞", "市場",
    "社會", "生活", "工作", "政府",
    "國際", "企業", "能源", "藝術",
    "歷史", "自然", "運動", "音樂",
    "食物", "家庭", "城市", "學習"
]

SUPPORTED_LANGUAGES = [
    "English",
    "Vietnamese"
]

SUPPORTED_LEVELS = [
    "初級", "中級", "高級"
]

SUPPORTED_STATUS = [
    "未學習", "學習中", "已熟悉"
]


# ==========================================
# 1. 篩選測驗題庫
# ==========================================

def filter_quiz_vocabulary(
    vocabulary,
    language="全部",
    level="全部",
    status="全部"
):

    if language not in SUPPORTED_LANGUAGES + ["全部", "不限"]:
        return []

    if level not in SUPPORTED_LEVELS + ["全部", "不限"]:
        return []

    if status not in SUPPORTED_STATUS + ["全部", "不限"]:
        return []

    results = []
    seen = set()

    for item in vocabulary:

        if not isinstance(item, dict):
            continue

        word = str(item.get("word") or "").strip()
        meaning = str(item.get("meaning") or "").strip()

        if not word or not meaning:
            continue

        if item.get("language") not in SUPPORTED_LANGUAGES:
            continue

        if language not in ["全部", "不限"]:
            if item.get("language") != language:
                continue

        if level not in ["全部", "不限"]:
            if item.get("level") != level:
                continue

        if status not in ["全部", "不限"]:
            if item.get("status") != status:
                continue

        key = (
            item.get("language"),
            word.casefold()
        )

        if key in seen:
            continue

        seen.add(key)
        results.append(item)

    return results


# ==========================================
# 2. 產生錯誤選項
# ==========================================

def generate_distractors(correct_meaning, vocabulary):

    candidates = []

    for item in vocabulary:

        meaning = str(item.get("meaning") or "").strip()

        if meaning and meaning != correct_meaning:

            if meaning not in candidates:
                candidates.append(meaning)

    # 優先使用收藏單字的中文釋義
    if len(candidates) >= 3:
        return random.sample(candidates, 3)

    # 題庫不足時使用備用選項
    fallback = [
        meaning
        for meaning in FALLBACK_MEANINGS
        if meaning != correct_meaning
        and meaning not in candidates
    ]

    needed = 3 - len(candidates)

    candidates.extend(
        random.sample(fallback, needed)
    )

    return candidates


# ==========================================
# 3. 建立單一測驗題目
# ==========================================

def create_question(item, vocabulary):

    correct_answer = item["meaning"].strip()

    distractors = generate_distractors(
        correct_answer,
        vocabulary
    )

    options = [correct_answer] + distractors

    random.shuffle(options)

    question = {
        "vocabulary_id": item.get("id", ""),
        "word": item["word"].strip(),
        "language": item.get("language", ""),
        "level": item.get("level", ""),
        "status": item.get("status", ""),
        "options": options,
        "correct_answer": correct_answer,
        "correct_index": options.index(correct_answer)
    }

    return question


# ==========================================
# 4. 隨機產生測驗
# ==========================================

def generate_quiz(
    vocabulary=None,
    language="全部",
    level="全部",
    status="全部",
    question_count=5
):

    if vocabulary is None:
        vocabulary = load_vocabulary()

    if type(question_count) is not int:
        return []

    if question_count <= 0:
        return []

    filtered = filter_quiz_vocabulary(
        vocabulary,
        language,
        level,
        status
    )

    if not filtered:
        return []

    actual_count = min(
        question_count,
        len(filtered)
    )

    selected = random.sample(
        filtered,
        actual_count
    )

    questions = []

    for item in selected:

        # 優先使用相同語言的收藏詞彙
        same_language = filter_quiz_vocabulary(
            vocabulary,
            language=item["language"]
        )

        question = create_question(
            item,
            same_language
        )

        questions.append(question)

    return questions


# ==========================================
# 5. 判定單題答案
# ==========================================

def check_answer(question, selected_index):

    options = question["options"]

    if type(selected_index) is not int:
        return False

    if selected_index < 0:
        return False

    if selected_index >= len(options):
        return False

    return (
        options[selected_index]
        == question["correct_answer"]
    )


# ==========================================
# 6. 計算測驗結果
# ==========================================

def calculate_quiz_result(questions, answers):

    total = len(questions)

    correct_count = 0
    wrong_count = 0
    unanswered_count = 0

    details = []
    wrong_questions = []

    for index, question in enumerate(questions):

        selected_index = (
            answers[index]
            if index < len(answers)
            else None
        )

        valid_answer = (
            type(selected_index) is int
            and 0 <= selected_index < len(question["options"])
        )

        if valid_answer:

            user_answer = question["options"][selected_index]

            is_correct = check_answer(
                question,
                selected_index
            )

            if is_correct:
                correct_count += 1
                result_status = "答對"

            else:
                wrong_count += 1
                result_status = "答錯"

        else:

            user_answer = "未作答"
            is_correct = False
            unanswered_count += 1
            result_status = "未作答"

        detail = {
            "vocabulary_id": question.get(
                "vocabulary_id", ""
            ),
            "word": question["word"],
            "language": question["language"],
            "level": question["level"],
            "user_answer": user_answer,
            "correct_answer": question["correct_answer"],
            "is_correct": is_correct,
            "result_status": result_status
        }

        details.append(detail)

        if not is_correct:
            wrong_questions.append(detail)

    accuracy = (
        round(correct_count / total * 100, 1)
        if total > 0
        else 0.0
    )

    if total == 0:
        feedback = "目前沒有測驗題目"

    elif accuracy == 100:
        feedback = "太棒了！所有題目全部答對！"

    elif accuracy >= 80:
        feedback = "表現優秀，再複習少量詞彙即可。"

    elif accuracy >= 60:
        feedback = "表現不錯，建議加強錯題複習。"

    else:
        feedback = "繼續練習，逐步累積詞彙能力。"

    return {
        "total": total,
        "correct_count": correct_count,
        "wrong_count": wrong_count,
        "unanswered_count": unanswered_count,
        "accuracy": accuracy,
        "feedback": feedback,
        "details": details,
        "wrong_questions": wrong_questions
    }


# ==========================================
# 7. 顯示測驗題目
# ==========================================

def display_quiz(questions):

    for index, question in enumerate(questions, 1):

        print("=" * 65)
        print(f"第 {index} 題")
        print(f"學習詞彙：{question['word']}")
        print(f"詞彙語言：{question['language']}")
        print(f"詞彙難度：{question['level']}")
        print("請選擇正確的中文釋義：")

        for option_index, option in enumerate(
            question["options"]
        ):

            letter = chr(65 + option_index)

            print(f"{letter}. {option}")

        print()


# ==========================================
# 8. 顯示測驗結果
# ==========================================

def display_quiz_result(result):

    print("=" * 65)
    print("LinguaDaily 單字測驗結果")
    print("=" * 65)

    print(f"測驗總題數：{result['total']}")
    print(f"答對題數：{result['correct_count']}")
    print(f"答錯題數：{result['wrong_count']}")
    print(f"未作答題數：{result['unanswered_count']}")
    print(f"測驗正確率：{result['accuracy']}%")
    print(f"學習回饋：{result['feedback']}")

    print()
    print("【錯題與未作答回顧】")

    if not result["wrong_questions"]:

        print("沒有需要複習的題目。")

    else:

        for item in result["wrong_questions"]:

            print("-" * 65)
            print(f"學習詞彙：{item['word']}")
            print(f"詞彙語言：{item['language']}")
            print(f"你的答案：{item['user_answer']}")
            print(f"正確答案：{item['correct_answer']}")
            print(f"作答結果：{item['result_status']}")

    print("=" * 65)


# ==========================================
# 9. 建立獨立測試資料
# ==========================================

def create_test_vocabulary():

    data = [
        ("en01", "technology", "科技",
         "English", "初級", "已熟悉"),

        ("en02", "artificial intelligence", "人工智慧",
         "English", "中級", "學習中"),

        ("en03", "daily life", "日常生活",
         "English", "初級", "未學習"),

        ("en04", "economy", "經濟",
         "English", "中級", "學習中"),

        ("en05", "environment", "環境",
         "English", "中級", "未學習"),

        ("en06", "education", "教育",
         "English", "初級", "已熟悉"),

        ("vi01", "văn hóa", "文化",
         "Vietnamese", "中級", "學習中"),

        ("vi02", "cà phê", "咖啡",
         "Vietnamese", "初級", "已熟悉"),

        ("vi03", "phát triển", "發展",
         "Vietnamese", "中級", "未學習"),

        ("vi04", "Việt Nam", "越南",
         "Vietnamese", "初級", "已熟悉"),

        ("vi05", "du lịch", "旅遊",
         "Vietnamese", "初級", "學習中"),

        ("vi06", "kinh tế", "經濟",
         "Vietnamese", "中級", "未學習")
    ]

    vocabulary = []

    for item in data:

        vocabulary.append({
            "id": item[0],
            "word": item[1],
            "meaning": item[2],
            "language": item[3],
            "level": item[4],
            "status": item[5]
        })

    return vocabulary


# ==========================================
# 10. 自動化功能測試
# ==========================================

def run_tests():

    random.seed(42)

    vocabulary = create_test_vocabulary()

    print("=" * 65)
    print("LinguaDaily 單字練習測驗系統 V01")
    print("雙語選擇題、隨機出題與學習評量")
    print("=" * 65)

    # 測試一：英文測驗

    print("\n【測試一：英文單字測驗】")

    english_quiz = generate_quiz(
        vocabulary,
        language="English",
        question_count=5
    )

    assert len(english_quiz) == 5

    assert all(
        q["language"] == "English"
        for q in english_quiz
    )

    display_quiz(english_quiz)

    # 測試二：越南文測驗

    print("\n【測試二：越南文單字測驗】")

    vietnamese_quiz = generate_quiz(
        vocabulary,
        language="Vietnamese",
        question_count=5
    )

    assert len(vietnamese_quiz) == 5

    assert all(
        q["language"] == "Vietnamese"
        for q in vietnamese_quiz
    )

    display_quiz(vietnamese_quiz)

    # 測試三：選項完整性

    for question in english_quiz + vietnamese_quiz:

        assert len(question["options"]) == 4

        assert len(set(question["options"])) == 4

        assert question["correct_answer"] in question["options"]

        assert question["options"][
            question["correct_index"]
        ] == question["correct_answer"]

    assert len({
        q["vocabulary_id"]
        for q in english_quiz
    }) == 5

    print("四選一選項完整性：通過")
    print("重複選項檢查：通過")
    print("正確答案索引：通過")
    print("重複題目檢查：通過")

    # 測試四：難度與熟悉程度

    beginner_quiz = generate_quiz(
        vocabulary,
        language="English",
        level="初級",
        question_count=10
    )

    assert len(beginner_quiz) == 3

    assert all(
        q["level"] == "初級"
        for q in beginner_quiz
    )

    learning_quiz = generate_quiz(
        vocabulary,
        status="學習中",
        question_count=10
    )

    assert len(learning_quiz) == 4

    assert all(
        q["status"] == "學習中"
        for q in learning_quiz
    )

    print("\n【測試四：題庫篩選】")
    print("初級英文題目：", len(beginner_quiz))
    print("學習中題目：", len(learning_quiz))
    print("難度篩選：通過")
    print("熟悉程度篩選：通過")

    # 測試五：模擬測驗結果

    print("\n【測試五：測驗計分】")

    answers = []

    for index, question in enumerate(english_quiz):

        if index < 3:

            answers.append(
                question["correct_index"]
            )

        else:

            answers.append(
                (question["correct_index"] + 1) % 4
            )

    result = calculate_quiz_result(
        english_quiz,
        answers
    )

    assert result["total"] == 5
    assert result["correct_count"] == 3
    assert result["wrong_count"] == 2
    assert result["accuracy"] == 60.0
    assert len(result["wrong_questions"]) == 2

    display_quiz_result(result)

    # 測試六：全部答對

    perfect_answers = [
        q["correct_index"]
        for q in english_quiz
    ]

    perfect_result = calculate_quiz_result(
        english_quiz,
        perfect_answers
    )

    assert perfect_result["accuracy"] == 100.0
    assert perfect_result["wrong_count"] == 0

    print("全部答對測試：通過")

    # 測試七：全部答錯

    wrong_answers = [
        (q["correct_index"] + 1) % 4
        for q in english_quiz
    ]

    wrong_result = calculate_quiz_result(
        english_quiz,
        wrong_answers
    )

    assert wrong_result["accuracy"] == 0.0
    assert wrong_result["wrong_count"] == 5

    print("全部答錯測試：通過")

    # 測試八：未作答

    unanswered_result = calculate_quiz_result(
        english_quiz,
        []
    )

    assert unanswered_result["unanswered_count"] == 5
    assert unanswered_result["accuracy"] == 0.0

    print("未作答處理：通過")

    # 測試九：題庫不足

    small_quiz = generate_quiz(
        vocabulary[:1],
        question_count=10
    )

    assert len(small_quiz) == 1

    assert len(
        set(small_quiz[0]["options"])
    ) == 4

    print("題庫不足處理：通過")
    print("備用干擾選項：通過")

    # 測試十：例外處理

    assert generate_quiz([]) == []

    assert generate_quiz(
        vocabulary,
        question_count=0
    ) == []

    assert generate_quiz(
        vocabulary,
        question_count=-1
    ) == []

    assert generate_quiz(
        vocabulary,
        language="Japanese"
    ) == []

    assert generate_quiz(
        vocabulary,
        level="專家"
    ) == []

    assert generate_quiz(
        vocabulary,
        status="未知"
    ) == []

    assert generate_quiz(
        [{"word": "", "meaning": ""}]
    ) == []

    assert check_answer(
        english_quiz[0], -1
    ) is False

    assert check_answer(
        english_quiz[0], 10
    ) is False

    assert check_answer(
        english_quiz[0], None
    ) is False

    assert calculate_quiz_result(
        [], []
    )["accuracy"] == 0.0

    print("空白題庫處理：通過")
    print("無效題數處理：通過")
    print("不支援語言處理：通過")
    print("無效篩選條件處理：通過")
    print("無效答案處理：通過")
    print("空白測驗計分：通過")

    # 測試統計

    print("\n" + "=" * 65)
    print("單字練習測驗模組測試統計")
    print("=" * 65)

    print("測試題庫總數：", len(vocabulary))
    print("英文題庫：6 筆")
    print("越南文題庫：6 筆")
    print("英文測驗題數：", len(english_quiz))
    print("越南文測驗題數：", len(vietnamese_quiz))
    print("每題選項數量：4")
    print("模擬答對題數：", result["correct_count"])
    print("模擬答錯題數：", result["wrong_count"])
    print("模擬測驗正確率：", result["accuracy"], "%")

    test_items = [
        "英文測驗",
        "越南文測驗",
        "選項完整性",
        "重複選項檢查",
        "正確答案索引",
        "重複題目檢查",
        "難度篩選",
        "熟悉程度篩選",
        "測驗計分",
        "錯題回顧",
        "全部答對測試",
        "全部答錯測試",
        "未作答處理",
        "題庫不足處理",
        "備用干擾選項",
        "例外處理"
    ]

    for item in test_items:
        print(f"{item}：通過")

    print("測試資料隔離：通過")
    print("\n整體功能測試：全部通過")
    print("\n單字練習測驗模組測試結束")
    print("=" * 65)


if __name__ == "__main__":

    run_tests()