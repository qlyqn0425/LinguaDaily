
from time_utils import taipei_now, taipei_today


import json
from pathlib import Path
from datetime import datetime
from news_manager import get_news
from json_utils import atomic_write_json

from cloud_config import (
    get_session_news_path,
    get_news_read_path
)


# 1. 設定資料儲存位置
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
NEWS_FILE = DATA_DIR / "news.json"


# 2. 建立新聞儲存函式

def save_news(articles, file_path=None):

    if not articles:

        print("沒有新聞資料，取消儲存。")

        return False

    news_data = {
        "last_updated": taipei_now().isoformat(
            timespec="seconds"
        ),
        "total_articles": len(articles),
        "articles": articles
    }

    path = (
        Path(file_path)
        if file_path is not None
        else get_session_news_path()
    )

    try:

        atomic_write_json(
            path,
            news_data
        )

    except (OSError, TypeError, ValueError) as error:

        print(f"新聞資料儲存失敗：{error}")

        return False

    print("新聞資料儲存成功！")
    print("儲存篇數：", len(articles))

    return True



# 3. 建立新聞讀取函式
def load_news(file_path=None):

    path = (
        Path(file_path)
        if file_path is not None
        else get_news_read_path()
    )

    if not path.is_file():

        return None

    try:

        with open(
            path,
            "r",
            encoding="utf-8"
        ) as file:

            news_data = json.load(file)

        if (
            isinstance(news_data, dict)
            and isinstance(
                news_data.get("articles"),
                list
            )
        ):

            return news_data

    except (OSError, ValueError) as error:

        print(f"新聞資料讀取失敗：{error}")

    return None


# 4. 測試新聞儲存及讀取功能

if __name__ == "__main__":

    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as folder:

        test_path = Path(folder) / "news.json"

        articles = [
            {
                "title": "Cloud Test",
                "language": "English"
            }
        ]

        assert save_news(
            articles,
            file_path=test_path
        )

        result = load_news(
            file_path=test_path
        )

        assert result["total_articles"] == 1

        assert result["articles"] == articles

        assert not save_news(
            [],
            file_path=test_path
        )

        assert load_news(
            file_path=test_path
        ) == result

        print("[PASS] News storage test")
