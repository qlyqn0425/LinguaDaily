
from time_utils import taipei_now, taipei_today

# ==========================================
# LinguaDaily 個人單字收藏系統 V01
# vocabulary_manager.py
# ==========================================
import json
import warnings
from learning_tracker import record_vocabulary
from cloud_config import (
    is_cloud_mode,
    get_vocabulary_path,
    get_learning_history_path
)
from streamlit.runtime.scriptrunner import get_script_run_ctx
import hashlib
import unicodedata
from pathlib import Path
from datetime import datetime
from tempfile import TemporaryDirectory
# ==========================================
# 1. 基本設定
# ==========================================
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
VOCABULARY_FILE = DATA_DIR / "vocabulary.json"


def resolve_vocabulary_path(file_path=None):

    # 明確指定的測試路徑優先
    if file_path is not None:
        return Path(file_path)

    # 雲端訪客使用專屬暫存資料
    if is_cloud_mode():

        if get_script_run_ctx(suppress_warning=True) is None:
            raise RuntimeError(
                "雲端單字庫需要 Streamlit 工作階段，"
                "獨立測試請明確指定 file_path。"
            )

        return get_vocabulary_path()

    # 非雲端模式使用本機資料
    return VOCABULARY_FILE

SUPPORTED_LANGUAGES = ["English", "Vietnamese"]
SUPPORTED_LEVELS = ["初級", "中級", "高級"]
SUPPORTED_STATUS = ["未學習", "學習中", "已熟悉"]
# ==========================================
# 2. 文字標準化
# ==========================================
def normalize_text(text):
    text = unicodedata.normalize("NFC", str(text))
    return " ".join(text.strip().split())
def generate_word_id(word, language):
    normalized_word = normalize_text(word).casefold()
    key = f"{language}|{normalized_word}"
    return hashlib.sha256(
        key.encode("utf-8")
    ).hexdigest()
# ==========================================
# 3. 讀取單字收藏資料
# ==========================================
def load_vocabulary(file_path=None):
    file_path = resolve_vocabulary_path(file_path)
    if not file_path.exists():
        return []
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, list):
            raise ValueError("單字資料格式錯誤")
        if not all(isinstance(item, dict) for item in data):
            raise ValueError("單字紀錄格式錯誤")
        return data
    except (OSError, ValueError) as error:
        raise RuntimeError(
            f"無法讀取單字收藏資料：{error}"
        ) from error
# ==========================================
# 4. 儲存單字收藏資料
# ==========================================
def save_vocabulary(vocabulary, file_path=None):
    file_path = resolve_vocabulary_path(file_path)
    file_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )
    temp_file = file_path.with_suffix(".tmp")
    with open(temp_file, "w", encoding="utf-8") as file:
        json.dump(
            vocabulary,
            file,
            ensure_ascii=False,
            indent=4
        )
    temp_file.replace(file_path)
    return True
# ==========================================
# 5. 新增收藏單字
# ==========================================


def record_v07_vocabulary_event(
    word,
    language,
    action,
    file_path
):
    # 僅記錄正式單字庫活動
    # 避免獨立測試資料污染正式紀錄

    try:

        if is_cloud_mode():

            if get_script_run_ctx(suppress_warning=True) is None:
                return

            active_path = get_vocabulary_path()

            if Path(file_path).resolve() != active_path.resolve():
                return

            history_path = get_learning_history_path()

        else:

            if Path(file_path).resolve() != VOCABULARY_FILE.resolve():
                return

            history_path = None

        record_vocabulary(
            word,
            language,
            action=action,
            file_path=history_path
        )
    except Exception as error:
        warnings.warn(
            f"詞彙學習紀錄儲存失敗：{error}",
            RuntimeWarning
        )


