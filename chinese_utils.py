
"""
LinguaDaily
Traditional Chinese Conversion Utility V01

功能：
1. 簡體中文轉換為台灣繁體中文
2. 補充台灣慣用詞彙
3. 保留英文及越南文
4. 提供全系統共用轉換函式
"""

from opencc import OpenCC


# 初始化 OpenCC
converter = OpenCC("s2twp")


# LinguaDaily 台灣慣用詞彙補充
TAIWAN_TERMS = {
    "新聞報道": "新聞報導"
}


def to_traditional_chinese(text):
    """
    將中文文字轉換為台灣繁體中文。
    """

    if text is None:
        return ""

    if not isinstance(text, str):
        return text

    if not text.strip():
        return text

    # OpenCC 繁體中文轉換
    result = converter.convert(text)

    # 台灣慣用詞彙補充
    for original, replacement in TAIWAN_TERMS.items():

        result = result.replace(
            original,
            replacement
        )

    return result


if __name__ == "__main__":

    samples = [
        "简体中文",
        "学习语言",
        "软件开发",
        "网络信息",
        "新闻报道",
        "经济发展",
        "环境保护",
        "English",
        "Tiếng Việt",
        "Tương lai của du lịch bền vững"
    ]

    print("=" * 65)
    print("LinguaDaily Traditional Chinese Utility V01")
    print("=" * 65)

    for sample in samples:

        print(
            f"{sample} → "
            f"{to_traditional_chinese(sample)}"
        )

    print("=" * 65)
