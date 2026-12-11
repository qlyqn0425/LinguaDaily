
# ==================================================
# LinguaDaily V08
# Shared UI Theme Module
# 共用品牌視覺管理模組
# ==================================================

import base64
from pathlib import Path
from html import escape

import streamlit as st


BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"

CSS_FILE = ASSETS_DIR / "style.css"
LOGO_FILE = ASSETS_DIR / "logo.svg"
ICON_FILE = ASSETS_DIR / "logo_icon.svg"


# ==================================================
# 1. 品牌基本資料
# ==================================================

BRAND_NAME = "LinguaDaily"

BRAND_TAGLINE = "Learn a little. Grow every day."

BRAND_DESCRIPTION = (
    "每天學一點，讓語言成為生活的一部分。"
)

BRAND_VERSION = "V08"

BRAND_COLORS = {
    "brown": "#5B3922",
    "orange": "#E76F51",
    "yellow": "#F6C453",
    "red": "#C45A49",
    "earth": "#EBD8C4",
    "ivory": "#FFF8F0",
    "primary": "#B94F36",
    "muted": "#89634D"
}


PAGE_LABELS = {
    "📰 新聞學習": "Discover",
    "📚 我的單字庫": "Vocabulary",
    "📝 單字測驗": "Practice",
    "🌱 雙語閱讀練習": "Reading Lab",
    "📊 我的學習旅程": "My Journey"
}


# ==================================================
# 2. 安全 HTML 顯示
# ==================================================

def render_html(html_content):
    """避免 HTML 縮排被解析成程式碼區塊。"""

    cleaned_html = "\n".join(
        line.strip()
        for line in html_content.splitlines()
        if line.strip()
    )

    st.markdown(
        cleaned_html,
        unsafe_allow_html=True
    )


# ==================================================
# 3. 載入品牌 CSS
# ==================================================

def apply_brand_theme():
    """載入共用 CSS 樣式。"""

    if not CSS_FILE.is_file():
        st.warning("找不到品牌 CSS 樣式檔案。")
        return False

    try:
        css = CSS_FILE.read_text(
            encoding="utf-8-sig"
        )

        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True
        )

        return True

    except (OSError, UnicodeError) as error:
        st.warning(f"品牌樣式載入失敗：{error}")
        return False


# ==================================================
# 4. 載入 SVG 素材
# ==================================================

def get_svg_data_uri(file_path):
    """將本機 SVG 轉換為網頁可使用的資料網址。"""

    path = Path(file_path)

    if not path.is_file():
        return None

    try:
        encoded = base64.b64encode(
            path.read_bytes()
        ).decode("ascii")

        return (
            "data:image/svg+xml;base64,"
            + encoded
        )

    except OSError:
        return None


# ==================================================
# 5. 側邊欄品牌 LOGO
# ==================================================

def show_sidebar_brand():
    """顯示品牌 LOGO 與品牌標語。"""

    logo_uri = get_svg_data_uri(LOGO_FILE)

    if logo_uri is None:

        st.sidebar.title(BRAND_NAME)
        st.sidebar.caption(BRAND_TAGLINE)

        return False

    with st.sidebar:

        render_html(
            f"""
            <div class="ld-brand"
                 style="padding:0 0 6px;">
            <img
                src="{logo_uri}"
                alt="LinguaDaily"
                style="max-width:180px;"
            >
            <div class="ld-brand-caption">
                YOUR DAILY LEARNING SPACE
            </div>
            </div>
            """
        )

    return True


# ==================================================
# 6. 雙語導覽名稱
# ==================================================

def format_page_label(page):
    """保留原本頁面值，只修改顯示名稱。"""

    english = PAGE_LABELS.get(page, "")

    if english:
        return f"{page} · {english}"

    return page


# ==================================================
# 7. 首頁主視覺
# ==================================================

def show_hero(
    title="Discover your",
    accent="world.",
    description="透過每日新聞，探索世界與語言。",
    eyebrow="THE DAILY LANGUAGE EDITION"
):
    """顯示品牌首頁主視覺。"""

    render_html(
        f"""
        <div class="ld-hero">
        <div class="ld-eyebrow">
            {escape(str(eyebrow))}
        </div>
        <div class="ld-hero-title">
            {escape(str(title))}
            <em>{escape(str(accent))}</em>
        </div>
        <div class="ld-hero-description">
            {escape(str(description))}<br>
            {escape(BRAND_TAGLINE)}
        </div>
        </div>
        """
    )


# ==================================================
# 8. 雙語章節標題
# ==================================================

def show_section_title(chinese, english=""):
    """顯示統一格式的雙語章節標題。"""

    render_html(
        f"""
        <div class="ld-section">
        <div class="ld-section-en">
            {escape(str(english))}
        </div>
        <div class="ld-section-title">
            {escape(str(chinese))}
        </div>
        </div>
        """
    )


# ==================================================
# 9. 語言與難度標籤
# ==================================================

def build_tag_html(text, tag_type="default"):
    """產生安全的品牌標籤 HTML。"""

    allowed_types = {
        "english",
        "vietnamese",
        "beginner",
        "intermediate",
        "advanced",
        "default"
    }

    if tag_type not in allowed_types:
        tag_type = "default"

    safe_text = escape(str(text))

    return (
        f'<span class="ld-tag '
        f'ld-tag-{tag_type}">'
        f'{safe_text}</span>'
    )


