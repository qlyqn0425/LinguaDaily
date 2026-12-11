from chinese_utils import to_traditional_chinese

# ============================================================
# LinguaDaily 重點單字擷取模組 V02
# News Vocabulary Module
# ============================================================

import re
import unicodedata

from collections import Counter
from functools import lru_cache

from news_translator import translate_text

# 沿用 V01 基礎詞彙庫
from news_vocabulary_v01 import (
    ENGLISH_VOCABULARY,
    VIETNAMESE_VOCABULARY,
    ENGLISH_STOP_WORDS
)

# 越南文斷詞套件
try:
    from underthesea import word_tokenize
    UNDERthesea_AVAILABLE = True

except ImportError:
    UNDERthesea_AVAILABLE = False


# ============================================================
# 1. 語言及程度設定
# ============================================================

LEVELS = {
    "初級": 1,
    "中級": 2,
    "高級": 3
}

LANGUAGE_SETTINGS = {
    "English": {
        "code": "en",
        "translation_target": "zh-TW"
    },
    "Vietnamese": {
        "code": "vi",
        "translation_target": "zh-TW"
    }
}

# 未來可新增繁體中文學習設定


# ============================================================
# 2. 文字正規化
# ============================================================

def normalize_text(text):

    if not isinstance(text, str):
        return ""

    text = unicodedata.normalize("NFC", text)

    text = text.replace("’", "'")

    text = re.sub(r"\s+", " ", text)

    return text.strip().casefold()


# ============================================================
# 3. 建立新版詞彙庫
# ============================================================

ENGLISH_DICTIONARY = {
    normalize_text(word): value
    for word, value in ENGLISH_VOCABULARY.items()
}

VIETNAMESE_DICTIONARY = {
    normalize_text(word): value
    for word, value in VIETNAMESE_VOCABULARY.items()
}

ENGLISH_DICTIONARY.update({

    "government": ("政府", "初級"),
    "president": ("總統", "初級"),
    "election": ("選舉", "中級"),
    "agreement": ("協議", "中級"),
    "conflict": ("衝突", "中級"),
    "security": ("安全", "中級"),
    "employment": ("就業", "中級"),
    "inflation": ("通貨膨脹", "高級"),
    "supply chain": ("供應鏈", "中級"),
    "consumer demand": ("消費需求", "中級"),
    "human rights": ("人權", "中級"),
    "foreign policy": ("外交政策", "高級"),
    "economic policy": ("經濟政策", "高級"),
    "natural disaster": ("自然災害", "中級"),
    "mental health": ("心理健康", "中級"),
    "digital technology": ("數位科技", "中級"),
    "transportation": ("交通運輸", "中級"),
    "investment": ("投資", "中級"),
    "manufacturing": ("製造業", "中級"),
    "environmental protection": (
        "環境保護", "高級"
    )

})

VIETNAMESE_DICTIONARY.update({

    "chính phủ": ("政府", "初級"),
    "tổng thống": ("總統", "初級"),
    "thủ tướng": ("總理", "中級"),
    "bầu cử": ("選舉", "中級"),
    "an ninh": ("安全、治安", "中級"),
    "xã hội": ("社會", "初級"),
    "người dân": ("民眾", "初級"),
    "thành phố": ("城市", "初級"),
    "đất nước": ("國家", "初級"),
    "thế giới": ("世界", "初級"),
    "thông tin": ("資訊", "初級"),
    "tin tức": ("新聞", "初級"),
    "sản phẩm": ("產品", "初級"),
    "dịch vụ": ("服務", "初級"),
    "khách hàng": ("顧客", "初級"),
    "công ty": ("公司", "初級"),
    "nhân viên": ("員工", "初級"),
    "việc làm": ("工作機會", "初級"),
    "thu nhập": ("收入", "中級"),
    "chi phí": ("成本、費用", "中級"),
    "giá cả": ("價格", "初級"),
    "tăng trưởng": ("成長", "中級"),
    "lạm phát": ("通貨膨脹", "高級"),
    "xuất khẩu": ("出口", "中級"),
    "nhập khẩu": ("進口", "中級"),
    "sản xuất": ("生產", "中級"),
    "tiêu dùng": ("消費", "中級"),
    "giao thông": ("交通", "初級"),
    "tai nạn": ("事故", "初級"),
    "thời tiết": ("天氣", "初級"),
    "khí hậu": ("氣候", "中級"),
    "thiên tai": ("天然災害", "中級"),
    "ô nhiễm": ("污染", "中級"),
    "bảo vệ": ("保護", "初級"),
    "năng lượng": ("能源", "中級"),
    "bệnh viện": ("醫院", "初級"),
    "bác sĩ": ("醫生", "初級"),
    "điều trị": ("治療", "中級"),
    "nghiên cứu": ("研究", "中級"),
    "khoa học": ("科學", "中級"),
    "ứng dụng": ("應用", "中級"),
    "dữ liệu": ("資料、數據", "中級"),
    "đổi mới": ("創新、革新", "中級"),
    "hợp tác": ("合作", "中級"),
    "chính sách": ("政策", "中級"),
    "pháp luật": ("法律", "中級"),
    "quy định": ("規定", "中級"),
    "thỏa thuận": ("協議", "中級"),
    "xung đột": ("衝突", "中級"),
    "trí tuệ nhân tạo": ("人工智慧", "高級"),
    "biến đổi khí hậu": ("氣候變遷", "高級"),
    "phát triển bền vững": ("永續發展", "高級"),
    "chuyển đổi số": ("數位轉型", "高級"),
    "chuỗi cung ứng": ("供應鏈", "高級"),
    "năng lượng tái tạo": ("再生能源", "高級")

})


