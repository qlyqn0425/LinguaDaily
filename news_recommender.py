
# ============================================================
# LinguaDaily 個人化新聞推薦系統 V01
# Personalised News Recommendation System
# ============================================================

from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime


# ============================================================
# 1. 推薦演算法權重設定
# ============================================================

WEIGHTS = {
    "difficulty": 40,
    "topic": 35,
    "recency": 15,
    "confidence": 10
}

LEVELS = {
    "初級": 1,
    "中級": 2,
    "高級": 3
}


# ============================================================
# 2. 閱讀程度符合度
# ============================================================

def calculate_difficulty_score(user_level, news_level):

    if user_level == "不限":
        return 40

    if user_level not in LEVELS or news_level not in LEVELS:
        return 0

    difference = abs(
        LEVELS[user_level] - LEVELS[news_level]
    )

    if difference == 0:
        return 40

    elif difference == 1:
        return 20

    else:
        return 0


# ============================================================
# 3. 主題偏好符合度
# ============================================================

def calculate_topic_score(user_topic, news_topic):

    if user_topic == "不限":
        return 35

    if user_topic == news_topic:
        return 35

    return 0


# ============================================================
# 4. 新聞時效性分析
# ============================================================

def calculate_recency_score(published):

    if not published:
        return 0

    try:

        if isinstance(published, datetime):
            published_date = published

        else:
            try:
                published_date = parsedate_to_datetime(published)

            except (ValueError, TypeError):
                published_date = datetime.fromisoformat(
                    published.replace("Z", "+00:00")
                )

        if published_date.tzinfo is None:
            published_date = published_date.replace(
                tzinfo=timezone.utc
            )

        now = datetime.now(timezone.utc)

        hours = (
            now - published_date
        ).total_seconds() / 3600

        if hours < 0:
            return 0

        elif hours <= 24:
            return 15

        elif hours <= 48:
            return 12

        elif hours <= 72:
            return 9

        elif hours <= 168:
            return 5

        else:
            return 2

    except (ValueError, TypeError, AttributeError, OverflowError):
        return 0


# ============================================================
# 5. 分類信心程度
# ============================================================

def calculate_confidence_score(confidence):

    # 本模組規定 confidence 使用 0～100 分

    try:
        confidence = float(confidence)

        if not 0 <= confidence <= 100:
            return 0

        return round(
            confidence / 100 * WEIGHTS["confidence"],
            2
        )

    except (ValueError, TypeError):
        return 0


# ============================================================
# 6. 產生推薦理由
# ============================================================

def generate_reasons(news, user_level, user_topic, scores):

    reasons = []

    reasons.append("符合所選學習語言")

    if user_level == "不限":

        reasons.append("未限制閱讀程度")

    elif scores["difficulty"] == 40:

        reasons.append("符合目前閱讀程度")

    elif scores["difficulty"] == 20:

        reasons.append("與目前閱讀程度相近")

    else:

        reasons.append("與目前閱讀程度有較大差距")

    if user_topic == "不限":

        reasons.append("未限制新聞主題")

    elif scores["topic"] == 35:

        reasons.append("符合個人主題偏好")

    else:

        reasons.append("提供不同主題的閱讀探索")

    if scores["recency"] == 15:

        reasons.append("24 小時內發布的最新新聞")

    elif scores["recency"] >= 9:

        reasons.append("近期發布的新聞")

    if scores["confidence"] >= 8:

        reasons.append("主題分類具有較高信心程度")

    return reasons


# ============================================================
# 7. 計算單篇新聞推薦分數
# ============================================================

def calculate_recommendation(
    news,
    user_language,
    user_level,
    user_topic
):

    # 語言為必要條件

    if news.get("language") != user_language:
        return None

    difficulty_score = calculate_difficulty_score(
        user_level,
        news.get("difficulty_level", "")
    )

    topic_score = calculate_topic_score(
        user_topic,
        news.get("category", "")
    )

    recency_score = calculate_recency_score(
        news.get("published", "")
    )

    confidence_score = calculate_confidence_score(
        news.get("classification_confidence", 0)
    )

    scores = {
        "difficulty": difficulty_score,
        "topic": topic_score,
        "recency": recency_score,
        "confidence": confidence_score
    }

    total_score = round(sum(scores.values()), 2)

    result = news.copy()

    result["recommendation_score"] = total_score

    result["recommendation_details"] = scores

    result["recommendation_reasons"] = generate_reasons(
        news,
        user_level,
        user_topic,
        scores
    )

    return result


# ============================================================
# 8. 新聞推薦排序
# ============================================================

def recommend_news(
    news_list,
    user_language,
    user_level,
    user_topic,
    top_n=3
):

    recommendations = []

    for news in news_list:

        result = calculate_recommendation(
            news,
            user_language,
            user_level,
            user_topic
        )

        if result is not None:

            recommendations.append(result)

    recommendations.sort(
        key=lambda item: item["recommendation_score"],
        reverse=True
    )

    return recommendations[:max(0, top_n)]


# ============================================================
# 9. 顯示推薦結果
# ============================================================

