
from chinese_utils import to_traditional_chinese

# ============================================================
# LinguaDaily 雙語新聞翻譯模組 V02
# News Translation Module
# ============================================================

import json
import re
import time

from pathlib import Path
from deep_translator import GoogleTranslator
from deep_translator import MyMemoryTranslator
from json_utils import atomic_write_json

from cloud_config import get_translation_cache_path


# ============================================================
# 1. 基本設定
# ============================================================

LANGUAGE_CODES = {

    "English": {
        "mymemory": "en-GB",
        "google": "en"
    },

    "Vietnamese": {
        "mymemory": "vi-VN",
        "google": "vi"
    }

}

TARGET_LANGUAGE = "zh-TW"

CACHE_FILE = (
    Path(__file__).resolve().parent
    / "data"
    / "translation_cache.json"
)

REQUEST_INTERVAL = 1.5

MAX_CHUNK_BYTES = 450


# ============================================================
# 2. 讀取翻譯快取
# ============================================================

def load_translation_cache(file_path=None):

    path = (
        Path(file_path)
        if file_path is not None
        else get_translation_cache_path()
    )

    try:

        if path.exists():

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


# ============================================================
# 3. 儲存翻譯快取
# ============================================================


def save_translation_cache(
    cache,
    file_path=None
):

    # 確保翻譯快取為字典格式
    if not isinstance(cache, dict):

        return False

    path = (
        Path(file_path)
        if file_path is not None
        else get_translation_cache_path()
    )

    try:

        atomic_write_json(
            path,
            cache
        )

        return True

    except (OSError, TypeError, ValueError) as error:

        print(f"翻譯快取儲存失敗：{error}")

        return False


# ============================================================
# 4. 建立快取識別碼
# ============================================================

def create_cache_key(text, language):

    return (
        f"{language}|{TARGET_LANGUAGE}|{text.strip()}"
    )


# ============================================================
# 5. 中文字元偵測
# ============================================================

def contains_chinese(text):

    if not isinstance(text, str):
        return False

    return bool(
        re.search(
            r"[\u3400-\u4dbf\u4e00-\u9fff]",
            text
        )
    )


# ============================================================
# 6. 驗證翻譯結果
# ============================================================

def validate_translation(original, translated):

    if not isinstance(translated, str):
        return False

    translated = translated.strip()

    if not translated:
        return False

    if original.strip().casefold() == translated.casefold():
        return False

    if not contains_chinese(translated):
        return False

    # 排除常見服務錯誤訊息
    error_messages = [
        "mymemory warning",
        "quota exceeded",
        "too many requests",
        "invalid language",
        "query length limit"
    ]

    if any(
        message in translated.lower()
        for message in error_messages
    ):
        return False

    return True


# ============================================================
# 7. 長文字分段
# ============================================================

def split_text(text):

    chunks = []

    current = ""

    for word in text.split():

        candidate = (
            current + " " + word
        ).strip()

        if len(candidate.encode("utf-8")) <= MAX_CHUNK_BYTES:

            current = candidate

        else:

            if current:
                chunks.append(current)

            current = ""

            # 處理單一詞彙過長的情況
            for character in word:

                candidate = current + character

                if len(candidate.encode("utf-8")) > MAX_CHUNK_BYTES:

                    chunks.append(current)

                    current = character

                else:

                    current = candidate

    if current:
        chunks.append(current)

    return chunks


# ============================================================
# 8. MyMemory 翻譯服務
# ============================================================

def translate_with_mymemory(text, language):

    source_language = (
        LANGUAGE_CODES[language]["mymemory"]
    )

    translator = MyMemoryTranslator(

        source=source_language,

        target=TARGET_LANGUAGE

    )

    time.sleep(REQUEST_INTERVAL)

    return translator.translate(text)


# ============================================================
# 9. Google 備援翻譯服務
# ============================================================

def translate_with_google(text, language):

    source_language = (
        LANGUAGE_CODES[language]["google"]
    )

    translator = GoogleTranslator(

        source=source_language,

        target=TARGET_LANGUAGE

    )

    time.sleep(REQUEST_INTERVAL)

    return translator.translate(text)


# ============================================================
# 10. 單段文字翻譯
# ============================================================

def translate_chunk(text, language):

    errors = []

    services = [

        ("MyMemory", translate_with_mymemory),

        ("Google", translate_with_google)

    ]

    for service_name, service_function in services:

        try:

            translated = service_function(
                text,
                language
            )

            if validate_translation(
                text,
                translated
            ):

                return {
                    "success": True,
                    "translation": translated.strip(),
                    "service": service_name,
                    "error": ""
                }

            errors.append(
                service_name
                + "：翻譯結果未通過驗證"
            )

        except Exception as error:

            errors.append(
                service_name
                + "："
                + str(error)
            )

    return {
        "success": False,
        "translation": "",
        "service": "None",
        "error": "；".join(errors)
    }


# ============================================================
# 11. 主要文字翻譯函式
# ============================================================

