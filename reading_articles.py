
# -*- coding: utf-8 -*-

"""
LinguaDaily
STEP 28.9.2
雙語分級閱讀文章資料模組

English: 3 articles
Vietnamese: 3 articles
"""

READING_ARTICLES = [

    # =====================================
    # English - Beginner
    # =====================================

    {
        "id": "en_001",
        "title": "A Little Joy in Everyday Life",
        "title_zh": "日常生活中的小確幸",
        "language": "English",
        "difficulty_level": "初級",
        "category": "生活文化",

        "content": (
            "Happiness can be found in the little "
            "things we do every day. I like to wake "
            "up early and open my window. The morning "
            "air makes me feel fresh and happy.\n\n"

            "After breakfast, I walk to school and "
            "listen to my favorite music. Sometimes "
            "I meet my friends and we talk about "
            "our plans for the day.\n\n"

            "In the evening, I read a book or spend "
            "time with my family. These simple moments "
            "help me relax. Life does not need to be "
            "perfect. We can find joy in small things "
            "and enjoy each day."
        )
    },

    # =====================================
    # English - Intermediate
    # =====================================

    {
        "id": "en_002",
        "title": "Fashion and Sustainable Living",
        "title_zh": "時尚與永續生活",
        "language": "English",
        "difficulty_level": "中級",
        "category": "時尚設計",

        "content": (
            "Fashion is more than the clothes we wear. "
            "It also reflects our values, personalities, "
            "and daily choices. As people become more "
            "aware of environmental problems, sustainable "
            "fashion is receiving greater attention.\n\n"

            "The production of clothing requires water, "
            "energy, and raw materials. When consumers "
            "purchase more clothes than they need, "
            "unwanted garments may eventually become "
            "textile waste. This creates additional "
            "pressure on the environment.\n\n"

            "There are many ways to develop more "
            "responsible shopping habits. Consumers can "
            "choose durable products, repair damaged "
            "clothing, or purchase second-hand items. "
            "Fashion brands can also improve their "
            "production processes and provide clearer "
            "information about materials.\n\n"

            "Sustainable living does not mean giving up "
            "personal style. Instead, it encourages us "
            "to make thoughtful decisions. By combining "
            "creativity with environmental responsibility, "
            "we can enjoy fashion while reducing its "
            "negative impact on the planet."
        )
    },

    # =====================================
    # English - Advanced
    # =====================================

    {
        "id": "en_003",
        "title": "How Technology Shapes Our Future",
        "title_zh": "科技如何塑造未來",
        "language": "English",
        "difficulty_level": "高級",
        "category": "科技新知",

        "content": (
            "Technological innovation continues to "
            "reshape the way societies communicate, "
            "learn, and develop. Artificial intelligence, "
            "automation, and digital infrastructure "
            "are transforming industries that once "
            "depended primarily on traditional methods.\n\n"

            "In education, intelligent systems can "
            "provide personalized learning experiences "
            "by analyzing individual preferences and "
            "academic performance. These applications "
            "may improve accessibility and enable "
            "students to develop knowledge at a pace "
            "that corresponds to their abilities. "
            "Nevertheless, technological dependence "
            "also raises questions about privacy, "
            "information security, and educational "
            "inequality.\n\n"

            "Businesses are increasingly integrating "
            "automation into their operations to "
            "improve productivity and reduce repetitive "
            "tasks. Although these developments can "
            "generate economic opportunities, they "
            "may also require employees to acquire "
            "new competencies. Organizations must "
            "therefore invest in professional development "
            "and establish strategies that support "
            "workers during technological transitions.\n\n"

            "Another significant challenge concerns "
            "the ethical implementation of emerging "
            "technologies. Algorithms may reproduce "
            "existing social inequalities when their "
            "training data contains systematic biases. "
            "Transparent decision-making processes and "
            "appropriate regulation are essential to "
            "ensure accountability.\n\n"

            "Ultimately, the future of technology "
            "depends not only on scientific advancement "
            "but also on collective responsibility. "
            "Governments, educational institutions, "
            "businesses, and individuals must collaborate "
            "to balance innovation with sustainability, "
            "human dignity, and social inclusion. "
            "Technological progress becomes meaningful "
            "when its benefits are accessible to "
            "different communities and contribute to "
            "long-term improvements in human well-being."
        )
    },

    # =====================================
    # Vietnamese - Beginner
    # =====================================

    {
        "id": "vi_001",
        "title": "Một ngày ở Việt Nam",
        "title_zh": "在越南的一天",
        "language": "Vietnamese",
        "difficulty_level": "初級",
        "category": "生活文化",

        "content": (
            "Mỗi buổi sáng, tôi thức dậy sớm "
            "và đi chợ cùng mẹ. Ở chợ có nhiều "
            "rau, trái cây và hoa. Mẹ mua thức "
            "ăn cho cả gia đình.\n\n"

            "Sau đó, tôi ăn sáng và uống một "
            "ly nước. Tôi thích ăn bánh mì "
            "vì bánh mì rất ngon.\n\n"

            "Buổi chiều, tôi gặp bạn bè và "
            "đi dạo trong công viên. Chúng tôi "
            "nói chuyện và chụp ảnh.\n\n"

            "Buổi tối, cả gia đình ăn cơm "
            "cùng nhau. Tôi cảm thấy rất vui "
            "khi được ở bên những người "
            "mình yêu thương."
        )
    },

    # =====================================
    # Vietnamese - Intermediate
    # =====================================

    {
        "id": "vi_002",
        "title": "Vẻ đẹp của áo dài Việt Nam",
        "title_zh": "越南奧黛之美",
        "language": "Vietnamese",
        "difficulty_level": "中級",
        "category": "時尚設計",

        "content": (
            "Áo dài là một nét đẹp đặc biệt "
            "trong văn hóa Việt Nam. Trang phục "
            "này thường được mặc trong những "
            "dịp quan trọng như lễ cưới, lễ tốt "
            "nghiệp và các ngày lễ truyền thống.\n\n"

            "Áo dài có thiết kế thanh lịch với "
            "hai tà áo dài và quần dài. Màu sắc, "
            "chất liệu và họa tiết có thể thay "
            "đổi tùy theo sở thích của người mặc. "
            "Mỗi bộ áo dài đều có thể thể hiện "
            "một phong cách riêng.\n\n"

            "Ngày nay, nhiều nhà thiết kế kết "
            "hợp các yếu tố truyền thống với "
            "xu hướng thời trang hiện đại. "
            "Họ sử dụng chất liệu mới, màu sắc "
            "sáng tạo và những đường cắt phù hợp "
            "với cuộc sống hằng ngày.\n\n"

            "Áo dài không chỉ là một loại trang "
            "phục mà còn là biểu tượng văn hóa. "
            "Việc gìn giữ và phát triển áo dài "
            "giúp thế hệ trẻ hiểu thêm về bản sắc "
            "dân tộc và giới thiệu vẻ đẹp Việt Nam "
            "đến bạn bè quốc tế."
        )
    },

    # =====================================
    # Vietnamese - Advanced
    # =====================================

    {
        "id": "vi_003",
        "title": "Tương lai của du lịch bền vững",
        "title_zh": "永續旅遊的未來",
        "language": "Vietnamese",
        "difficulty_level": "高級",
        "category": "旅遊探索",

        "content": (
            "Du lịch bền vững đang trở thành "
            "một xu hướng quan trọng trong quá "
            "trình phát triển kinh tế và bảo vệ "
            "môi trường. Thay vì chỉ tập trung "
            "vào lợi nhuận, mô hình du lịch này "
            "hướng đến sự cân bằng giữa lợi ích "
            "kinh tế, trách nhiệm xã hội và "
            "việc bảo tồn tài nguyên thiên nhiên.\n\n"

            "Tại Việt Nam, nhiều địa phương có "
            "tiềm năng phát triển du lịch sinh "
            "thái nhờ cảnh quan đa dạng, hệ sinh "
            "thái phong phú và những giá trị văn "
            "hóa truyền thống. Tuy nhiên, sự gia "
            "tăng nhanh chóng của lượng khách "
            "du lịch có thể gây áp lực lên cơ "
            "sở hạ tầng và môi trường tự nhiên.\n\n"

            "Để giải quyết những thách thức này, "
            "các doanh nghiệp cần xây dựng chiến "
            "lược phát triển dài hạn, giảm thiểu "
            "chất thải và sử dụng tài nguyên "
            "một cách hiệu quả. Đồng thời, việc "
            "hợp tác với cộng đồng địa phương "
            "có thể tạo ra cơ hội việc làm và "
            "góp phần duy trì các giá trị văn hóa.\n\n"

            "Công nghệ cũng đóng vai trò quan "
            "trọng trong quá trình chuyển đổi "
            "sang mô hình du lịch có trách nhiệm. "
            "Các nền tảng kỹ thuật số có thể "
            "cung cấp thông tin về những lựa chọn "
            "thân thiện với môi trường, hỗ trợ "
            "quản lý lượng khách và nâng cao "
            "nhận thức của người tiêu dùng.\n\n"

            "Trong tương lai, sự phát triển "
            "bền vững của ngành du lịch phụ "
            "thuộc vào khả năng phối hợp giữa "
            "chính quyền, doanh nghiệp, cộng đồng "
            "và du khách. Những quyết định có "
            "trách nhiệm hôm nay sẽ góp phần "
            "bảo vệ tài nguyên và tạo ra giá trị "
            "lâu dài cho các thế hệ mai sau."
        )
    }

]


