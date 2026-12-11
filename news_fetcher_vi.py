
# ==========================================
# LinguaDaily
# 越南文新聞擷取模組 V02
# STEP 32.2 - Stability Optimization
# ==========================================

import feedparser
import requests
import re
import html
import sys


RSS_URL = "https://vnexpress.net/rss/tin-moi-nhat.rss"

REQUEST_TIMEOUT = 20


def clean_text(text):
    """安全清理 HTML 標籤及空白。"""

    if not isinstance(text, str):
        return ""

    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)

    return " ".join(text.split())


def fetch_vietnamese_news(limit=5):

    news_list = []

    if not isinstance(limit, int) or limit <= 0:
        return news_list

    try:

        response = requests.get(
            RSS_URL,
            timeout=REQUEST_TIMEOUT,
            headers={
                "User-Agent": "Mozilla/5.0"
            }
        )

        response.raise_for_status()

        feed = feedparser.parse(response.content)

        entries = feed.get("entries") or []

        if not entries:
            print("目前無法取得越南文新聞資料。")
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
                    "source": "VnExpress",
                    "published": (
                        published or "未提供日期"
                    ),
                    "summary": (
                        summary or "未提供摘要"
                    ),
                    "url": url,
                    "language": "Vietnamese"
                }

                news_list.append(news)

            except Exception as error:

                print(
                    "略過異常越南文新聞項目：",
                    error
                )

    except requests.Timeout:

        print("越南文新聞來源連線逾時。")

    except requests.RequestException as error:

        print(
            "越南文新聞來源連線失敗：",
            error
        )

    except Exception as error:

        print(
            "越南文新聞資料解析失敗：",
            error
        )

    return news_list


if __name__ == "__main__":

    # 僅在直接執行測試程式時設定 UTF-8
    try:
        sys.stdout.reconfigure(
            encoding="utf-8"
        )
    except (AttributeError, OSError, ValueError):
        pass

    print("=" * 60)
    print("LinguaDaily 越南文新聞擷取系統 V02")
    print("=" * 60)

    articles = fetch_vietnamese_news(5)

    print(
        f"成功取得 {len(articles)} 篇越南文文章"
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

    print("\n越南文新聞擷取測試結束")