# ============================================================
# 4. 停用詞設定
# ============================================================

EN_STOP_WORDS = set(ENGLISH_STOP_WORDS)

EN_STOP_WORDS.update({
    "said", "according", "including",
    "however", "although", "while",
    "during", "after", "before",
    "another", "because", "their"
})

VI_STOP_WORDS = {

    "và", "là", "của", "có", "được",
    "cho", "trong", "với", "từ", "đến",
    "tại", "đã", "đang", "sẽ", "thì",
    "mà", "này", "đó", "những", "các",
    "một", "hai", "ba", "rất", "nhiều",
    "không", "cũng", "như", "theo",
    "về", "khi", "nếu", "để", "do",
    "bởi", "nên", "ra", "vào", "lại",
    "trên", "dưới", "sau", "trước",
    "tôi", "bạn", "họ", "chúng",
    "ông", "bà", "anh", "chị",
    "nó", "hay", "hoặc", "nhưng",
    "vẫn", "chỉ", "còn", "hơn",
    "mỗi", "đều", "từng", "qua",
    "rằng", "việc", "sự", "năm",
    "ngày", "tháng", "giờ"

}


# ============================================================
# 5. 取得指定語言詞彙庫
# ============================================================

def get_dictionary(language):

    if language == "English":
        return ENGLISH_DICTIONARY

    if language == "Vietnamese":
        return VIETNAMESE_DICTIONARY

    return {}


# ============================================================
# 6. 取得新聞分析文字
# ============================================================

def get_article_text(article):

    title = article.get("title", "") or ""

    summary = article.get("summary", "") or ""

    content = (
        article.get("content")
        or article.get("full_content")
        or ""
    )

    # 有完整內文時優先分析內文
    body = content if content else summary

    return normalize_text(
        title + "\n" + body
    )


# ============================================================
# 7. 詞彙出現次數
# ============================================================

def count_word(text, word):

    pattern = (
        r"(?<!\w)"
        + re.escape(word)
        + r"(?!\w)"
    )

    return len(re.findall(pattern, text))


# ============================================================
# 8. 英文動態斷詞
# ============================================================

def tokenize_english(text):

    words = re.findall(
        r"[a-z]+(?:[-'][a-z]+)*",
        normalize_text(text)
    )

    return [
        word
        for word in words
        if len(word) >= 3
        and word not in EN_STOP_WORDS
    ]


# ============================================================
# 9. 越南文動態斷詞
# ============================================================

@lru_cache(maxsize=128)
def tokenize_vietnamese(text):

    text = normalize_text(text)

    if not text:
        return []

    if UNDERthesea_AVAILABLE:

        try:

            tokens = word_tokenize(text)

            words = []

            for token in tokens:

                token = normalize_text(
                    token.replace("_", " ")
                )

                if not token:
                    continue

                if token in VI_STOP_WORDS:
                    continue

                if not all(
                    part.isalpha()
                    for part in token.split()
                ):
                    continue

                if len(token) < 2:
                    continue

                words.append(token)

            return words

        except Exception:

            pass

    # 套件失敗時使用基本斷詞
    words = re.findall(
        r"[^\W\d_]+",
        text,
        flags=re.UNICODE
    )

    return [
        word
        for word in words
        if len(word) >= 2
        and word not in VI_STOP_WORDS
    ]


# ============================================================
# 10. 詞彙難度估算
# ============================================================

