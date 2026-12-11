
from time_utils import taipei_now, taipei_today


# ==========================================
# LinguaDaily
# 新聞完整內文擷取模組 V01
# news_content.py
# ==========================================

import json
import hashlib
import re
from pathlib import Path
from datetime import datetime
from urllib.parse import urlparse

import requests
import trafilatura

from json_utils import atomic_write_json
from cloud_config import get_article_cache_path


# ==========================================
# 1. 基本設定
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"

CACHE_FILE = DATA_DIR / "article_cache.json"

# 快取目錄由動態路徑及安全寫入工具管理

SUPPORTED_DOMAINS = (
    "bbc.com",
    "bbc.co.uk",
    "vnexpress.net"
)

REQUEST_TIMEOUT = 20

CACHE_VERSION = 1


# ==========================================
# 2. 檢查新聞網址
# ==========================================

def is_supported_url(url):

    try:

        parsed = urlparse(url)

        hostname = parsed.hostname or ""

        if parsed.scheme not in ("http", "https"):
            return False

        return any(
            hostname == domain
            or hostname.endswith("." + domain)
            for domain in SUPPORTED_DOMAINS
        )

    except Exception:

        return False


# ==========================================
# 3. 建立文章識別碼
# ==========================================

def create_article_id(url):

    return hashlib.sha256(
        url.encode("utf-8")
    ).hexdigest()


# ==========================================
# 4. 讀取文章快取
# ==========================================