def add_vocabulary(
    word,
    meaning,
    language,
    level="初級",
    source_title="",
    source_url="",
    file_path=None
):
    file_path = resolve_vocabulary_path(file_path)
    word = normalize_text(word)
    meaning = normalize_text(meaning)
    if not word or not meaning:
        return False, "單字或中文釋義不可空白"
    if language not in SUPPORTED_LANGUAGES:
        return False, "不支援的語言"
    if level not in SUPPORTED_LEVELS:
        return False, "不支援的詞彙難度"
    vocabulary = load_vocabulary(file_path)
    word_id = generate_word_id(word, language)
    for item in vocabulary:
        if item["id"] == word_id:
            return False, "此詞彙已收藏"
    now = taipei_now().isoformat(
        timespec="seconds"
    )
    new_word = {
        "id": word_id,
        "word": word,
        "meaning": meaning,
        "language": language,
        "level": level,
        "status": "未學習",
        "source_title": source_title,
        "source_url": source_url,
        "created_at": now,
        "updated_at": now
    }
    vocabulary.append(new_word)
    save_vocabulary(vocabulary, file_path)

    record_v07_vocabulary_event(
        word,
        language,
        "collect",
        file_path
    )

    return True, "收藏成功"
# ==========================================
# 6. 檢查是否已收藏
# ==========================================
def is_collected(
    word,
    language,
    file_path=None
):
    word_id = generate_word_id(word, language)
    vocabulary = load_vocabulary(file_path)
    return any(
        item["id"] == word_id
        for item in vocabulary
    )
# ==========================================
# 7. 更新熟悉程度
# ==========================================
def update_status(
    word_id,
    new_status,
    file_path=None
):
    file_path = resolve_vocabulary_path(file_path)
    if new_status not in SUPPORTED_STATUS:
        return False, "不支援的熟悉程度"
    vocabulary = load_vocabulary(file_path)
    for item in vocabulary:
        if item["id"] == word_id:
            old_status = item.get("status", "未學習")
            item["status"] = new_status
            item["updated_at"] = (
                taipei_now().isoformat(
                    timespec="seconds"
                )
            )
            save_vocabulary(
                vocabulary,
                file_path
            )
            if old_status != new_status:
                action = None

                if new_status == "學習中":
                    action = "review"

                elif new_status == "已熟悉":
                    action = "mastered"

                if action:
                    record_v07_vocabulary_event(
                        item["word"],
                        item["language"],
                        action,
                        file_path
                    )

            return True, "熟悉程度更新成功"
    return False, "找不到指定詞彙"
# ==========================================
# 8. 刪除收藏單字
# ==========================================
def delete_vocabulary(
    word_id,
    file_path=None
):
    file_path = resolve_vocabulary_path(file_path)
    vocabulary = load_vocabulary(file_path)
    new_vocabulary = [
        item
        for item in vocabulary
        if item["id"] != word_id
    ]
    if len(new_vocabulary) == len(vocabulary):
        return False, "找不到指定詞彙"
    save_vocabulary(
        new_vocabulary,
        file_path
    )
    return True, "刪除成功"
# ==========================================
# 9. 搜尋與篩選
# ==========================================
def search_vocabulary(
    keyword="",
    language="全部",
    status="全部",
    level="全部",
    file_path=None
):
    vocabulary = load_vocabulary(file_path)
    keyword = normalize_text(keyword).casefold()
    results = []
    for item in vocabulary:
        if (
            language != "全部"
            and item["language"] != language
        ):
            continue
        if (
            status != "全部"
            and item["status"] != status
        ):
            continue
        if (
            level != "全部"
            and item["level"] != level
        ):
            continue
        word = item["word"].casefold()
        meaning = item["meaning"].casefold()
        if (
            keyword
            and keyword not in word
            and keyword not in meaning
        ):
            continue
        results.append(item)
    results.sort(
        key=lambda item: item["created_at"],
        reverse=True
    )
    return results
# ==========================================
# 10. 單字學習統計
# ==========================================
def get_vocabulary_statistics(
    file_path=None
):
    vocabulary = load_vocabulary(file_path)
    statistics = {
        "total": len(vocabulary),
        "english": 0,
        "vietnamese": 0,
        "not_started": 0,
        "learning": 0,
        "mastered": 0,
        "mastery_rate": 0
    }
    for item in vocabulary:
        if item["language"] == "English":
            statistics["english"] += 1
        elif item["language"] == "Vietnamese":
            statistics["vietnamese"] += 1
        if item["status"] == "未學習":
            statistics["not_started"] += 1
        elif item["status"] == "學習中":
            statistics["learning"] += 1
        elif item["status"] == "已熟悉":
            statistics["mastered"] += 1
    if statistics["total"] > 0:
        statistics["mastery_rate"] = round(
            statistics["mastered"]
            / statistics["total"]
            * 100,
            1
        )
    return statistics
