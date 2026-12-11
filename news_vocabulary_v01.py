
# ============================================================
# LinguaDaily 重點單字擷取模組 V01
# News Vocabulary Module
# ============================================================

import re

from collections import Counter
from news_translator import translate_text


# ============================================================
# 1. 語言程度設定
# ============================================================

LEVELS = {
    "初級": 1,
    "中級": 2,
    "高級": 3
}


# ============================================================
# 2. 英文停用詞
# ============================================================

ENGLISH_STOP_WORDS = {
    "a", "an", "the", "is", "am", "are",
    "was", "were", "be", "been", "being",
    "in", "on", "at", "of", "to", "for",
    "from", "with", "by", "and", "or",
    "but", "as", "it", "its", "this",
    "that", "these", "those", "he",
    "she", "they", "we", "you", "i",
    "his", "her", "their", "our",
    "can", "could", "will", "would",
    "should", "may", "might", "must",
    "has", "have", "had", "do", "does",
    "did", "not", "no", "so", "than",
    "then", "there", "here", "what",
    "which", "who", "how", "when",
    "where", "why", "about", "also",
    "more", "some", "many", "said",
    "says", "very", "into", "over",
    "new", "one", "two", "people",
    "all", "such", "other", "way"
}


# ============================================================
# 3. 英文學習詞彙庫
# ============================================================

ENGLISH_VOCABULARY = {

    # 初級詞彙

    "technology": ("科技", "初級"),
    "culture": ("文化", "初級"),
    "travel": ("旅行", "初級"),
    "health": ("健康", "初級"),
    "education": ("教育", "初級"),
    "business": ("商業", "初級"),
    "market": ("市場", "初級"),
    "student": ("學生", "初級"),
    "students": ("學生", "初級"),
    "learning": ("學習", "初級"),
    "improve": ("改善、提升", "初級"),
    "important": ("重要的", "初級"),
    "change": ("改變", "初級"),
    "changes": ("改變", "初級"),
    "changing": ("正在改變", "初級"),
    "daily life": ("日常生活", "初級"),
    "fashion": ("時尚", "初級"),
    "design": ("設計", "初級"),
    "coffee": ("咖啡", "初級"),
    "environment": ("環境", "初級"),
    "community": ("社區、群體", "初級"),

    # 中級詞彙

    "artificial intelligence": (
        "人工智慧", "中級"
    ),

    "innovation": ("創新", "中級"),
    "development": ("發展", "中級"),
    "economic": ("經濟的", "中級"),
    "economy": ("經濟", "中級"),
    "industry": ("產業", "中級"),
    "investment": ("投資", "中級"),
    "consumer": ("消費者", "中級"),
    "traditional": ("傳統的", "中級"),
    "international": ("國際的", "中級"),
    "opportunity": ("機會", "中級"),
    "challenge": ("挑戰", "中級"),
    "digital": ("數位的", "中級"),
    "research": ("研究", "中級"),
    "climate change": ("氣候變遷", "中級"),
    "renewable energy": ("再生能源", "中級"),
    "economic growth": ("經濟成長", "中級"),
    "public health": ("公共衛生", "中級"),

    # 高級詞彙

    "efficiency": ("效率", "高級"),
    "sustainability": ("永續性", "高級"),
    "infrastructure": ("基礎建設", "高級"),
    "transformation": ("轉型", "高級"),
    "globalization": ("全球化", "高級"),
    "competitiveness": ("競爭力", "高級"),
    "productivity": ("生產力", "高級"),
    "implementation": ("實施、執行", "高級"),
    "regulation": ("法規、規範", "高級"),
    "collaboration": ("協作", "高級"),
    "entrepreneurship": ("創業精神", "高級")

}


# ============================================================
# 4. 越南文學習詞彙庫
# ============================================================

