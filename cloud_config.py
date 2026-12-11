
# ==========================================
# LinguaDaily V08 Cloud
# Cloud Configuration V01
# cloud_config.py
# ==========================================

import os
import uuid
from pathlib import Path
from tempfile import TemporaryDirectory

import streamlit as st


# ==========================================
# 1. 基本環境設定
# ==========================================

APP_NAME = "LinguaDaily"
APP_VERSION = "V08 Cloud"

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

CLOUD_MODE = True
GUEST_MODE = True

SESSION_ID_KEY = "ld_cloud_session_id"
SESSION_DIR_KEY = "ld_cloud_session_directory"


# ==========================================
# 2. 雲端模式判斷
# ==========================================

def is_cloud_mode():
    return CLOUD_MODE


def is_guest_mode():
    return GUEST_MODE


# ==========================================
# 3. 訪客識別碼
# ==========================================

def get_session_id():

    if SESSION_ID_KEY not in st.session_state:

        st.session_state[SESSION_ID_KEY] = (
            uuid.uuid4().hex
        )

    return st.session_state[SESSION_ID_KEY]


# ==========================================
# 4. 建立訪客獨立暫存資料夾
# ==========================================

def get_session_directory():

    session_id = get_session_id()

    if SESSION_DIR_KEY not in st.session_state:

        temporary_directory = TemporaryDirectory(
            prefix=f"linguadaily_{session_id}_"
        )

        st.session_state[SESSION_DIR_KEY] = (
            temporary_directory
        )

    temporary_directory = (
        st.session_state[SESSION_DIR_KEY]
    )

    directory = Path(
        temporary_directory.name
    )

    directory.mkdir(
        parents=True,
        exist_ok=True
    )

    return directory


# ==========================================
# 5. 個人學習資料路徑
# ==========================================

def get_vocabulary_path():

    return (
        get_session_directory()
        / "vocabulary.json"
    )


def get_learning_history_path():

    return (
        get_session_directory()
        / "learning_history.json"
    )


# ==========================================
# 6. 共用資料路徑
# ==========================================

def get_shared_data_directory():

    return DATA_DIR


def get_news_path():

    return DATA_DIR / "news.json"


def get_distractor_bank_path():

    return DATA_DIR / "distractor_bank.json"


# ==========================================
# 7. 環境資訊
# ==========================================

def get_environment_info():

    return {
        "app_name": APP_NAME,
        "version": APP_VERSION,
        "cloud_mode": CLOUD_MODE,
        "guest_mode": GUEST_MODE,
        "platform": os.name,
        "shared_data_directory": str(DATA_DIR)
    }


# ==========================================
# 8. 訪客模式使用說明
# ==========================================

def get_guest_notice():

    return (
        "目前為訪客體驗模式。"
        "您的單字收藏、測驗及學習紀錄"
        "僅供目前工作階段使用，"
        "重新整理、關閉頁面或伺服器重新啟動後，"
        "紀錄可能不會保留。"
    )



# ==========================================
# 9. 雲端快取路徑管理 V02
# STEP 34.8.2.6
# ==========================================

from streamlit.runtime.scriptrunner import get_script_run_ctx


def resolve_cache_path(
    relative_path,
    local_path=None
):
    """
    統一解析快取資料路徑。

    雲端模式：
        使用目前訪客的專屬暫存目錄。

    本機模式：
        使用原本的 data 資料夾。

    非 Streamlit 環境：
        必須明確指定測試路徑，
        避免誤寫共用資料。
    """

    if local_path is not None:
        return Path(local_path)

    relative_path = Path(relative_path)

    # 防止使用絕對路徑或跳出資料目錄
    if (
        relative_path.is_absolute()
        or ".." in relative_path.parts
        or relative_path.drive
    ):
        raise ValueError("不合法的快取相對路徑")

    if is_cloud_mode():

        if get_script_run_ctx(
            suppress_warning=True
        ) is None:

            raise RuntimeError(
                "雲端快取需要 Streamlit 工作階段，"
                "獨立測試請明確指定測試路徑。"
            )

        return (
            get_session_directory()
            / relative_path
        )

    return DATA_DIR / relative_path


# ==========================================
# 10. 新聞資料路徑
# ==========================================

def get_initial_news_path():
    """
    共用唯讀初始新聞。
    """

    return DATA_DIR / "news.json"


def get_session_news_path():
    """
    目前訪客的新聞更新資料。
    """

    return resolve_cache_path(
        "news.json"
    )


def get_news_read_path():
    """
    優先讀取訪客更新後的新聞。

    若訪客尚未更新新聞，
    則讀取共用初始新聞。
    """

    session_path = get_session_news_path()

    if session_path.is_file():
        return session_path

    return get_initial_news_path()


# ==========================================
# 11. 翻譯快取路徑
# ==========================================

def get_translation_cache_path():

    return resolve_cache_path(
        "translation_cache.json"
    )


# ==========================================
# 12. 文章快取路徑
# ==========================================

def get_article_cache_path():

    return resolve_cache_path(
        "article_cache.json"
    )


# ==========================================
# 13. 語音快取目錄
# ==========================================

def get_audio_cache_directory():

    directory = resolve_cache_path(
        "audio_cache"
    )

    directory.mkdir(
        parents=True,
        exist_ok=True
    )

    return directory
