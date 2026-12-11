
# 1. 匯入之前完成的新聞擷取函式
from news_fetcher import fetch_english_news
from news_fetcher_vi import fetch_vietnamese_news


# 2. 建立統一的新聞管理函式
def get_news(language, limit=5):

    if language == "English":
        return fetch_english_news(limit)

    elif language == "Vietnamese":
        return fetch_vietnamese_news(limit)

    elif language == "All":
        english_news = fetch_english_news(limit)
        vietnamese_news = fetch_vietnamese_news(limit)

        return english_news + vietnamese_news

    else:
        print("不支援此語言")
        return []


# 3. 建立新聞顯示函式
def display_news(articles):

    print(f"\n成功取得 {len(articles)} 篇新聞")

    for i, article in enumerate(articles, start=1):

        print("\n" + "=" * 60)
        print(f"第 {i} 篇新聞")
        print("=" * 60)

        print("新聞標題：", article["title"])
        print("新聞來源：", article["source"])
        print("發布日期：", article["published"])
        print("新聞摘要：", article["summary"][:300])
        print("原文網址：", article["url"])
        print("文章語言：", article["language"])


# 4. 建立互動式選單
if __name__ == "__main__":

    while True:

        print("\n" + "=" * 60)
        print("LinguaDaily 雙語新聞管理系統")
        print("=" * 60)

        print("1. 英文新聞 English")
        print("2. 越南文新聞 Tiếng Việt")
        print("3. 全部新聞 All")
        print("0. 結束程式")

        choice = input("請選擇新聞語言：")

        if choice == "1":
            articles = get_news("English", 5)

        elif choice == "2":
            articles = get_news("Vietnamese", 5)

        elif choice == "3":
            articles = get_news("All", 5)

        elif choice == "0":
            print("感謝使用 LinguaDaily！")
            break

        else:
            print("輸入錯誤，請重新選擇。")
            continue

        display_news(articles)

        input("\n按下 Enter 返回主選單...")