VIETNAMESE_VOCABULARY = {

    # 初級詞彙

    "cà phê": ("咖啡", "初級"),
    "cuộc sống": ("生活", "初級"),
    "quan trọng": ("重要的", "初級"),
    "học sinh": ("學生", "初級"),
    "sinh viên": ("大學生", "初級"),
    "học tập": ("學習", "初級"),
    "gia đình": ("家庭", "初級"),
    "du lịch": ("旅遊", "初級"),
    "sức khỏe": ("健康", "初級"),
    "buổi sáng": ("早晨", "初級"),
    "mỗi ngày": ("每天", "初級"),
    "thời trang": ("時尚", "初級"),
    "thiết kế": ("設計", "初級"),
    "Việt Nam": ("越南", "初級"),
    "thay đổi": ("改變", "初級"),
    "con người": ("人類", "初級"),
    "làm việc": ("工作", "初級"),

    # 中級詞彙

    "văn hóa": ("文化", "中級"),
    "công nghệ": ("科技", "中級"),
    "kinh tế": ("經濟", "中級"),
    "giáo dục": ("教育", "中級"),
    "phát triển": ("發展", "中級"),
    "truyền thống": ("傳統", "中級"),
    "thị trường": ("市場", "中級"),
    "doanh nghiệp": ("企業", "中級"),
    "môi trường": ("環境", "中級"),
    "quốc tế": ("國際", "中級"),
    "cơ hội": ("機會", "中級"),
    "thách thức": ("挑戰", "中級"),
    "đầu tư": ("投資", "中級"),
    "nghiên cứu": ("研究", "中級"),
    "đổi mới": ("創新", "中級"),
    "cộng đồng": ("社群、社區", "中級"),

    # 高級詞彙

    "trí tuệ nhân tạo": (
        "人工智慧", "高級"
    ),

    "phát triển bền vững": (
        "永續發展", "高級"
    ),

    "biến đổi khí hậu": (
        "氣候變遷", "高級"
    ),

    "chuyển đổi số": ("數位轉型", "高級"),
    "tăng trưởng kinh tế": ("經濟成長", "高級"),
    "năng lượng tái tạo": ("再生能源", "高級"),
    "cơ sở hạ tầng": ("基礎建設", "高級"),
    "năng suất": ("生產力", "高級"),
    "hiệu quả": ("效率、成效", "高級"),
    "toàn cầu hóa": ("全球化", "高級"),
    "khả năng cạnh tranh": ("競爭力", "高級")

}


# ============================================================
# 5. 文字標準化
# ============================================================

def normalize_text(text):

    if not isinstance(text, str):
        return ""

    text = text.casefold()

    text = re.sub(r"<[^>]+>", " ", text)

    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ============================================================
# 6. 計算詞彙出現次數
# ============================================================

def count_word(text, word):

    pattern = (
        r"(?<!\w)"
        + re.escape(word.casefold())
        + r"(?!\w)"
    )

    return len(
        re.findall(pattern, text)
    )


# ============================================================
# 7. 英文未知詞彙難度估算
# ============================================================

def estimate_english_level(word):

    length = len(word)

    if length <= 5:
        return "初級"

    elif length <= 9:
        return "中級"

    else:
        return "高級"


# ============================================================
# 8. 英文詞彙擷取
# ============================================================

def extract_english_words(text):

    text = normalize_text(text)

    results = {}

    remaining_text = text

    # 優先比對較長片語

    sorted_words = sorted(
        ENGLISH_VOCABULARY,
        key=len,
        reverse=True
    )

    for word in sorted_words:

        frequency = count_word(
            remaining_text,
            word
        )

        if frequency > 0:

            meaning, level = (
                ENGLISH_VOCABULARY[word]
            )

            results[word] = {
                "word": word,
                "meaning": meaning,
                "level": level,
                "frequency": frequency,
                "source": "內建詞彙庫"
            }

            pattern = (
                r"(?<!\w)"
                + re.escape(word)
                + r"(?!\w)"
            )

            remaining_text = re.sub(
                pattern,
                " ",
                remaining_text
            )

    # 擷取其他英文單字

    tokens = re.findall(
        r"[a-z]{3,}",
        remaining_text
    )

    frequencies = Counter(tokens)

    for word, frequency in frequencies.items():

        if word in ENGLISH_STOP_WORDS:
            continue

        if word in results:
            continue

        results[word] = {
            "word": word,
            "meaning": "",
            "level": estimate_english_level(word),
            "frequency": frequency,
            "source": "自動擷取"
        }

    return list(results.values())


# ============================================================
# 9. 越南文詞彙擷取
# ============================================================

def extract_vietnamese_words(text):

    text = normalize_text(text)

    remaining_text = text

    results = []

    # 優先比對較長的多音節詞組

    sorted_words = sorted(
        VIETNAMESE_VOCABULARY,
        key=len,
        reverse=True
    )

    for word in sorted_words:

        frequency = count_word(
            remaining_text,
            word
        )

        if frequency > 0:

            meaning, level = (
                VIETNAMESE_VOCABULARY[word]
            )

            results.append({
                "word": word,
                "meaning": meaning,
                "level": level,
                "frequency": frequency,
                "source": "內建詞彙庫"
            })

            pattern = (
                r"(?<!\w)"
                + re.escape(word.casefold())
                + r"(?!\w)"
            )

            remaining_text = re.sub(
                pattern,
                " ",
                remaining_text
            )

    return results