def estimate_word_level(word, language):

    dictionary = get_dictionary(language)

    if word in dictionary:

        return dictionary[word][1]

    if language == "English":

        if len(word) <= 5:
            return "初級"

        if len(word) <= 9:
            return "中級"

        return "高級"

    if language == "Vietnamese":

        syllable_count = len(word.split())

        if syllable_count == 1:
            return "初級"

        if syllable_count == 2:
            return "中級"

        return "高級"

    return "中級"


# ============================================================
# 11. 建立詞彙資料
# ============================================================

def create_word_data(
    word,
    language,
    frequency
):

    dictionary = get_dictionary(language)

    known = word in dictionary

    meaning = (
        dictionary[word][0]
        if known
        else ""
    )

    return {

        "word": word,

        "language": language,

        "meaning": to_traditional_chinese(meaning),

        "level": estimate_word_level(
            word,
            language
        ),

        "frequency": frequency,

        "source": (
            "基礎詞彙庫"
            if known
            else "動態詞彙擷取"
        ),

        "meaning_source": (
            "基礎詞彙庫"
            if known
            else "尚未翻譯"
        ),

        "score": 0,

        "score_details": {}

    }


# ============================================================
# 12. 擷取候選詞彙
# ============================================================

def extract_candidates(text, language):

    text = normalize_text(text)

    if not text:
        return []

    dictionary = get_dictionary(language)

    if not dictionary:
        return []

    candidates = {}

    # 第一層：已知詞彙與片語
    for word in dictionary:

        frequency = count_word(text, word)

        if frequency > 0:

            candidates[word] = create_word_data(
                word,
                language,
                frequency
            )

    # 第二層：動態詞彙辨識
    if language == "English":

        tokens = tokenize_english(text)

    else:

        tokens = tokenize_vietnamese(text)

    frequencies = Counter(tokens)

    for word, frequency in frequencies.items():

        if word in candidates:
            continue

        candidates[word] = create_word_data(
            word,
            language,
            frequency
        )

    return list(candidates.values())


def extract_english_words(text):

    return extract_candidates(
        text,
        "English"
    )


def extract_vietnamese_words(text):

    return extract_candidates(
        text,
        "Vietnamese"
    )


# ============================================================
# 13. 詞彙重要性評分
# ============================================================

def calculate_word_score(
    vocabulary,
    title,
    user_level
):

    word = vocabulary["word"]

    frequency = vocabulary["frequency"]

    word_level = vocabulary["level"]

    # 出現頻率：最高 30 分
    frequency_score = min(
        frequency * 10,
        30
    )

    # 標題相關性：最高 25 分
    title_score = (
        25
        if count_word(title, word) > 0
        else 0
    )

    # 學習程度適配：最高 25 分
    if user_level in ("不限", "全部"):

        level_score = 25

    else:

        difference = abs(
            LEVELS.get(word_level, 2)
            - LEVELS.get(user_level, 2)
        )

        level_score = {
            0: 25,
            1: 15,
            2: 5
        }.get(difference, 5)

    # 詞彙庫可信度：最高 20 分
    dictionary_score = (
        20
        if vocabulary["source"] == "基礎詞彙庫"
        else 10
    )

    total = (
        frequency_score
        + title_score
        + level_score
        + dictionary_score
    )

    vocabulary["score"] = min(
        total,
        100
    )

    vocabulary["score_details"] = {

        "出現頻率": frequency_score,

        "標題相關性": title_score,

        "程度適配": level_score,

        "詞彙庫可信度": dictionary_score

    }

    return vocabulary


# ============================================================
# 14. 單字即時翻譯查詢
# ============================================================

def lookup_word(
    word,
    language,
    enable_translation=True
):

    word = normalize_text(word)

    dictionary = get_dictionary(language)

    if not word or not dictionary:

        return {

            "success": False,

            "word": word,

            "meaning": "",

            "language": language,

            "level": "不限",

            "meaning_source": "不支援"

        }

    # 優先查詢本地詞彙庫
    if word in dictionary:

        meaning, level = dictionary[word]

        return {

            "success": True,

            "word": word,

            "meaning": meaning,

            "language": language,

            "level": level,

            "meaning_source": "基礎詞彙庫"

        }

    # 詞彙庫沒有資料時使用翻譯服務
    if enable_translation:

        try:

            result = translate_text(
                word,
                language
            )

            if result.get("success"):

                meaning = result.get(
                    "translation", ""
                )

                if meaning:

                    return {

                        "success": True,

                        "word": word,

                        "meaning": meaning,

                        "language": language,

                        "level": estimate_word_level(
                            word,
                            language
                        ),

                        "meaning_source": result.get(
                            "service",
                            "機器翻譯"
                        )

                    }

        except Exception:

            pass

    return {

        "success": False,

        "word": word,

        "meaning": "",

        "language": language,

        "level": estimate_word_level(
            word,
            language
        ),

        "meaning_source": "尚未取得釋義"

    }