def show_article_tags(
    language,
    level,
    category
):
    """顯示文章語言、難度與主題。"""

    language_types = {
        "English": "english",
        "Vietnamese": "vietnamese"
    }

    level_types = {
        "初級": "beginner",
        "中級": "intermediate",
        "高級": "advanced"
    }

    tags = [
        build_tag_html(
            language,
            language_types.get(
                language,
                "default"
            )
        ),
        build_tag_html(
            level,
            level_types.get(
                level,
                "default"
            )
        ),
        build_tag_html(
            category,
            "beginner"
        )
    ]

    render_html("".join(tags))


# ==================================================
# 10. 學習數據卡片
# ==================================================

def show_learning_metrics(
    readings=0,
    vocabulary=0,
    streak=0,
    accuracy=None
):
    """顯示四個共用學習數據卡片。"""

    if accuracy is None:
        accuracy_text = "尚無紀錄"
    else:
        accuracy_text = f"{accuracy:.0f}%"

    metrics = [
        (
            "今日閱讀",
            f"{readings} 篇",
            "#E76F51"
        ),
        (
            "收藏詞彙",
            f"{vocabulary} 個",
            "#D99832"
        ),
        (
            "連續學習",
            f"{streak} 天",
            "#C45A49"
        ),
        (
            "測驗正確率",
            accuracy_text,
            "#89634D"
        )
    ]

    columns = st.columns(4)

    for column, metric in zip(
        columns,
        metrics
    ):

        label, value, color = metric

        with column:

            render_html(
                f"""
                <div style="
                    background:#FFFFFF;
                    border:1px solid #E8D5C2;
                    border-top:4px solid {color};
                    border-radius:16px;
                    padding:20px;
                    min-height:115px;
                    box-shadow:0 4px 18px
                    rgba(91,57,34,0.06);
                ">
                <div style="
                    font-size:14px;
                    color:#89634D;
                ">
                    {escape(label)}
                </div>
                <div style="
                    font-size:clamp(18px,2vw,30px);
                    font-weight:700;
                    color:#5B3922;
                    margin-top:12px;
                    overflow-wrap:anywhere;
                ">
                    {escape(value)}
                </div>
                </div>
                """
            )


# ==================================================
# 11. 品牌頁尾
# ==================================================

def show_brand_footer():
    """顯示統一品牌頁尾。"""

    render_html(
        f"""
        <div class="ld-footer">
        <strong>{BRAND_NAME}</strong><br>
        {BRAND_TAGLINE}<br>
        {BRAND_DESCRIPTION}<br>
        {BRAND_VERSION} · Warm Editorial
        </div>
        """
    )


# ==================================================
# 12. 自動測試
# ==================================================

def run_tests():

    tests = [
        (
            "品牌名稱",
            BRAND_NAME == "LinguaDaily"
        ),
        (
            "品牌版本",
            BRAND_VERSION == "V08"
        ),
        (
            "CSS 檔案存在",
            CSS_FILE.is_file()
        ),
        (
            "完整 LOGO 存在",
            LOGO_FILE.is_file()
        ),
        (
            "獨立圖形存在",
            ICON_FILE.is_file()
        ),
        (
            "LOGO 編碼",
            (
                get_svg_data_uri(LOGO_FILE)
                or ""
            ).startswith(
                "data:image/svg+xml;base64,"
            )
        ),
        (
            "不存在的素材",
            get_svg_data_uri(
                ASSETS_DIR / "__missing__.svg"
            ) is None
        ),
        (
            "五大頁面名稱",
            len(PAGE_LABELS) == 5
        ),
        (
            "雙語導覽",
            "Discover" in format_page_label(
                "📰 新聞學習"
            )
        ),
        (
            "保留未知頁面名稱",
            format_page_label("Test") == "Test"
        ),
        (
            "英文標籤",
            "ld-tag-english" in build_tag_html(
                "English",
                "english"
            )
        ),
        (
            "越南語標籤",
            "ld-tag-vietnamese" in build_tag_html(
                "Vietnamese",
                "vietnamese"
            )
        ),
        (
            "HTML 安全轉義",
            "&lt;script&gt;" in build_tag_html(
                "<script>"
            )
        ),
        (
            "不合法標籤類型",
            "ld-tag-default" in build_tag_html(
                "Test",
                "invalid"
            )
        ),
        (
            "品牌主色",
            BRAND_COLORS["primary"] == "#B94F36"
        )
    ]

    passed = 0

    print("=" * 50)
    print("LinguaDaily UI Theme Tests")
    print("=" * 50)

    for name, result in tests:

        if result:
            print(f"[PASS] {name}")
            passed += 1
        else:
            print(f"[FAIL] {name}")

    print("=" * 50)
    print(f"測試結果：{passed}/{len(tests)}")
    print("=" * 50)

    if passed != len(tests):
        raise AssertionError(
            "部分 UI 模組測試未通過"
        )

    return True


if __name__ == "__main__":
    run_tests()
