
# ==========================================
# LinguaDaily
# 英文新聞擷取模組 V02
# STEP 32.2 - Stability Optimization
# ==========================================

import feedparser
import requests
import re
import html


RSS_URL = "https://feeds.bbci.co.uk/news/world/rss.xml"

REQUEST_TIMEOUT = 20


def clean_text(text):
    """安全清理 HTML 標籤及空白。"""

    if not isinstance(text, str):
        return ""

    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)

    return " ".join(text.split())


def fetch_english_news(limit=5):

    news_list = []

    if not isinstance(limit, int) or limit <= 0:
        return news_list

    try:

        response = requests.get(
            RSS_URL,
            timeout=REQUEST_TIMEOUT,
            headers={
                "User-Agent":
                    "LinguaDaily-StudentProject/1.0"
            }
        )

        response.raise_for_status()

        feed = feedparser.parse(response.content)

        entries = feed.get("entries") or []

        if not entries:
            print("目前無法取得英文新聞資料。")
            return news_list

        for entry in entries:

            if len(news_list) >= limit:
                break

            try:

                title = clean_text(
                    entry.get("title")
                )

                summary = clean_text(
                    entry.get("summary")
                )

                published = clean_text(
                    entry.get("published")
                )

                url = entry.get("link")

                if not isinstance(url, str):
                    url = ""

                url = url.strip()

                # 略過完全沒有閱讀內容的項目
                if not title and not summary:
                    continue

                news = {
                    "title": title or "無標題",
                    "source": "BBC News",
                    "published": (
                        published or "未提供日期"
                    ),
                    "summary": (
                        summary or "未提供摘要"
                    ),
                    "url": url,
                    "language": "English"
                }

                news_list.append(news)

            except Exception as error:

                print(
                    "略過異常英文新聞項目：",
                    error
                )

    except requests.Timeout:

        print("英文新聞來源連線逾時。")

    except requests.RequestException as error:

        print(
            "英文新聞來源連線失敗：",
            error
        )

    except Exception as error:

        print(
            "英文新聞資料解析失敗：",
            error
        )

    return news_list


if __name__ == "__main__":

    print("=" * 60)
    print("LinguaDaily 英文新聞擷取系統 V02")
    print("=" * 60)

    articles = fetch_english_news(5)

    print(
        f"成功取得 {len(articles)} 篇英文文章"
    )

    for i, article in enumerate(
        articles, start=1
    ):

        print("\n" + "=" * 60)
        print(f"第 {i} 篇新聞")
        print("=" * 60)

        print("新聞標題：", article["title"])
        print("新聞來源：", article["source"])
        print("發布日期：", article["published"])
        print("新聞摘要：", article["summary"][:300])
        print("原文網址：", article["url"])
        print("文章語言：", article["language"])

    print("\n新聞擷取測試結束")
