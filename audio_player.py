
# ============================================================
# LinguaDaily 五段式朗讀速度控制系統 V01
# Audio Playback Speed Controller
# ============================================================

import base64
import html

from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from news_audio import generate_word_audio


# ============================================================
# 1. 播放速度設定
# ============================================================

PLAYBACK_SPEEDS = {

    0.5: "極慢速｜逐字辨識",

    0.75: "慢速｜基礎聽力",

    1.0: "正常速度｜日常學習",

    1.25: "快速｜進階訓練",

    1.5: "極快速｜聽力挑戰"

}


# ============================================================
# 2. 檢查音訊檔案
# ============================================================

def validate_audio_file(audio_path):

    try:

        path = Path(audio_path)

        return (

            path.is_file()

            and path.suffix.lower() == ".mp3"

            and path.stat().st_size > 0

        )

    except (TypeError, OSError, ValueError):

        return False


# ============================================================
# 3. 音訊轉換為 Base64
# ============================================================

def encode_audio(audio_path):

    if not validate_audio_file(audio_path):

        raise ValueError("無效的 MP3 音訊檔案")

    audio_bytes = Path(audio_path).read_bytes()

    return base64.b64encode(

        audio_bytes

    ).decode("ascii")


# ============================================================
# 4. 建立 HTML5 音訊播放器
# ============================================================

