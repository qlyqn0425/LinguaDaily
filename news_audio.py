
# ============================================================
# LinguaDaily 雙語語音合成模組 V01
# News Audio Module
# ============================================================

import re
import html
import hashlib
import json

from pathlib import Path
from tempfile import NamedTemporaryFile
from gtts import gTTS

from cloud_config import get_audio_cache_directory


# ============================================================
# 1. 語音快取資料夾設定
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

AUDIO_CACHE_DIR = BASE_DIR / "data" / "audio_cache"


# ============================================================
# 2. 支援語言設定
# ============================================================

LANGUAGE_SETTINGS = {

    "English": {
        "code": "en",
        "tld": "co.uk"
    },

    "Vietnamese": {
        "code": "vi",
        "tld": "com"
    }

}


# ============================================================
# 3. 文字清理
# ============================================================

def clean_text(text):

    if not isinstance(text, str):
        return ""

    # 移除 HTML 標籤

    text = re.sub(
        r"<[^>]+>",
        " ",
        text
    )

    # 還原 HTML 特殊字元

    text = html.unescape(text)

    # 移除多餘空白

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ============================================================
# 4. 建立語音快取識別碼
# ============================================================

def generate_audio_id(
    text,
    language,
    slow=False
):

    settings = LANGUAGE_SETTINGS.get(
        language, {}
    )

    audio_data = json.dumps(
        {
            "text": clean_text(text),
            "language": language,
            "slow": slow,
            "settings": settings
        },
        ensure_ascii=False,
        sort_keys=True
    )

    audio_id = hashlib.sha256(
        audio_data.encode("utf-8")
    ).hexdigest()

    return audio_id


# ============================================================
# 5. 建立語音處理結果
# ============================================================

def create_audio_result(
    success=False,
    audio_path="",
    language="",
    slow=False,
    cached=False,
    error=""
):

    return {

        "success": success,

        "audio_path": audio_path,

        "language": language,

        "slow": slow,

        "speed": (
            "慢速朗讀"
            if slow
            else "正常語速"
        ),

        "cached": cached,

        "error": error

    }


# ============================================================
# 6. 語音合成主函式
# ============================================================

def generate_audio(
    text,
    language,
    slow=False,
    cache_dir=None
):

    text = clean_text(text)

    # 檢查空白文字

    if not text:

        return create_audio_result(
            language=language,
            slow=slow,
            error="沒有可朗讀的文字"
        )

    # 檢查支援語言

    if language not in LANGUAGE_SETTINGS:

        return create_audio_result(
            language=language,
            slow=slow,
            error="目前不支援此語言"
        )

    temp_path = None

    try:

        # 自動建立快取資料夾

        directory = (
            Path(cache_dir)
            if cache_dir is not None
            else get_audio_cache_directory()
        )

        directory.mkdir(
            parents=True,
            exist_ok=True
        )

        # 建立專屬音檔識別碼

        audio_id = generate_audio_id(
            text,
            language,
            slow
        )

        audio_path = (
            directory
            / f"{audio_id}.mp3"
        )

        # 檢查是否已有快取

        if (
            audio_path.is_file()
            and audio_path.stat().st_size > 0
        ):

            return create_audio_result(
                success=True,
                audio_path=str(audio_path),
                language=language,
                slow=slow,
                cached=True
            )

        # 取得語言設定

        settings = LANGUAGE_SETTINGS[
            language
        ]

        # 建立暫存檔案

        with NamedTemporaryFile(
            suffix=".tmp",
            dir=directory,
            delete=False
        ) as temp_file:

            temp_path = Path(
                temp_file.name
            )

        # 使用 gTTS 生成語音

        tts = gTTS(
            text=text,
            lang=settings["code"],
            tld=settings["tld"],
            slow=slow,
            timeout=15
        )

        # 先儲存至暫存檔案

        tts.save(str(temp_path))

        # 確認音檔有效

        if temp_path.stat().st_size == 0:

            raise ValueError(
                "語音檔案內容為空白"
            )

        # 成功後轉為正式 MP3 檔案

        temp_path.replace(audio_path)

        return create_audio_result(
            success=True,
            audio_path=str(audio_path),
            language=language,
            slow=slow,
            cached=False
        )

    except Exception as error:

        return create_audio_result(
            language=language,
            slow=slow,
            error=str(error)
        )

    finally:

        # 清除未完成的暫存檔案

        if temp_path is not None:

            try:

                temp_path.unlink(
                    missing_ok=True
                )

            except OSError:

                pass