# ============================================================
# 15. 取得詞彙釋義
# ============================================================

def get_word_meaning(
    vocabulary,
    language
):

    result = lookup_word(
        vocabulary["word"],
        language
    )

    vocabulary["meaning"] = result["meaning"]

    vocabulary["meaning_source"] = (
        result["meaning_source"]
    )

    vocabulary["translation_success"] = (
        result["success"]
    )

    return vocabulary


# ============================================================
# 16. TOP N 重點詞彙擷取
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

    if language not in LANGUAGE_SETTINGS:
        return []

    if not isinstance(top_n, int):
        return []

    if top_n <= 0:
        return []

    title = normalize_text(
        article.get("title", "")
    )

    text = get_article_text(article)

    if not text:
        return []

    candidates = extract_candidates(
        text,
        language
    )

    scored_words = []

    for vocabulary in candidates:

        scored = calculate_word_score(
            vocabulary,
            title,
            user_level
        )

        scored_words.append(scored)

    scored_words.sort(

        key=lambda item: (

            item["score"],

            item["frequency"],

            len(item["word"])

        ),

        reverse=True

    )

    selected_words = scored_words[:top_n]

    for vocabulary in selected_words:

        if enable_translation:

            get_word_meaning(
                vocabulary,
                language
            )

    return selected_words


# ============================================================
# 17. 顯示測試結果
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

        print("目前沒有可學習的詞彙")

        return

    for index, word in enumerate(
        vocabulary_list,
        start=1
    ):

        print("\nTOP", index)

        print("學習詞彙：", word["word"])

        print(
            "中文釋義：",
            word["meaning"] or "暫未取得"
        )

        print("詞彙難度：", word["level"])

        print("出現次數：", word["frequency"])

        print("詞彙來源：", word["source"])

        print(
            "釋義來源：",
            word["meaning_source"]
        )

        print(
            "重要性分數：",
            word["score"],
            "/ 100"
        )

        print(
            "評分明細：",
            word["score_details"]
        )

        print("-" * 60)


# ============================================================
# 18. 建立測試新聞
# ============================================================

def create_test_articles():

    return [

        {

            "title": (
                "Technology and education"
            ),

            "language": "English",

            "summary": (
                "Students are learning new skills. "
                "Artificial intelligence and "
                "technology improve education."
            ),

            "content": (
                "Technology improves education. "
                "Students use artificial intelligence "
                "to improve learning efficiency. "
                "Innovation creates opportunities "
                "for students and teachers."
            )

        },

        {

            "title": (
                "Công nghệ và giáo dục"
            ),

            "language": "Vietnamese",

            "summary": (
                "Công nghệ đang thay đổi "
                "cuộc sống của con người."
            ),

            "content": (
                "Trí tuệ nhân tạo đang phát triển. "
                "Sinh viên sử dụng công nghệ "
                "trong học tập. "
                "Giáo dục tạo ra nhiều cơ hội "
                "việc làm và phát triển kinh tế."
            )

        },

        {

            "title": (
                "Ngư dân thu hoạch tôm"
            ),

            "language": "Vietnamese",

            "summary": (
                "Ngư dân thu hoạch tôm "
                "và đánh bắt cá ngoài biển. "
                "Nhiều tàu thuyền trở về bến."
            )

        }

    ]


# ============================================================
# 19. 自動化功能測試
# ============================================================