# ==========================================
# 11. 顯示單字收藏
# ==========================================
def display_vocabulary(vocabulary):
    if not vocabulary:
        print("目前沒有收藏詞彙")
        return
    for index, item in enumerate(
        vocabulary,
        start=1
    ):
        print(f"\n收藏詞彙 {index}")
        print("-" * 60)
        print(f"學習詞彙：{item['word']}")
        print(f"中文釋義：{item['meaning']}")
        print(f"詞彙語言：{item['language']}")
        print(f"詞彙難度：{item['level']}")
        print(f"熟悉程度：{item['status']}")
        print(f"來源新聞：{item['source_title']}")
        print(f"收藏日期：{item['created_at']}")
# ==========================================
# 12. 自動化測試
# ==========================================
def run_tests(file_path):
    test_words = [
        (
            "technology",
            "科技",
            "English",
            "初級",
            "New technology changes daily life"
        ),
        (
            "artificial intelligence",
            "人工智慧",
            "English",
            "中級",
            "New technology changes daily life"
        ),
        (
            "daily life",
            "日常生活",
            "English",
            "初級",
            "New technology changes daily life"
        ),
        (
            "văn hóa",
            "文化",
            "Vietnamese",
            "中級",
            "Văn hóa cà phê Việt Nam"
        ),
        (
            "cà phê",
            "咖啡",
            "Vietnamese",
            "初級",
            "Văn hóa cà phê Việt Nam"
        ),
        (
            "phát triển",
            "發展",
            "Vietnamese",
            "中級",
            "Văn hóa cà phê Việt Nam"
        )
    ]
    print("\n【測試一：新增雙語詞彙】")
    for word, meaning, language, level, title in test_words:
        success, message = add_vocabulary(
            word,
            meaning,
            language,
            level,
            source_title=title,
            file_path=file_path
        )
        print(f"{word}：{message}")
        assert success
    assert len(load_vocabulary(file_path)) == 6
    print("\n【測試二：重複收藏檢查】")
    success, message = add_vocabulary(
        "technology",
        "科技",
        "English",
        file_path=file_path
    )
    print(f"重複收藏：{message}")
    assert not success
    success, message = add_vocabulary(
        " TECHNOLOGY ",
        "科技",
        "English",
        file_path=file_path
    )
    print(f"大小寫與空白檢查：{message}")
    assert not success
    assert is_collected(
        "technology",
        "English",
        file_path
    )
    print("\n【測試三：更新熟悉程度】")
    status_updates = [
        ("technology", "English", "已熟悉"),
        (
            "artificial intelligence",
            "English",
            "學習中"
        ),
        ("văn hóa", "Vietnamese", "學習中"),
        ("cà phê", "Vietnamese", "已熟悉")
    ]
    for word, language, status in status_updates:
        word_id = generate_word_id(
            word,
            language
        )
        success, message = update_status(
            word_id,
            status,
            file_path
        )
        print(f"{word}：{status}，{message}")
        assert success
    print("\n【測試四：顯示完整收藏】")
    display_vocabulary(
        load_vocabulary(file_path)
    )
    print("\n【測試五：搜尋與篩選】")
    english_words = search_vocabulary(
        language="English",
        file_path=file_path
    )
    vietnamese_words = search_vocabulary(
        language="Vietnamese",
        file_path=file_path
    )
    keyword_results = search_vocabulary(
        keyword="咖啡",
        file_path=file_path
    )
    mastered_words = search_vocabulary(
        status="已熟悉",
        file_path=file_path
    )
    level_results = search_vocabulary(
        level="中級",
        file_path=file_path
    )
    print(f"英文詞彙：{len(english_words)} 筆")
    print(f"越南文詞彙：{len(vietnamese_words)} 筆")
    print(f"搜尋咖啡：{len(keyword_results)} 筆")
    print(f"已熟悉詞彙：{len(mastered_words)} 筆")
    print(f"中級詞彙：{len(level_results)} 筆")
    assert len(english_words) == 3
    assert len(vietnamese_words) == 3
    assert len(keyword_results) == 1
    assert len(mastered_words) == 2
    assert len(level_results) == 3
    print("\n【測試六：刪除收藏】")
    word_id = generate_word_id(
        "daily life",
        "English"
    )
    success, message = delete_vocabulary(
        word_id,
        file_path
    )
    print(f"daily life：{message}")
    assert success
    assert not is_collected(
        "daily life",
        "English",
        file_path
    )
    assert len(load_vocabulary(file_path)) == 5
    print("\n【測試七：例外處理】")
    assert not add_vocabulary(
        "",
        "測試",
        "English",
        file_path=file_path
    )[0]
    print("空白詞彙處理：通過")
    assert not add_vocabulary(
        "test",
        "",
        "English",
        file_path=file_path
    )[0]
    print("空白釋義處理：通過")
    assert not add_vocabulary(
        "test",
        "測試",
        "French",
        file_path=file_path
    )[0]
    print("不支援語言處理：通過")
    assert not add_vocabulary(
        "test",
        "測試",
        "English",
        level="其他",
        file_path=file_path
    )[0]
    print("不支援難度處理：通過")
    assert not update_status(
        word_id,
        "其他",
        file_path
    )[0]
    print("不支援熟悉程度處理：通過")
    assert not delete_vocabulary(
        "not_found",
        file_path
    )[0]
    print("不存在詞彙刪除：通過")
    assert generate_word_id(
        "cà phê",
        "Vietnamese"
    ) == generate_word_id(
        unicodedata.normalize("NFD", "cà phê"),
        "Vietnamese"
    )
    print("Unicode 文字標準化：通過")
    assert generate_word_id(
        "test",
        "English"
    ) != generate_word_id(
        "test",
        "Vietnamese"
    )
    print("雙語識別碼區分：通過")
    print("\n【測試八：學習統計】")
    statistics = get_vocabulary_statistics(
        file_path
    )
    print(f"收藏詞彙總數：{statistics['total']}")
    print(f"英文詞彙：{statistics['english']}")
    print(f"越南文詞彙：{statistics['vietnamese']}")
    print(f"未學習：{statistics['not_started']}")
    print(f"學習中：{statistics['learning']}")
    print(f"已熟悉：{statistics['mastered']}")
    print(f"詞彙熟悉率：{statistics['mastery_rate']}%")
    assert statistics["total"] == 5
    assert statistics["english"] == 2
    assert statistics["vietnamese"] == 3
    assert statistics["not_started"] == 1
    assert statistics["learning"] == 2
    assert statistics["mastered"] == 2
    assert statistics["mastery_rate"] == 40.0
    print("\n【測試九：JSON 資料儲存】")
    assert Path(file_path).exists()
    reloaded_data = load_vocabulary(file_path)
    assert len(reloaded_data) == 5
    print("JSON 檔案建立：通過")
    print("JSON 資料重新讀取：通過")
    return True