# ============================================================
# 10. 計算詞彙重要性分數
# ============================================================

def calculate_word_score(
    vocabulary,
    title,
    user_level
):

    word = vocabulary["word"]

    frequency = vocabulary["frequency"]

    word_level = vocabulary["level"]

    # 出現頻率：最高30分

    frequency_score = min(
        frequency * 10,
        30
    )

    # 標題關聯性：最高30分

    title_score = (
        30
        if count_word(title, word) > 0
        else 0
    )

    # 程度適配：最高30分

    if user_level == "不限":

        level_score = 30

    else:

        difference = abs(
            LEVELS.get(user_level, 2)
            - LEVELS.get(word_level, 2)
        )

        level_score = max(
            30 - difference * 15,
            0
        )

    # 詞彙庫匹配：最高10分

    dictionary_score = (
        10
        if vocabulary["source"] == "內建詞彙庫"
        else 0
    )

    total_score = (
        frequency_score
        + title_score
        + level_score
        + dictionary_score
    )

    vocabulary["score"] = total_score

    vocabulary["score_details"] = {
        "frequency": frequency_score,
        "title": title_score,
        "level": level_score,
        "dictionary": dictionary_score
    }

    return vocabulary


# ============================================================
# 11. 取得中文釋義
# ============================================================

def get_word_meaning(vocabulary, language):

    # 優先使用內建詞彙庫

    if vocabulary["meaning"]:

        vocabulary["meaning_source"] = (
            "內建詞彙庫"
        )

        return vocabulary

    # 串接 STEP 15 翻譯模組

    result = translate_text(
        vocabulary["word"],
        language
    )

    if result["success"]:

        vocabulary["meaning"] = (
            result["translation"]
        )

        vocabulary["meaning_source"] = (
            result["service"]
        )

        vocabulary["cached"] = (
            result["cached"]
        )

    else:

        vocabulary["meaning"] = (
            "暫無中文釋義"
        )

        vocabulary["meaning_source"] = (
            "翻譯未成功"
        )

    return vocabulary


# ============================================================
# 12. 新聞重點詞彙擷取主函式
# ============================================================

def extract_vocabulary(
    article,
    user_level="不限",
    top_n=5,
    enable_translation=True
):

    language = article.get(
        "language", ""
    )

    title = normalize_text(
        article.get("title", "")
    )

    summary = normalize_text(
        article.get("summary", "")
    )

    text = title + " " + summary

    if not text.strip():
        return []

    if top_n <= 0:
        return []

    if language == "English":

        vocabulary_list = (
            extract_english_words(text)
        )

    elif language == "Vietnamese":

        vocabulary_list = (
            extract_vietnamese_words(text)
        )

    else:

        return []

    # 計算每個詞彙的重要性

    scored_words = []

    for vocabulary in vocabulary_list:

        vocabulary = calculate_word_score(
            vocabulary,
            title,
            user_level
        )

        scored_words.append(vocabulary)

    # 依分數由高到低排序

    scored_words.sort(
        key=lambda word: word["score"],
        reverse=True
    )

    # 選取前 N 個詞彙

    selected_words = scored_words[:top_n]

    # 取得中文釋義

    for vocabulary in selected_words:

        vocabulary["language"] = language

        if enable_translation:

            get_word_meaning(
                vocabulary,
                language
            )

    return selected_words


# ============================================================
# 13. 顯示詞彙擷取結果
# ============================================================

def display_vocabulary(
    article,
    vocabulary_list,
    user_level
):

    print("\n" + "=" * 60)

    print("新聞語言：", article["language"])

    print("學習程度：", user_level)

    print("新聞標題：", article["title"])

    print("=" * 60)

    if not vocabulary_list:

        print("目前沒有可學習的詞彙。")

        return

    for index, word in enumerate(
        vocabulary_list,
        start=1
    ):

        print("\nTOP", index)

        print("學習詞彙：", word["word"])

        print("中文釋義：", word["meaning"])

        print("詞彙難度：", word["level"])

        print("出現次數：", word["frequency"])

        print("詞彙來源：", word["source"])

        print(
            "釋義來源：",
            word.get("meaning_source", "")
        )

        print("重要性分數：", word["score"], "/ 100")

        print("評分明細：", word["score_details"])

        print("-" * 60)


# ============================================================
# 14. 建立雙語測試新聞
# ============================================================