def run_tests():

    print("=" * 60)

    print("LinguaDaily 詞彙擷取模組 V02")

    print("=" * 60)

    print(
        "英文詞彙庫：",
        len(ENGLISH_DICTIONARY),
        "筆"
    )

    print(
        "越南文詞彙庫：",
        len(VIETNAMESE_DICTIONARY),
        "筆"
    )

    print(
        "越南文進階斷詞：",
        UNDERthesea_AVAILABLE
    )

    articles = create_test_articles()

    # 測試 1：英文詞彙擷取
    english_words = extract_vocabulary(
        articles[0],
        top_n=5,
        enable_translation=False
    )

    assert len(english_words) == 5

    print("[PASS] 英文 TOP 5 詞彙擷取")

    # 測試 2：越南文詞彙擷取
    vietnamese_words = extract_vocabulary(
        articles[1],
        top_n=5,
        enable_translation=False
    )

    assert len(vietnamese_words) == 5

    print("[PASS] 越南文 TOP 5 詞彙擷取")

    # 測試 3：英文片語
    words = extract_english_words(
        "Artificial intelligence improves education."
    )

    assert any(
        word["word"] == "artificial intelligence"
        for word in words
    )

    print("[PASS] 英文片語辨識")

    # 測試 4：越南文多音節詞彙
    words = extract_vietnamese_words(
        "Trí tuệ nhân tạo và công nghệ."
    )

    assert any(
        word["word"] == "trí tuệ nhân tạo"
        for word in words
    )

    print("[PASS] 越南文多音節詞彙辨識")

    # 測試 5：越南文動態擷取
    dynamic_words = extract_vocabulary(
        articles[2],
        top_n=5,
        enable_translation=False
    )

    assert len(dynamic_words) > 0

    assert any(
        word["source"] == "動態詞彙擷取"
        for word in dynamic_words
    )

    print("[PASS] 越南文動態詞彙擷取")

    # 測試 6：英文停用詞
    assert tokenize_english(
        "the and is are"
    ) == []

    print("[PASS] 英文停用詞排除")

    # 測試 7：越南文停用詞
    assert tokenize_vietnamese(
        "và là của"
    ) == []

    print("[PASS] 越南文停用詞排除")

    # 測試 8：空白資料
    assert extract_vocabulary({

        "title": "",

        "summary": "",

        "language": "English"

    }) == []

    print("[PASS] 空白文章處理")

    # 測試 9：不支援語言
    assert extract_vocabulary({

        "title": "Test",

        "language": "Japanese"

    }) == []

    print("[PASS] 不支援語言處理")

    # 測試 10：重複排除
    for words in [
        english_words,
        vietnamese_words,
        dynamic_words
    ]:

        names = [
            word["word"]
            for word in words
        ]

        assert len(names) == len(set(names))

    print("[PASS] 重複詞彙排除")

    # 測試 11：分數範圍
    assert all(

        0 <= word["score"] <= 100

        for word in (
            english_words
            + vietnamese_words
            + dynamic_words
        )

    )

    print("[PASS] 重要性分數範圍")

    # 測試 12：排序
    for words in [
        english_words,
        vietnamese_words,
        dynamic_words
    ]:

        scores = [
            word["score"]
            for word in words
        ]

        assert scores == sorted(
            scores,
            reverse=True
        )

    print("[PASS] 重要性分數排序")

    # 測試 13：英文即時查詢
    result = lookup_word(
        "technology",
        "English",
        enable_translation=False
    )

    assert result["success"]

    assert result["meaning"] == "科技"

    print("[PASS] 英文單字查詢")

    # 測試 14：越南文即時查詢
    result = lookup_word(
        "công nghệ",
        "Vietnamese",
        enable_translation=False
    )

    assert result["success"]

    assert result["meaning"] == "科技"

    print("[PASS] 越南文詞彙查詢")

    # 測試 15：完整文章分析
    content_words = extract_vocabulary({

        "title": "",

        "summary": "",

        "content": "Technology improves education.",

        "language": "English"

    }, enable_translation=False)

    assert len(content_words) > 0

    print("[PASS] 完整文章詞彙分析")

    print("\n" + "=" * 60)

    print("基礎自動化測試：全部通過")

    print("測試項目：15 / 15")

    print("=" * 60)


# ============================================================
# 20. 實際翻譯測試
# ============================================================

def run_translation_tests():

    articles = create_test_articles()

    total_words = 0

    translated_words = 0

    for article in articles:

        words = extract_vocabulary(
            article,
            user_level="中級",
            top_n=5,
            enable_translation=True
        )

        display_vocabulary(
            article,
            words,
            "中級"
        )

        total_words += len(words)

        translated_words += sum(
            bool(word["meaning"])
            for word in words
        )

    print("\n" + "=" * 60)

    print("雙語詞彙擷取與翻譯測試統計")

    print("=" * 60)

    print("測試文章：", len(articles), "篇")

    print("擷取詞彙：", total_words, "筆")

    print("成功取得釋義：", translated_words, "筆")

    print(
        "尚未取得釋義：",
        total_words - translated_words,
        "筆"
    )

    if total_words:

        rate = (
            translated_words
            / total_words
            * 100
        )

        print(
            "釋義取得率：",
            round(rate, 1),
            "%"
        )

    print("=" * 60)


# ============================================================
# 21. 主程式
# ============================================================

if __name__ == "__main__":

    run_tests()

    run_translation_tests()