def display_recommendations(recommendations):

    if not recommendations:

        print("目前沒有符合語言需求的新聞。")
        return

    for index, news in enumerate(recommendations, start=1):

        print("\n" + "=" * 60)

        print(f"TOP {index} 推薦新聞")

        print("=" * 60)

        print("新聞標題：", news.get("title", ""))

        print("新聞來源：", news.get("source", ""))

        print("文章語言：", news.get("language", ""))

        print("新聞主題：", news.get("category", ""))

        print("閱讀程度：", news.get("difficulty_level", ""))

        print(
            "推薦分數：",
            news["recommendation_score"],
            "/ 100"
        )

        print("\n【推薦分數分析】")

        details = news["recommendation_details"]

        print("閱讀程度符合度：", details["difficulty"], "/ 40")

        print("主題偏好符合度：", details["topic"], "/ 35")

        print("新聞時效性：", details["recency"], "/ 15")

        print("分類信心程度：", details["confidence"], "/ 10")

        print("\n【推薦理由】")

        for reason in news["recommendation_reasons"]:

            print("－", reason)


# ============================================================
# 10. 建立雙語測試資料
# ============================================================

def create_test_news():

    now = datetime.now(timezone.utc)

    return [

        {
            "title": "New AI tools for students",
            "source": "Test Data",
            "language": "English",
            "category": "科技新知",
            "difficulty_level": "初級",
            "classification_confidence": 90,
            "published": (
                now - timedelta(hours=3)
            ).isoformat()
        },

        {
            "title": "Global fashion market trends",
            "source": "Test Data",
            "language": "English",
            "category": "商業經濟",
            "difficulty_level": "中級",
            "classification_confidence": 85,
            "published": (
                now - timedelta(hours=12)
            ).isoformat()
        },

        {
            "title": "Technology and international trade",
            "source": "Test Data",
            "language": "English",
            "category": "科技新知",
            "difficulty_level": "高級",
            "classification_confidence": 95,
            "published": (
                now - timedelta(hours=36)
            ).isoformat()
        },

        {
            "title": "Văn hóa cà phê Việt Nam",
            "source": "Test Data",
            "language": "Vietnamese",
            "category": "生活文化",
            "difficulty_level": "初級",
            "classification_confidence": 95,
            "published": (
                now - timedelta(hours=5)
            ).isoformat()
        },

        {
            "title": "Du lịch tại Hà Nội",
            "source": "Test Data",
            "language": "Vietnamese",
            "category": "旅遊探索",
            "difficulty_level": "初級",
            "classification_confidence": 90,
            "published": (
                now - timedelta(hours=20)
            ).isoformat()
        },

        {
            "title": "Phát triển kinh tế Việt Nam",
            "source": "Test Data",
            "language": "Vietnamese",
            "category": "商業經濟",
            "difficulty_level": "高級",
            "classification_confidence": 88,
            "published": (
                now - timedelta(hours=60)
            ).isoformat()
        }

    ]


# ============================================================
# 11. 主程式測試
# ============================================================

if __name__ == "__main__":

    print("=" * 60)

    print("LinguaDaily 個人化新聞推薦系統 V01")

    print("雙語加權式新聞推薦演算法")

    print("=" * 60)

    news_list = create_test_news()

    print("測試新聞總數：", len(news_list), "篇")

    # 英文推薦測試

    print("\n【測試一：英文新聞推薦】")

    print("學習語言：English")

    print("閱讀程度：初級")

    print("主題偏好：科技新知")

    english_results = recommend_news(
        news_list,
        "English",
        "初級",
        "科技新知"
    )

    display_recommendations(english_results)

    # 越南文推薦測試

    print("\n【測試二：越南文新聞推薦】")

    print("學習語言：Vietnamese")

    print("閱讀程度：初級")

    print("主題偏好：生活文化")

    vietnamese_results = recommend_news(
        news_list,
        "Vietnamese",
        "初級",
        "生活文化"
    )

    display_recommendations(vietnamese_results)

    # 自動驗證

    assert len(english_results) == 3

    assert len(vietnamese_results) == 3

    assert all(
        item["language"] == "English"
        for item in english_results
    )

    assert all(
        item["language"] == "Vietnamese"
        for item in vietnamese_results
    )

    assert english_results[0]["recommendation_score"] == 99

    assert vietnamese_results[0]["recommendation_score"] == 99.5

    assert all(
        0 <= item["recommendation_score"] <= 100
        for item in english_results + vietnamese_results
    )

    assert recommend_news(
        news_list, "Japanese", "初級", "不限"
    ) == []

    # 測試統計

    print("\n" + "=" * 60)

    print("新聞推薦演算法測試統計")

    print("=" * 60)

    print("測試新聞總數：", len(news_list), "篇")

    print("英文推薦數量：", len(english_results), "篇")

    print("越南文推薦數量：", len(vietnamese_results), "篇")

    print(
        "英文最高推薦分數：",
        english_results[0]["recommendation_score"]
    )

    print(
        "越南文最高推薦分數：",
        vietnamese_results[0]["recommendation_score"]
    )

    print("自動驗證：全部通過")

    print("\n個人化新聞推薦系統測試結束")

    print("=" * 60)
