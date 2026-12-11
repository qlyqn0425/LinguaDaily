
import re
from news_storage import load_news


# ==========================================
# 1. 新聞分類權重設定
# ==========================================

TITLE_WEIGHT = 3
SUMMARY_WEIGHT = 1


# ==========================================
# 2. 擴充雙語新聞分類關鍵字資料庫
# ==========================================

TOPIC_KEYWORDS = {

    "國際時事": [

        # 英文關鍵字
        "government", "president", "minister",
        "election", "war", "military",
        "politics", "political", "diplomacy",
        "senate", "international", "conflict",
        "navy", "naval", "attack", "attacks",
        "strike", "strikes", "missile",
        "missiles", "defence", "defense",
        "security", "parliament", "policy",
        "climate target", "climate policy",
        "house of commons", "sanctions",
        "ceasefire", "peace talks",

        # 越南文關鍵字
        "chính phủ", "tổng thống", "thủ tướng",
        "chiến tranh", "quân sự", "chính trị",
        "bầu cử", "ngoại giao", "quốc hội",
        "an ninh", "cảnh sát", "xung đột",
        "tấn công", "tên lửa", "quân đội",
        "hải quân", "chính sách", "hoàng gia",
        "ngừng bắn", "hòa bình"
    ],

    "生活文化": [

        # 英文關鍵字
        "life", "food", "health", "family",
        "culture", "education", "music",
        "festival", "art", "school",
        "sport", "sports", "lifestyle",
        "hospital", "medical", "medicine",
        "wedding", "marriage", "restaurant",
        "cooking", "community", "children",
        "patient", "patients", "tradition",
        "mental health", "daily life",
        "charity", "volunteer", "rescue",

        # 越南文關鍵字
        "cuộc sống", "ẩm thực", "sức khỏe",
        "gia đình", "văn hóa", "giáo dục",
        "âm nhạc", "lễ hội", "nghệ thuật",
        "bệnh viện", "thể thao", "đám cưới",
        "hôn nhân", "trẻ em", "phụ nữ",
        "người già", "bệnh nhân", "chăm sóc",
        "cứu mạng", "liệt giường", "xe lăn",
        "tình nguyện", "từ thiện",
        "truyền thống", "món ăn", "nấu ăn"
    ],

    "科技新知": [

        # 英文關鍵字
        "technology", "ai",
        "artificial intelligence",
        "robot", "robots", "robotics",
        "chip", "chips", "software",
        "computer", "digital", "science",
        "innovation", "nvidia", "internet",
        "smartphone", "electric vehicle",
        "electric car", "battery",
        "research", "researchers",
        "engineering", "automation",
        "spacecraft", "satellite",

        # 越南文關鍵字
        "công nghệ", "trí tuệ nhân tạo",
        "máy tính", "khoa học", "kỹ thuật",
        "đổi mới", "phần mềm", "robot",
        "điện thoại", "xe điện", "ô tô điện",
        "ôtô điện", "pin", "nghiên cứu",
        "tự động hóa", "vệ tinh",
        "chuyển đổi số", "dữ liệu"
    ],

    "時尚設計": [

        # 英文關鍵字
        "fashion", "clothing", "designer",
        "designers", "textile", "textiles",
        "apparel", "runway", "couture",
        "garment", "garments", "luxury",
        "fashion week", "fashion show",
        "outfit", "outfits", "accessories",
        "handbag", "handbags", "jewelry",
        "jewellery", "sustainable fashion",
        "fashion collection", "fashion brand",

        # 越南文關鍵字
        "thời trang", "thiết kế", "quần áo",
        "dệt may", "nhà thiết kế",
        "trang phục", "xa xỉ", "sàn diễn",
        "bộ sưu tập", "túi xách",
        "phụ kiện", "trang sức",
        "áo dài", "thời trang bền vững"
    ],

    "旅遊探索": [

        # 英文關鍵字
        "travel", "tourism", "tourist",
        "tourists", "hotel", "hotels",
        "airport", "flight", "flights",
        "vacation", "destination", "resort",
        "resorts", "sightseeing",
        "attraction", "attractions",
        "accommodation", "hospitality",
        "tourist destination",

        # 越南文關鍵字
        "du lịch", "khách sạn", "sân bay",
        "chuyến bay", "điểm đến",
        "nghỉ dưỡng", "du khách",
        "tham quan", "kỳ nghỉ",
        "lưu trú", "khu nghỉ dưỡng",
        "danh lam thắng cảnh"
    ],

    "商業經濟": [

        # 英文關鍵字
        "business", "economy", "economic",
        "market", "finance", "investment",
        "company", "companies", "trade",
        "stock", "stocks", "billionaire",
        "billionaires", "bank", "banking",
        "wealth", "industry", "inflation",
        "revenue", "profit", "profits",
        "employment", "unemployment",
        "interest rate", "real estate",
        "consumer", "consumers", "sales",

        # 越南文關鍵字
        "kinh tế", "kinh doanh", "tài chính",
        "thị trường", "đầu tư", "doanh nghiệp",
        "ngân hàng", "thương mại",
        "công ty", "tỷ phú", "doanh thu",
        "lợi nhuận", "lạm phát",
        "chứng khoán", "bất động sản",
        "lãi suất", "việc làm", "tiêu dùng",
        "xuất khẩu", "nhập khẩu"
    ]
}