def load_article_cache(file_path=None):

    path = (
        Path(file_path)
        if file_path is not None
        else get_article_cache_path()
    )

    if not path.is_file():

        return {}

    try:

        with open(
            path,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        if isinstance(data, dict):

            return data

    except (OSError, ValueError):

        pass

    return {}


# ==========================================
# 5. 儲存文章快取
# ==========================================

def save_article_cache(cache, file_path=None):

    if not isinstance(cache, dict):

        return False

    path = (
        Path(file_path)
        if file_path is not None
        else get_article_cache_path()
    )

    try:

        atomic_write_json(
            path,
            cache
        )

        return True

    except (OSError, TypeError, ValueError):

        return False


# ==========================================
# 6. 清理新聞內文
# ==========================================

def clean_article_text(text):

    if not text:
        return ""

    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    paragraphs = []

    seen = set()

    for line in text.split("\n"):

        line = re.sub(
            r"\s+",
            " ",
            line
        ).strip()

        if not line:
            continue

        if line in seen:
            continue

        seen.add(line)

        paragraphs.append(line)

    return "\n\n".join(paragraphs)


# ==========================================
# 7. 文章段落切分
# ==========================================

def split_paragraphs(text):

    if not text:
        return []

    return [
        paragraph.strip()
        for paragraph in text.split("\n\n")
        if paragraph.strip()
    ]


# ==========================================
# 8. 計算文章字數
# ==========================================

def calculate_word_count(text):

    if not text:
        return 0

    return len(text.split())


# ==========================================
# 9. 估算閱讀時間
# ==========================================

def calculate_reading_time(
    text,
    words_per_minute=180
):

    word_count = calculate_word_count(text)

    if word_count == 0:
        return 0

    return max(
        1,
        round(word_count / words_per_minute)
    )


# ==========================================
# 10. 建立摘要備援資料
# ==========================================

def create_fallback_result(
    article,
    error_message
):

    summary = clean_article_text(
        article.get("summary", "")
    )

    return {
        "success": False,
        "title": article.get("title", ""),
        "url": article.get("url", ""),
        "language": article.get("language", ""),
        "content": summary,
        "paragraphs": split_paragraphs(summary),
        "word_count": calculate_word_count(summary),
        "reading_time": calculate_reading_time(summary),
        "content_type": "summary",
        "cached": False,
        "error": error_message
    }


# ==========================================
# 11. 下載新聞網頁
# ==========================================

def download_article(url):

    headers = {
        "User-Agent": "LinguaDaily/1.0"
    }

    # 不自動跟隨轉址，避免前往非支援網站
    for _ in range(5):

        if not is_supported_url(url):
            raise ValueError("不支援此新聞網址")

        response = requests.get(
            url,
            headers=headers,
            timeout=REQUEST_TIMEOUT,
            allow_redirects=False
        )

        if response.is_redirect:

            from urllib.parse import urljoin

            url = urljoin(
                url,
                response.headers.get("Location", "")
            )

            continue

        response.raise_for_status()

        if response.encoding in (
            None,
            "ISO-8859-1"
        ):

            response.encoding = (
                response.apparent_encoding
            )

        return response.text

    raise ValueError("新聞網址轉址次數過多")


# ==========================================
# 12. 擷取完整新聞內文
# ==========================================

def fetch_article_content(
    article,
    force_refresh=False,
    allow_full_text=False
):

    url = article.get("url", "")

    if not url:

        return create_fallback_result(
            article,
            "新聞沒有提供原文網址"
        )

    if not is_supported_url(url):

        return create_fallback_result(
            article,
            "目前不支援此新聞來源"
        )

    # 只有確認來源允許全文擷取與使用時
    # 才啟用完整文章模式
    if not allow_full_text:

        return create_fallback_result(
            article,
            "尚未確認全文使用權限"
        )

    article_id = create_article_id(url)

    cache = load_article_cache()

    # 優先使用快取
    if not force_refresh:

        cached_article = cache.get(article_id)

        if (
            isinstance(cached_article, dict)
            and cached_article.get("success")
            and cached_article.get("cache_version")
            == CACHE_VERSION
        ):

            result = cached_article.copy()

            result["cached"] = True

            return result

    try:

        # 下載原始新聞網頁
        html = download_article(url)

        # 擷取主要文章文字
        extracted_text = trafilatura.extract(
            html,
            url=url,
            include_comments=False,
            include_tables=False,
            favor_precision=True
        )

        if not extracted_text:

            return create_fallback_result(
                article,
                "無法取得新聞內文"
            )

        content = clean_article_text(
            extracted_text
        )

        word_count = calculate_word_count(
            content
        )

        # 過短內容可能不是完整文章
        if word_count < 50:

            return create_fallback_result(
                article,
                "擷取內容過短，改用新聞摘要"
            )

        paragraphs = split_paragraphs(
            content
        )

        result = {
            "success": True,
            "title": article.get("title", ""),
            "url": url,
            "language": article.get("language", ""),
            "content": content,
            "paragraphs": paragraphs,
            "word_count": word_count,
            "reading_time": calculate_reading_time(
                content
            ),
            "content_type": "extracted_article",
            "cached": False,
            "cache_version": CACHE_VERSION,
            "fetched_at": taipei_now().isoformat(
                timespec="seconds"
            ),
            "error": None
        }

        # 儲存允許使用的文章內容
        cache[article_id] = result.copy()

        result["cache_saved"] = (
            save_article_cache(cache)
        )

        return result

    except Exception as error:

        return create_fallback_result(
            article,
            str(error)
        )


# ==========================================
# 13. 顯示測試結果
# ==========================================

def display_result(result):

    print("\n" + "=" * 60)

    print("新聞內文擷取結果")

    print("=" * 60)

    print("新聞標題：", result["title"])

    print("新聞語言：", result["language"])

    print("擷取成功：", result["success"])

    print("內容類型：", result["content_type"])

    print("字數：", result["word_count"])

    print("段落數：", len(result["paragraphs"]))

    print(
        "預估閱讀時間：",
        result["reading_time"],
        "分鐘"
    )

    print("使用快取：", result["cached"])

    if result.get("error"):

        print(
            "備援原因：",
            result["error"]
        )

    print("\n文章內容預覽：")

    print("-" * 60)

    print(result["content"][:800])

    print("-" * 60)


# ==========================================
# 14. 基礎自動化測試
# ==========================================

def run_tests():

    print("=" * 60)

    print("LinguaDaily 新聞內文擷取模組 V01")

    print("=" * 60)

    # 測試一：網址驗證
    assert is_supported_url(
        "https://www.bbc.com/news/example"
    )

    assert is_supported_url(
        "https://vnexpress.net/example"
    )

    assert not is_supported_url(
        "https://example.com"
    )

    assert not is_supported_url(
        "https://bbc.com.example.com"
    )

    print("[PASS] 新聞網址驗證")

    # 測試二：文字清理
    sample = (
        "Technology changes daily life.\n\n"
        "Students learn new skills.\n"
        "Technology changes daily life."
    )

    cleaned = clean_article_text(sample)

    assert len(split_paragraphs(cleaned)) == 2

    print("[PASS] 文字清理與重複排除")

    # 測試三：段落切分
    assert split_paragraphs(
        "First paragraph.\n\nSecond paragraph."
    ) == [
        "First paragraph.",
        "Second paragraph."
    ]

    print("[PASS] 文章段落切分")

    # 測試四：越南文文字保留
    vietnamese = (
        "Công nghệ đang thay đổi cuộc sống."
    )

    assert clean_article_text(
        vietnamese
    ) == vietnamese

    print("[PASS] 越南文特殊字元保留")

    # 測試五：字數統計
    assert calculate_word_count(
        "Technology changes daily life."
    ) == 4

    print("[PASS] 字數統計")

    # 測試六：閱讀時間
    assert calculate_reading_time(
        "word " * 360
    ) == 2

    print("[PASS] 閱讀時間估算")

    # 測試七：摘要備援
    invalid_article = {
        "title": "Test Article",
        "language": "English",
        "summary": "This is a test summary.",
        "url": ""
    }

    result = fetch_article_content(
        invalid_article
    )

    assert result["success"] is False

    assert result["content_type"] == "summary"

    assert result["content"] == (
        "This is a test summary."
    )

    print("[PASS] 摘要備援機制")

    # 測試八：文章識別碼
    test_url = "https://www.bbc.com/news/example"

    assert create_article_id(
        test_url
    ) == create_article_id(test_url)

    print("[PASS] 文章識別碼")

    # 測試九：快取資料讀取
    assert isinstance(
        load_article_cache(),
        dict
    )

    print("[PASS] 快取資料讀取")

    # 測試十：全文權限保護
    protected_article = {
        "title": "Permission Test",
        "language": "English",
        "summary": "Summary only.",
        "url": test_url
    }

    result = fetch_article_content(
        protected_article
    )

    assert result["success"] is False

    assert result["content_type"] == "summary"

    print("[PASS] 全文使用權限保護")

    print("\n" + "=" * 60)

    print("基礎自動化測試：全部通過")

    print("測試項目：10 / 10")

    print("=" * 60)


# ==========================================
# 15. 實際新聞網址測試
# ==========================================

def run_live_test():

    print("\n實際新聞內文擷取測試")

    print("請使用允許全文擷取與儲存的新聞。")

    url = input(
        "請貼上新聞網址（直接 Enter 跳過）："
    ).strip()

    if not url:

        print("已跳過實際新聞測試")

        return

    permission = input(
        "是否已確認允許擷取與儲存全文？(y/n)："
    ).strip().lower()

    hostname = urlparse(url).hostname or ""

    language = (
        "Vietnamese"
        if hostname.endswith("vnexpress.net")
        else "English"
    )

    article = {
        "title": "Live News Test",
        "url": url,
        "language": language,
        "summary": ""
    }

    result = fetch_article_content(
        article,
        allow_full_text=(permission == "y")
    )

    display_result(result)

    if result["success"]:

        print("\n第二次讀取：快取測試")

        cached_result = fetch_article_content(
            article,
            allow_full_text=True
        )

        print(
            "使用快取：",
            cached_result["cached"]
        )

        print(
            "快取位置：",
            CACHE_FILE
        )

        if cached_result["cached"]:

            print("[PASS] 實際文章快取測試")

        else:

            print("[WARNING] 未成功使用快取")


# ==========================================
# 16. 主程式
# ==========================================


if __name__ == "__main__":

    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as folder:

        test_path = (
            Path(folder)
            / "article_cache.json"
        )

        assert load_article_cache(
            file_path=test_path
        ) == {}

        sample = {
            "article_001": {
                "content": "Language learning"
            }
        }

        assert save_article_cache(
            sample,
            file_path=test_path
        )

        assert load_article_cache(
            file_path=test_path
        ) == sample

        assert not save_article_cache(
            [],
            file_path=test_path
        )

        print("[PASS] Article cache test")
