import json
import re
from pathlib import Path


# ==========================================
# LinguaDaily 新聞閱讀難度分析系統 V01
# ==========================================

# 設定新聞資料位置
BASE_DIR = Path(__file__).resolve().parent
NEWS_FILE = BASE_DIR / "data" / "news.json"


# 越南文較複雜詞組字典
VI_COMPLEX_WORDS = [
    "chính phủ",
    "quốc tế",
    "kinh tế",
    "tài chính",
    "công nghệ",
    "trí tuệ nhân tạo",
    "phát triển",
    "đầu tư",
    "chiến lược",
    "chính sách",
    "quy định",
    "thị trường",
    "tiêu chuẩn",
    "vận hành",
    "quản lý",
    "nghiên cứu",
    "môi trường",
    "biến đổi khí hậu",
    "an ninh",
    "ngân sách",
    "lực lượng",
    "hợp tác",
    "suy gan",
    "chỉnh sửa gen",
    "tuần hoàn"
]


# ==========================================
# 讀取 JSON 新聞資料
# ==========================================

def load_news():

    if not NEWS_FILE.exists():
        print("找不到新聞資料檔案！")
        return []

    try:
        with open(NEWS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data.get("articles", [])

    except (OSError, json.JSONDecodeError) as error:
        print("新聞資料讀取失敗：", error)
        return []


# ==========================================
# 判斷閱讀程度
# ==========================================

def get_level(score):

    if score < 35:
        return "初級"

    elif score < 65:
        return "中級"

    else:
        return "高級"


# ==========================================
# 英文閱讀難度分析
# ==========================================

def analyze_english(title, summary):

    # 合併標題與摘要
    text = title + ". " + summary

    # 擷取英文單字
    words = re.findall(r"[A-Za-z]+", text)

    # 計算單字數量
    word_count = len(words)

    # 計算句子數量
    sentences = [
        sentence for sentence in re.split(r"[.!?]+", text)
        if sentence.strip()
    ]

    sentence_count = max(len(sentences), 1)

    # 計算平均句子長度
    avg_sentence_length = word_count / sentence_count

    # 將長度達 8 個字母的單字視為較長單字
    complex_words = [
        word for word in words
        if len(word) >= 8
    ]

    complex_count = len(complex_words)

    # 計算複雜詞彙比例
    complex_ratio = (
        complex_count / word_count
        if word_count > 0 else 0
    )

    # 計算平均單字長度
    avg_word_length = (
        sum(len(word) for word in words) / word_count
        if word_count > 0 else 0
    )

    # 加權式難度評分
    length_score = min(word_count / 100 * 20, 20)

    sentence_score = min(
        avg_sentence_length / 25 * 30, 30
    )

    vocabulary_score = min(
        complex_ratio * 100, 35
    )

    word_score = min(
        avg_word_length / 8 * 15, 15
    )

    score = round(
        length_score
        + sentence_score
        + vocabulary_score
        + word_score
    )

    return {
        "word_count": word_count,
        "sentence_count": sentence_count,
        "avg_sentence_length": round(avg_sentence_length, 2),
        "complex_count": complex_count,
        "complex_ratio": round(complex_ratio * 100, 2),
        "complex_words": list(dict.fromkeys(complex_words)),
        "difficulty_score": score,
        "difficulty_level": get_level(score),
        "analysis_unit": "單字"
    }


# ==========================================
# 越南文閱讀難度分析
# ==========================================

def analyze_vietnamese(title, summary):

    text = title + ". " + summary

    # 擷取越南文文字單位
    # 注意：空格分隔的單位不一定是完整詞彙
    words = re.findall(r"[^\W\d_]+", text, re.UNICODE)

    word_count = len(words)

    # 計算句子數量
    sentences = [
        sentence for sentence in re.split(r"[.!?]+", text)
        if sentence.strip()
    ]

    sentence_count = max(len(sentences), 1)

    avg_sentence_length = word_count / sentence_count

    # 將文字轉為小寫
    lower_text = " ".join(text.lower().split())

    # 搜尋較複雜的越南文詞組
    complex_words = []
    complex_count = 0

    for word in VI_COMPLEX_WORDS:

        pattern = r"(?<!\w)" + re.escape(word) + r"(?!\w)"
        matches = re.findall(pattern, lower_text)

        if matches:
            complex_words.append(word)
            complex_count += len(matches)

    # 詞組命中次數相對於文字單位數量
    complex_ratio = (
        complex_count / word_count
        if word_count > 0 else 0
    )

    # 越南文專用難度評分
    length_score = min(
        word_count / 150 * 25, 25
    )

    sentence_score = min(
        avg_sentence_length / 35 * 35, 35
    )

    vocabulary_score = min(
        complex_ratio * 400, 40
    )

    score = round(
        length_score
        + sentence_score
        + vocabulary_score
    )

    return {
        "word_count": word_count,
        "sentence_count": sentence_count,
        "avg_sentence_length": round(avg_sentence_length, 2),
        "complex_count": complex_count,
        "complex_ratio": round(complex_ratio * 100, 2),
        "complex_words": complex_words,
        "difficulty_score": score,
        "difficulty_level": get_level(score),
        "analysis_unit": "文字單位"
    }


# ==========================================
# 根據新聞語言選擇分析方式
# ==========================================

def analyze_difficulty(article):

    title = article.get("title", "")
    summary = article.get("summary", "")
    language = article.get("language", "")

    if not (title.strip() or summary.strip()):
        return None

    if language == "English":
        return analyze_english(title, summary)

    elif language == "Vietnamese":
        return analyze_vietnamese(title, summary)

    else:
        return None


# ==========================================
# 主程式：閱讀難度分析測試
# ==========================================

def main():

    print("=" * 60)
    print("LinguaDaily 新聞閱讀難度分析系統 V01")
    print("雙語加權式閱讀難度評分演算法")
    print("=" * 60)

    articles = load_news()

    if not articles:
        print("目前沒有可分析的新聞資料。")
        return

    print(f"取得新聞資料：{len(articles)} 篇")

    statistics = {
        "初級": 0,
        "中級": 0,
        "高級": 0
    }

    scores = []

    for index, article in enumerate(articles, start=1):

        result = analyze_difficulty(article)

        if result is None:
            continue

        level = result["difficulty_level"]
        score = result["difficulty_score"]

        statistics[level] += 1
        scores.append(score)

        print()
        print("=" * 60)
        print(f"第 {index} 篇新聞")
        print("=" * 60)

        print("新聞標題：", article.get("title"))
        print("新聞來源：", article.get("source"))
        print("文章語言：", article.get("language"))

        print(
            result["analysis_unit"] + "數量：",
            result["word_count"]
        )

        print("句子數量：", result["sentence_count"])

        print(
            "平均句子長度：",
            result["avg_sentence_length"]
        )

        print("複雜詞彙命中數：", result["complex_count"])

        print(
            "複雜詞彙指標：",
            str(result["complex_ratio"]) + "%"
        )

        print("閱讀難度分數：", score, "/ 100")
        print("閱讀程度：", level)

        print(
            "難度分析依據：",
            "、".join(result["complex_words"])
            if result["complex_words"]
            else "未偵測到指定的複雜詞彙"
        )

    print()
    print("=" * 60)
    print("新聞閱讀難度統計")
    print("=" * 60)

    for level, count in statistics.items():
        print(f"{level}：{count} 篇")

    print()
    print("=" * 60)
    print("閱讀難度演算法統計")
    print("=" * 60)

    print("新聞總數：", len(articles), "篇")
    print("成功分析：", len(scores), "篇")

    if scores:
        print(
            "平均閱讀難度：",
            round(sum(scores) / len(scores), 2)
        )

        print("最高難度分數：", max(scores))
        print("最低難度分數：", min(scores))

    print()
    print("=" * 60)
    print("新聞閱讀難度分析測試結束")
    print("=" * 60)


if __name__ == "__main__":
    main()