def build_audio_player_html(

    audio_path,

    title="文章朗讀",

    default_speed=1.0

):

    if default_speed not in PLAYBACK_SPEEDS:

        default_speed = 1.0

    audio_base64 = encode_audio(audio_path)

    safe_title = html.escape(str(title))

    template = """
<!DOCTYPE html>
<html lang="zh-Hant">

<head>

<meta charset="UTF-8">

<meta name="viewport"
      content="width=device-width, initial-scale=1.0">


<style>

/* ==========================================
   LinguaDaily V08
   Listening Experience
   ========================================== */

* {
    box-sizing: border-box;
}

body {
    margin: 0;
    padding: 8px;
    font-family: Arial, "Microsoft JhengHei", sans-serif;
    color: #5B3922;
    background: transparent;
}

/* 1. 播放器主卡片 */

.player-card {
    max-width: 960px;
    margin: auto;
    padding: 20px 24px;
    background: #FFFDF8;
    border: 1px solid #EBD8C4;
    border-radius: 16px;
    box-shadow: 0 3px 12px rgba(91, 57, 34, 0.04);
}

.player-card::before {
    content: "LISTEN · LEARN · GROW";
    display: block;
    color: #89634D;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.5px;
    margin-bottom: 8px;
}

/* 2. 播放器標題 */

.heading {
    font-size: 21px;
    font-weight: 700;
    color: #5B3922;
}

.subtitle {
    color: #89634D;
    font-size: 12px;
    margin-top: 6px;
}

/* 3. 音訊播放控制列 */

audio {
    display: block;
    width: 100%;
    margin: 16px 0;
    accent-color: #B94F36;
    border-radius: 30px;
}

audio::-webkit-media-controls-panel {
    background-color: #F5E7D7;
}

/* 4. 速度設定標題 */

.speed-heading {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 10px;
    color: #79553C;
    font-size: 14px;
    font-weight: 600;
}

#speed-value {
    font-family: Georgia, serif;
    font-size: 28px;
    font-weight: bold;
    color: #B94F36;
}

/* 5. 五段速度按鈕 */

.speed-buttons {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}

.speed-button {
    flex: 1;
    min-width: 55px;
    padding: 10px;
    border: 1px solid #EBD8C4;
    border-radius: 8px;
    background: #F5E7D7;
    color: #79553C;
    cursor: pointer;
    font-size: 14px;
    font-weight: 600;
    transition:
        background 0.15s,
        color 0.15s,
        border-color 0.15s;
}

.speed-button:hover {
    background: #EBD8C4;
    border-color: #D8B99A;
}

.speed-button.active {
    background: #B94F36;
    color: #FFFFFF;
    border-color: #B94F36;
}

.speed-button:focus-visible {
    outline: 2px solid #B94F36;
    outline-offset: 3px;
}

/* 6. 播放速度說明 */

#description {
    text-align: center;
    font-size: 13px;
    font-weight: 600;
    color: #B94F36;
    margin-top: 14px;
}

#actual-speed {
    text-align: center;
    color: #79553C;
    font-size: 12px;
    margin-top: 8px;
}

#duration-info {
    text-align: center;
    color: #79553C;
    font-size: 12px;
    line-height: 1.6;
    margin-top: 8px;
}

/* 7. 播放狀態 */

#status {
    text-align: center;
    font-size: 12px;
    color: #89634D;
    margin-top: 10px;
}

#status:not(:empty) {
    padding: 8px;
    background: #F5E7D7;
    border-radius: 8px;
}

/* 8. 響應式版面 */

@media (max-width: 600px) {

    body {
        padding: 4px;
    }

    .player-card {
        padding: 16px;
    }

    .heading {
        font-size: 19px;
    }

    .speed-buttons {
        gap: 5px;
    }

    .speed-button {
        min-width: 48px;
        padding: 9px 5px;
        font-size: 12px;
    }

    #speed-value {
        font-size: 24px;
    }

    #duration-info {
        font-size: 11px;
    }

}

</style>


</head>

<body>

<div class="player-card">

    <div class="heading">
        🎧 __TITLE__
    </div>

    <div class="subtitle">
        LinguaDaily · Listening Practice
    </div>

    <audio id="audio" controls preload="metadata">

        <source
            src="data:audio/mpeg;base64,__AUDIO__"
            type="audio/mpeg">

        此瀏覽器不支援音訊播放。

    </audio>

    <div class="speed-heading">

        <span>播放速度</span>

        <span id="speed-value">1.0×</span>

    </div>

    <div class="speed-buttons">

        <button class="speed-button"
                data-speed="0.5">0.5×</button>

        <button class="speed-button"
                data-speed="0.75">0.75×</button>

        <button class="speed-button"
                data-speed="1.0">1.0×</button>

        <button class="speed-button"
                data-speed="1.25">1.25×</button>

        <button class="speed-button"
                data-speed="1.5">1.5×</button>

    </div>

    <div id="description"></div>

    <div id="actual-speed"></div>

    <div id="duration-info"></div>

    <div id="status"></div>

</div>

<script>

const audio = document.getElementById("audio");

const speedValue =
    document.getElementById("speed-value");

const description =
    document.getElementById("description");

const actualSpeed =
    document.getElementById("actual-speed");

const durationInfo =
    document.getElementById("duration-info");

const status =
    document.getElementById("status");

const buttons =
    document.querySelectorAll(".speed-button");

const descriptions = {

    "0.5": "極慢速｜逐字辨識",

    "0.75": "慢速｜基礎聽力",

    "1": "正常速度｜日常學習",

    "1.25": "快速｜進階訓練",

    "1.5": "極快速｜聽力挑戰"

};

function formatSpeed(speed) {

    return speed === 1 ? "1.0" : String(speed);

}

function formatTime(seconds) {

    const total = Math.round(seconds);

    const minutes = Math.floor(total / 60);

    const remaining = total % 60;

    return minutes + ":" +

        String(remaining).padStart(2, "0");

}

function updateDuration() {

    if (

        Number.isFinite(audio.duration)

        && audio.duration > 0

    ) {

        const estimated =

            audio.duration / audio.playbackRate;

        durationInfo.textContent =

            "原始音訊長度："

            + formatTime(audio.duration)

            + " ｜ 預估完整播放時間："

            + formatTime(estimated);

    }

}

function updateInterface() {

    const speed = audio.playbackRate;

    speedValue.textContent =

        formatSpeed(speed) + "×";

    description.textContent =

        descriptions[String(speed)] || "自訂速度";

    actualSpeed.textContent =

        "目前實際播放倍率："

        + formatSpeed(speed) + "×";

    buttons.forEach(button => {

        const buttonSpeed =

            Number(button.dataset.speed);

        button.classList.toggle(

            "active",

            buttonSpeed === speed

        );

        button.setAttribute(

            "aria-pressed",

            String(buttonSpeed === speed)

        );

    });

    updateDuration();

}

function changeSpeed(speed) {

    try {

        audio.defaultPlaybackRate = speed;

        audio.playbackRate = speed;

        if ("preservesPitch" in audio) {

            audio.preservesPitch = true;

        }

        updateInterface();

    } catch (error) {

        status.textContent =

            "此瀏覽器無法設定指定播放速度。";

    }

}

buttons.forEach(button => {

    button.addEventListener("click", () => {

        changeSpeed(

            Number(button.dataset.speed)

        );

    });

});

audio.addEventListener(

    "ratechange",

    updateInterface

);

audio.addEventListener(

    "loadedmetadata",

    updateInterface

);

audio.addEventListener("play", () => {

    status.textContent = "正在播放音訊";

});

audio.addEventListener("pause", () => {

    status.textContent = "音訊已暫停";

});

audio.addEventListener("ended", () => {

    status.textContent = "朗讀完成";

});

audio.addEventListener("error", () => {

    status.textContent = "音訊載入失敗";

});

changeSpeed(__DEFAULT_SPEED__);

</script>

</body>

</html>
"""

    return (

        template

        .replace("__AUDIO__", audio_base64)

        .replace("__DEFAULT_SPEED__", str(default_speed))

        .replace("__TITLE__", safe_title)

    )