def translate_text(
    text,
    language,
    file_path=None
):

    # 檢查空白文字
    if not isinstance(text, str) or not text.strip():

        return {
            "success": False,
            "original": text,
            "translation": "",
            "service": "None",
            "cached": False,
            "error": "沒有可翻譯的文字。"
        }

    # 檢查語言
    if language not in LANGUAGE_CODES:

        return {
            "success": False,
            "original": text,
            "translation": "",
            "service": "None",
            "cached": False,
            "error": "目前不支援此語言。"
        }

    text = text.strip()

    cache = load_translation_cache(file_path)

    cache_key = create_cache_key(
        text,
        language
    )

    # 優先讀取翻譯快取
    if cache_key in cache:

        cached_data = cache[cache_key]

        if isinstance(cached_data, dict):

            cached_translation = cached_data.get(
                "translation", ""
            )

            if validate_translation(
                text,
                cached_translation
            ):

                return {
                    "success": True,
                    "original": text,
                    "translation": to_traditional_chinese(cached_translation),
                    "service": cached_data.get(
                        "service", "Unknown"
                    ),
                    "cached": True,
                    "error": ""
                }

    # 長文字分段
    chunks = split_text(text)

    translations = []

    used_services = []

    # 逐段翻譯
    for chunk in chunks:

        result = translate_chunk(
            chunk,
            language
        )

        if not result["success"]:

            return {
                "success": False,
                "original": text,
                "translation": "",
                "service": "None",
                "cached": False,
                "error": result["error"]
            }

        translations.append(
            result["translation"]
        )

        used_services.append(
            result["service"]
        )

    translated_text = to_traditional_chinese(
        " ".join(translations)
    )

    service_name = " + ".join(
        dict.fromkeys(used_services)
    )

    # 儲存成功翻譯的內容
    cache[cache_key] = {

        "translation": translated_text,

        "service": service_name

    }

    cache_saved = save_translation_cache(
        cache,
        file_path
    )

    return {
        "success": True,
        "original": text,
        "translation": translated_text,
        "service": service_name,
        "cached": False,
        "cache_saved": cache_saved,
        "error": ""
    }


# ============================================================
# 12. 新聞標題翻譯
# ============================================================

def translate_title(article):

    return translate_text(

        article.get("title", ""),

        article.get("language", "")

    )


# ============================================================
# 13. 新聞摘要翻譯
# ============================================================

def translate_summary(article):

    return translate_text(

        article.get("summary", ""),

        article.get("language", "")

    )


# ============================================================
# 14. 完整新聞翻譯
# ============================================================

def translate_article(article):

    new_article = article.copy()

    title_result = translate_title(article)

    summary_result = translate_summary(article)

    new_article["title_zh"] = (
        title_result["translation"]
    )

    new_article["summary_zh"] = (
        summary_result["translation"]
    )

    new_article["translation_success"] = (

        title_result["success"]

        and summary_result["success"]

    )

    new_article["translation_service"] = {

        "title": title_result["service"],

        "summary": summary_result["service"]

    }

    new_article["translation_cached"] = {

        "title": title_result["cached"],

        "summary": summary_result["cached"]

    }

    new_article["translation_errors"] = [

        result["error"]

        for result in [
            title_result,
            summary_result
        ]

        if not result["success"]

    ]

    return new_article


# ============================================================
# 15. 顯示翻譯結果
# ============================================================

def display_translation(article):

    print("\n" + "=" * 60)

    print("新聞語言：", article["language"])

    print("=" * 60)

    print("\n【原始新聞標題】")

    print(article["title"])

    print("\n【中文新聞標題】")

    print(article["title_zh"] or "翻譯失敗")

    print("\n【原始新聞摘要】")

    print(article["summary"])

    print("\n【繁體中文翻譯】")

    print(article["summary_zh"] or "翻譯失敗")

    print("\n【翻譯服務】")

    print(
        "標題：",
        article["translation_service"]["title"]
    )

    print(
        "摘要：",
        article["translation_service"]["summary"]
    )

    print("\n【快取使用情況】")

    print(
        "標題：",
        "已使用快取"
        if article["translation_cached"]["title"]
        else "未使用快取"
    )

    print(
        "摘要：",
        "已使用快取"
        if article["translation_cached"]["summary"]
        else "未使用快取"
    )

    if article["translation_success"]:

        print("\n翻譯狀態：成功")

    else:

        print("\n翻譯狀態：未完整成功")

        for error in article["translation_errors"]:

            print("錯誤原因：", error)


# ============================================================
# 16. 建立雙語測試資料
# ============================================================

def create_test_articles():

    return [

        {
            "title": "New technology changes daily life",

            "language": "English",

            "summary": (
                "Artificial intelligence is changing "
                "the way people work and learn."
            )
        },

        {
            "title": "Văn hóa cà phê Việt Nam",

            "language": "Vietnamese",

            "summary": (
                "Cà phê là một phần quan trọng "
                "trong cuộc sống."
            )
        }

    ]


# ============================================================
# 17. 主程式測試
# ============================================================


if __name__ == "__main__":

    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as folder:

        test_path = (
            Path(folder)
            / "translation_cache.json"
        )

        assert load_translation_cache(
            test_path
        ) == {}

        key = create_cache_key(
            "Fashion",
            "English"
        )

        sample = {
            key: {
                "translation": "時尚",
                "service": "Test"
            }
        }

        assert save_translation_cache(
            sample,
            test_path
        )

        assert load_translation_cache(
            test_path
        ) == sample

        result = translate_text(
            "Fashion",
            "English",
            file_path=test_path
        )

        assert result["success"]

        assert result["cached"]

        assert result["translation"] == "時尚"

        print("[PASS] Translation cache test")
        print("[PASS] Cached translation test")
        print("[PASS] Isolated test directory")