# ==========================================
# 13. 主程式
# ==========================================
if __name__ == "__main__":
    print("=" * 70)
    print("LinguaDaily 個人單字收藏系統 V01")
    print("雙語詞彙管理、CRUD 與學習統計")
    print("=" * 70)
    # 使用獨立測試資料，避免影響正式收藏
    with TemporaryDirectory() as temp_dir:
        test_file = (
            Path(temp_dir) / "vocabulary_test.json"
        )
        run_tests(test_file)
    # 雲端版獨立測試不建立共用單字庫
    if not is_cloud_mode():
        if not VOCABULARY_FILE.exists():
            save_vocabulary([], VOCABULARY_FILE)
    print("\n" + "=" * 70)
    print("個人單字收藏模組測試統計")
    print("=" * 70)
    print("雙語詞彙新增：通過")
    print("重複收藏檢查：通過")
    print("熟悉程度更新：通過")
    print("單字搜尋：通過")
    print("語言篩選：通過")
    print("難度篩選：通過")
    print("熟悉程度篩選：通過")
    print("收藏刪除：通過")
    print("例外處理：通過")
    print("學習統計：通過")
    print("JSON 資料儲存：通過")
    print("測試資料隔離：通過")
    print("\n測試資料使用獨立暫存路徑")
    print("\n整體功能測試：全部通過")
    print("\n個人單字收藏模組測試結束")
    print("=" * 70)