# ============================================================
# 5. Streamlit 播放器介面
# ============================================================

def show_audio_player(

    audio_path,

    title="文章朗讀",

    default_speed=1.0

):

    if not validate_audio_file(audio_path):

        st.warning("找不到有效的音訊檔案")

        return False

    try:

        player_html = build_audio_player_html(

            audio_path,

            title=title,

            default_speed=default_speed

        )

        components.html(

            player_html,

            height=440,

            scrolling=True

        )

        return True

    except Exception as error:

        st.error(

            "音訊播放器載入失敗："

            + str(error)

        )

        return False


# ============================================================
# 6. 建立雙語測試文字
# ============================================================

DEMO_TEXTS = {

    "English": (

        "Modern technology is changing our daily life. "

        "Students use artificial intelligence to "

        "improve their learning efficiency. "

        "Learning a new language creates opportunities "

        "to understand different cultures."

    ),

    "Vietnamese": (

        "Công nghệ đang thay đổi cuộc sống của con người. "

        "Sinh viên sử dụng trí tuệ nhân tạo để hỗ trợ học tập. "

        "Học ngoại ngữ giúp chúng ta hiểu thêm về "

        "các nền văn hóa khác nhau."

    )

}


# ============================================================
# 7. 基礎自動化測試
# ============================================================

def run_tests():

    import tempfile

    assert len(PLAYBACK_SPEEDS) == 5

    print("[PASS] 五段式速度設定")

    assert 1.0 in PLAYBACK_SPEEDS

    print("[PASS] 正常播放速度設定")

    assert not validate_audio_file(

        "nonexistent_audio.mp3"

    )

    print("[PASS] 不存在的音訊檔案處理")

    with tempfile.TemporaryDirectory() as folder:

        test_path = Path(folder) / "test.mp3"

        # 僅供資料編碼測試，不是真實可播放音訊
        test_path.write_bytes(b"LinguaDaily test")

        assert validate_audio_file(test_path)

        print("[PASS] 音訊檔案基本檢查")

        encoded = encode_audio(test_path)

        assert base64.b64decode(encoded) == (

            b"LinguaDaily test"

        )

        print("[PASS] Base64 音訊編碼")

        player_html = build_audio_player_html(

            test_path,

            default_speed=0.75

        )

        assert "audio.playbackRate = speed" in player_html

        assert "changeSpeed(0.75)" in player_html

        print("[PASS] HTML 播放速度控制")

        player_html = build_audio_player_html(

            test_path,

            default_speed=3.0

        )

        assert "changeSpeed(1.0)" in player_html

        print("[PASS] 無效速度自動修正")

        for speed in PLAYBACK_SPEEDS:

            assert (

                f'data-speed="{speed}"'

                in player_html

            )

        print("[PASS] 五個速度按鈕完整性")

        test_path.write_bytes(b"")

        assert not validate_audio_file(test_path)

        print("[PASS] 空白音訊檔案處理")

    assert "English" in DEMO_TEXTS

    assert "Vietnamese" in DEMO_TEXTS

    print("[PASS] 雙語測試內容")

    print("=" * 60)

    print("基礎自動化測試：10 / 10 通過")

    print("=" * 60)


# ============================================================
# 8. 獨立測試網頁
# ============================================================

def demo_app():

    st.set_page_config(

        page_title="LinguaDaily Audio Player",

        page_icon="🎧",

        layout="wide"

    )

    st.title("🌿 LinguaDaily")

    st.caption("Read · Learn · Grow")

    st.subheader("🎧 五段式朗讀速度控制")

    st.sidebar.header("聽力學習設定")

    language = st.sidebar.radio(

        "學習語言",

        ["English", "Vietnamese"]

    )

    text = DEMO_TEXTS[language]

    st.markdown("### 聽力練習文章")

    st.write(text)

    if "audio_player_demo" not in st.session_state:

        st.session_state.audio_player_demo = {}

    if st.button(

        "🔊 生成朗讀音訊",

        key="generate_" + language

    ):

        with st.spinner("正在生成語音..."):

            result = generate_word_audio(

                text,

                language,

                slow=False

            )

            st.session_state.audio_player_demo[

                language

            ] = result

    result = st.session_state.audio_player_demo.get(

        language

    )

    if result:

        if result.get("success"):

            st.success("朗讀音訊已準備完成")

            show_audio_player(

                result["audio_path"],

                title="文章朗讀",

                default_speed=1.0

            )

        else:

            st.error(

                result.get(

                    "error",

                    "語音生成失敗"

                )

            )

    st.divider()

    st.caption(

        "LinguaDaily 音訊播放控制模組 V01"

    )


if __name__ == "__main__":

    demo_app()