# ============================================================
# 7. 新聞朗讀功能
# ============================================================

def generate_news_audio(
    article,
    slow=False
):

    title = clean_text(
        article.get("title", "")
    )

    summary = clean_text(
        article.get("summary", "")
    )

    language = article.get(
        "language", ""
    )

    # 合併新聞標題與摘要

    parts = []

    for part in [title, summary]:

        if part:

            if part[-1] not in ".!?。！？":

                part += "."

            parts.append(part)

    text = " ".join(parts)

    return generate_audio(
        text,
        language,
        slow
    )


# ============================================================
# 8. 單字及片語發音功能
# ============================================================

def generate_word_audio(
    word,
    language,
    slow=False
):

    return generate_audio(
        word,
        language,
        slow
    )


# ============================================================
# 9. 語音快取統計
# ============================================================

def get_audio_cache_stats(cache_dir=None):

    directory = (
        Path(cache_dir)
        if cache_dir is not None
        else get_audio_cache_directory()
    )

    if not directory.exists():

        return {
            "file_count": 0,
            "total_bytes": 0,
            "total_kb": 0,
            "total_mb": 0
        }

    audio_files = [
        path
        for path in directory.glob("*.mp3")
        if path.is_file()
    ]

    total_bytes = sum(
        path.stat().st_size
        for path in audio_files
    )

    return {

        "file_count": len(audio_files),

        "total_bytes": total_bytes,

        "total_kb": round(
            total_bytes / 1024,
            2
        ),

        "total_mb": round(
            total_bytes / (1024 * 1024),
            2
        )

    }


# ============================================================
# 10. 顯示語音生成結果
# ============================================================

def display_audio_result(
    test_name,
    result
):

    print("\n" + "=" * 60)

    print("測試項目：", test_name)

    print("=" * 60)

    print("語音語言：", result["language"])

    print("朗讀速度：", result["speed"])

    if result["success"]:

        audio_path = Path(
            result["audio_path"]
        )

        print("生成狀態：成功")

        print(
            "快取狀態：",
            "已使用快取"
            if result["cached"]
            else "新生成音檔"
        )

        print("音檔名稱：", audio_path.name)

        print(
            "音檔大小：",
            audio_path.stat().st_size,
            "Bytes"
        )

        print("音檔位置：", audio_path)

    else:

        print("生成狀態：未成功")

        print("錯誤原因：", result["error"])


# ============================================================
# 11. 建立雙語測試新聞
# ============================================================

def create_test_articles():

    return [

        {
            "title": (
                "New technology changes daily life"
            ),

            "summary": (
                "Artificial intelligence is changing "
                "the way people work and learn."
            ),

            "language": "English"
        },

        {
            "title": "Văn hóa cà phê Việt Nam",

            "summary": (
                "Cà phê là một phần quan trọng "
                "trong cuộc sống."
            ),

            "language": "Vietnamese"
        }

    ]


# ============================================================
# 12. 主程式測試
# ============================================================


if __name__ == "__main__":

    from tempfile import TemporaryDirectory
    from unittest.mock import patch

    def mock_save(path):

        Path(path).write_bytes(
            b"Mock audio test data"
        )

    with TemporaryDirectory() as folder:

        directory = Path(folder)

        with patch(
            __name__ + ".gTTS"
        ) as mock_tts:

            mock_tts.return_value.save.side_effect = (
                mock_save
            )

            first = generate_audio(
                "Fashion",
                "English",
                cache_dir=directory
            )

            assert first["success"]
            assert not first["cached"]

            second = generate_audio(
                "Fashion",
                "English",
                cache_dir=directory
            )

            assert second["success"]
            assert second["cached"]

            assert (
                first["audio_path"]
                == second["audio_path"]
            )

            assert mock_tts.call_count == 1

            stats = get_audio_cache_stats(
                cache_dir=directory
            )

            assert stats["file_count"] == 1

        print("[PASS] Audio generation test")
        print("[PASS] Audio cache hit test")
        print("[PASS] Audio statistics test")
        print("[PASS] Isolated test directory")