def create_test_articles():

    return [

        {
            "title": (
                "New technology changes daily life"
            ),

            "language": "English",

            "summary": (
                "Artificial intelligence and technology "
                "can help students improve their learning "
                "efficiency. Innovation creates new "
                "opportunities for education."
            )
        },

        {
            "title": "Văn hóa cà phê Việt Nam",

            "language": "Vietnamese",

            "summary": (
                "Cà phê là một phần quan trọng "
                "trong cuộc sống của người Việt Nam. "
                "Văn hóa cà phê thể hiện truyền thống "
                "và sự phát triển của cộng đồng."
            )
        }

    ]


# ============================================================
# 15. 主程式測試
# ============================================================

if __name__ == "__main__":

    print("=" * 60)

    print("LinguaDaily 重點單字擷取系統 V01")

    print("雙語詞彙辨識與重要性評分")

    print("=" * 60)

    articles = create_test_articles()

    # 英文初級測試

    english_words = extract_vocabulary(
        articles[0],
        user_level="初級",
        top_n=5
    )

    display_vocabulary(
        articles[0],
        english_words,
        "初級"
    )

    # 越南文中級測試

    vietnamese_words = extract_vocabulary(
        articles[1],
        user_level="中級",
        top_n=5
    )

    display_vocabulary(
        articles[1],
        vietnamese_words,
        "中級"
    )

    # 英文片語辨識測試

    phrase_test = extract_english_words(
        "Artificial intelligence improves technology."
    )

    assert any(
        word["word"] == "artificial intelligence"
        for word in phrase_test
    )

    # 越南文多音節詞組測試

    vietnamese_test = extract_vietnamese_words(
        "Trí tuệ nhân tạo và công nghệ."
    )

    assert any(
        word["word"] == "trí tuệ nhân tạo"
        for word in vietnamese_test
    )

    # 停用詞測試

    assert extract_english_words(
        "the and is are"
    ) == []

    # 空白資料測試

    assert extract_vocabulary({
        "title": "",
        "summary": "",
        "language": "English"
    }) == []

    # 不支援語言測試

    assert extract_vocabulary({
        "title": "Test",
        "summary": "Test",
        "language": "Japanese"
    }) == []

    # 重複詞彙測試

    all_words = english_words + vietnamese_words

    for words in [english_words, vietnamese_words]:

        assert len(words) == len(
            set(word["word"] for word in words)
        )

    # TOP 5 數量測試

    assert len(english_words) == 5

    assert len(vietnamese_words) == 5

    # 分數範圍測試

    assert all(
        0 <= word["score"] <= 100
        for word in all_words
    )

    # 排序測試

    for words in [english_words, vietnamese_words]:

        scores = [
            word["score"]
            for word in words
        ]

        assert scores == sorted(
            scores,
            reverse=True
        )

    # 程度適配評分測試

    test_word = {
        "word": "technology",
        "level": "初級",
        "frequency": 1,
        "source": "內建詞彙庫"
    }

    beginner_score = calculate_word_score(
        test_word.copy(),
        "",
        "初級"
    )["score"]

    advanced_score = calculate_word_score(
        test_word.copy(),
        "",
        "高級"
    )["score"]

    assert beginner_score > advanced_score

    # 中文釋義測試

    meaning_count = sum(
        bool(word["meaning"])
        and word["meaning"] != "暫無中文釋義"
        for word in all_words
    )

    # 測試統計

    print("\n" + "=" * 60)

    print("重點單字擷取模組測試統計")

    print("=" * 60)

    print("英文詞彙庫：", len(ENGLISH_VOCABULARY), "筆")

    print("越南文詞彙庫：", len(VIETNAMESE_VOCABULARY), "筆")

    print("英文重點詞彙：", len(english_words), "筆")

    print("越南文重點詞彙：", len(vietnamese_words), "筆")

    print("成功取得中文釋義：", meaning_count, "/ 10")

    print("英文片語辨識：通過")

    print("越南文多音節詞組辨識：通過")

    print("停用詞過濾：通過")

    print("空白資料處理：通過")

    print("不支援語言處理：通過")

    print("重複詞彙排除：通過")

    print("TOP 5 數量測試：通過")

    print("重要性分數範圍：通過")

    print("詞彙排序測試：通過")

    print("程度適配評分測試：通過")

    if meaning_count == 10:

        print("\n整體功能測試：全部通過")

    else:

        print("\n整體功能測試：部分釋義需要檢查")

    print("\n重點單字擷取模組測試結束")

    print("=" * 60)