# ==========================================
# 3. 建立關鍵字比對函式
# ==========================================

def match_keyword(keyword, text):

    pattern = r"\b" + re.escape(keyword) + r"\b"

    return bool(re.search(pattern, text))


# ==========================================
# 4. 加權式新聞分類函式
# ==========================================

def analyze_news(article):

    title = (article.get("title", "") or "").lower()
    summary = (article.get("summary", "") or "").lower()

    scores = {}
    matched_keywords = {}

    for topic, keywords in TOPIC_KEYWORDS.items():

        score = 0
        matches = []

        for keyword in keywords:

            # 標題符合關鍵字：加 3 分
            if match_keyword(keyword, title):

                score += TITLE_WEIGHT

                matches.append(
                    f"{keyword}（標題）"
                )

            # 摘要符合關鍵字：加 1 分
            if match_keyword(keyword, summary):

                score += SUMMARY_WEIGHT

                matches.append(
                    f"{keyword}（摘要）"
                )

        scores[topic] = score
        matched_keywords[topic] = matches

    # 找出分數最高的主題
    best_topic = max(scores, key=scores.get)

    best_score = scores[best_topic]

    # 沒有符合任何關鍵字
    if best_score == 0:

        return {
            "topic": "其他",
            "score": 0,
            "keywords": [],
            "all_scores": scores
        }

    # 回傳分類結果
    return {
        "topic": best_topic,
        "score": best_score,
        "keywords": matched_keywords[best_topic],
        "all_scores": scores
    }


# ==========================================
# 5. 保留原本的分類函式
# ==========================================

def classify_news(article):

    result = analyze_news(article)

    return result["topic"]


# ==========================================
# 6. 批次分類新聞
# ==========================================

def classify_articles(articles):

    classified_articles = []

    for article in articles:

        new_article = article.copy()

        result = analyze_news(article)

        new_article["topic"] = result["topic"]

        new_article["topic_score"] = result["score"]

        new_article["matched_keywords"] = result["keywords"]

        classified_articles.append(new_article)

    return classified_articles


# ==========================================
# 7. 測試新聞分類功能
# ==========================================

if __name__ == "__main__":

    print("=" * 60)
    print("LinguaDaily 新聞主題自動分類系統 V02")
    print("加權式關鍵字分類演算法")
    print("=" * 60)

    news_data = load_news()

    if news_data is None:

        print("找不到新聞資料")
        print("請先執行 news_storage.py")

    else:

        articles = news_data["articles"]

        classified_articles = classify_articles(articles)

        total = len(classified_articles)

        print(f"成功處理新聞：{total} 篇")

        topic_counts = {
            topic: 0 for topic in TOPIC_KEYWORDS
        }

        topic_counts["其他"] = 0

        # 顯示每篇新聞的分類結果
        for i, article in enumerate(
            classified_articles, start=1
        ):

            print("\n" + "=" * 60)
            print(f"第 {i} 篇新聞")
            print("=" * 60)

            print("新聞標題：", article["title"])
            print("新聞來源：", article["source"])
            print("文章語言：", article["language"])
            print("自動分類：", article["topic"])
            print("分類分數：", article["topic_score"])

            keywords = article["matched_keywords"]

            if keywords:

                print("分類依據：", "、".join(keywords))

            else:

                print("分類依據：無符合關鍵字")

            topic = article["topic"]

            topic_counts[topic] += 1

        # 顯示分類統計
        print("\n" + "=" * 60)
        print("新聞主題分類統計")
        print("=" * 60)

        for topic, count in topic_counts.items():

            print(f"{topic}：{count} 篇")

        # 計算指定主題涵蓋率
        other_count = topic_counts["其他"]

        classified_count = total - other_count

        if total > 0:

            coverage = classified_count / total * 100

        else:

            coverage = 0

        print("\n" + "=" * 60)
        print("分類演算法效能統計")
        print("=" * 60)

        print(f"新聞總數：{total} 篇")
        print(f"歸入指定主題：{classified_count} 篇")
        print(f"歸入其他：{other_count} 篇")
        print(f"主題分類涵蓋率：{coverage:.1f}%")

    print("\n" + "=" * 60)
    print("新聞分類 V02 測試結束")
    print("=" * 60)