# =========================================
# 建立正式閱讀文章資料
# =========================================

def get_reading_articles(language=None):

    articles = []

    for item in READING_ARTICLES:

        article = item.copy()

        article["source"] = "LinguaDaily Original"
        article["url"] = ""
        article["content_authorized"] = True
        article["summary"] = (
            article["content"].split("\n\n")[0]
        )

        if language not in (
            None, "全部", "不限", "All"
        ):
            if article["language"] != language:
                continue

        articles.append(article)

    return articles


# =========================================
# 依照文章 ID 取得文章
# =========================================

def get_reading_article(article_id):

    for article in get_reading_articles():

        if article["id"] == article_id:
            return article

    return None


# =========================================
# 自動測試
# =========================================

def run_tests():

    articles = get_reading_articles()

    assert len(articles) == 6
    print("[PASS] 01 - 共六篇閱讀文章")

    english = get_reading_articles("English")

    assert len(english) == 3
    print("[PASS] 02 - 英文三篇")

    vietnamese = get_reading_articles("Vietnamese")

    assert len(vietnamese) == 3
    print("[PASS] 03 - 越南文三篇")

    expected_levels = {"初級", "中級", "高級"}

    assert {
        a["difficulty_level"] for a in english
    } == expected_levels
    print("[PASS] 04 - 英文分級完整")

    assert {
        a["difficulty_level"] for a in vietnamese
    } == expected_levels
    print("[PASS] 05 - 越南文分級完整")

    assert len({
        a["id"] for a in articles
    }) == 6
    print("[PASS] 06 - 文章 ID 不重複")

    assert len({
        a["title"] for a in articles
    }) == 6
    print("[PASS] 07 - 文章標題不重複")

    assert all(
        a["content_authorized"] is True
        for a in articles
    )
    print("[PASS] 08 - 原創全文授權")

    assert all(
        a["content"].strip()
        for a in articles
    )
    print("[PASS] 09 - 全文內容完整")

    assert all(
        a["summary"].strip()
        for a in articles
    )
    print("[PASS] 10 - 摘要內容完整")

    assert get_reading_article(
        "en_001"
    )["language"] == "English"
    print("[PASS] 11 - 英文文章查詢")

    assert get_reading_article(
        "vi_003"
    )["language"] == "Vietnamese"
    print("[PASS] 12 - 越南文文章查詢")

    assert get_reading_article(
        "invalid"
    ) is None
    print("[PASS] 13 - 無效 ID 處理")

    assert get_reading_articles(
        "invalid"
    ) == []
    print("[PASS] 14 - 無效語言處理")

    copied = get_reading_articles()
    copied[0]["title"] = "Test"

    assert (
        get_reading_articles()[0]["title"]
        != "Test"
    )
    print("[PASS] 15 - 原始資料保護")

    print("\n" + "=" * 50)
    print("閱讀文章資料模組：15/15 測試通過")
    print("=" * 50)

    for article in articles:

        print(
            article["id"],
            "|",
            article["language"],
            "|",
            article["difficulty_level"],
            "|",
            article["title"]
        )


if __name__ == "__main__":
    run_tests()
