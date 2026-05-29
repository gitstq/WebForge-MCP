"""
分析器测试模块 - 测试网站分析引擎的核心功能

使用unittest标准库，包含mock数据，不依赖网络。
"""

import unittest
from unittest.mock import patch, MagicMock

from webforge_mcp.analyzer import (
    AnalysisReport,
    WebsiteAnalyzer,
    analyze_html,
)
from webforge_mcp.utils import extract_meta, extract_links, extract_forms, extract_scripts


# ============================================================
# Mock HTML 数据
# ============================================================

MOCK_HTML_SIMPLE = """\
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="description" content="这是一个测试网站">
    <meta name="keywords" content="测试, 网站, MCP">
    <title>测试网站 - 首页</title>
    <script src="/static/app.js"></script>
</head>
<body>
    <h1>欢迎来到测试网站</h1>
    <p>这是一个用于测试的网页。</p>
    <a href="/about">关于我们</a>
    <a href="https://other-site.com" target="_blank">外部链接</a>
    <a href="#section">锚点链接</a>
    <a href="javascript:void(0)">JS链接</a>
    <img src="/images/logo.png" alt="Logo">
    <img src="/images/banner.jpg" alt="Banner">
    <form action="/api/contact" method="POST">
        <input type="text" name="name" placeholder="姓名">
        <input type="email" name="email" placeholder="邮箱">
        <button type="submit">提交</button>
    </form>
</body>
</html>
"""

MOCK_HTML_WITH_API = """\
<!DOCTYPE html>
<html>
<head>
    <title>API测试网站</title>
    <script>
        fetch('/api/users').then(r => r.json());
        fetch('/api/posts', { method: 'POST', body: JSON.stringify({title: 'test'}) });
        axios.get('/api/v1/data');
    </script>
</head>
<body>
    <form action="/api/login" method="POST">
        <input type="text" name="username" placeholder="用户名">
        <input type="password" name="password" placeholder="密码">
    </form>
</body>
</html>
"""

MOCK_HTML_REACT = """\
<!DOCTYPE html>
<html>
<head>
    <title>React应用</title>
    <script src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
    <script src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>
    <script src="/static/app.js"></script>
</head>
<body>
    <div id="root"></div>
</body>
</html>
"""

MOCK_HTML_WITH_STRUCTURED_DATA = """\
<!DOCTYPE html>
<html>
<head>
    <title>结构化数据测试</title>
    <script type="application/ld+json">
    {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": "测试网站",
        "url": "https://example.com"
    }
    </script>
    <div data-user-id="123" data-role="admin">内容</div>
</head>
<body></body>
</html>
"""


class TestAnalysisReport(unittest.TestCase):
    """测试分析报告数据类"""

    def test_default_values(self):
        """测试默认值"""
        report = AnalysisReport()
        self.assertEqual(report.url, "")
        self.assertEqual(report.domain, "")
        self.assertEqual(report.title, "")
        self.assertEqual(report.links, [])
        self.assertEqual(report.forms, [])
        self.assertEqual(report.api_endpoints, [])
        self.assertEqual(report.tech_stack, [])
        self.assertEqual(report.errors, [])

    def test_to_dict(self):
        """测试转换为字典"""
        report = AnalysisReport(
            url="https://example.com",
            domain="example.com",
            title="测试",
        )
        d = report.to_dict()
        self.assertIsInstance(d, dict)
        self.assertEqual(d["url"], "https://example.com")
        self.assertEqual(d["title"], "测试")
        self.assertIn("timestamp", d)
        self.assertIn("stats", d)
        self.assertIn("errors", d)


class TestHTMLParsing(unittest.TestCase):
    """测试HTML解析功能"""

    def test_extract_meta(self):
        """测试meta信息提取"""
        meta = extract_meta(MOCK_HTML_SIMPLE)
        self.assertEqual(meta["title"], "测试网站 - 首页")
        self.assertEqual(meta["description"], "这是一个测试网站")
        self.assertEqual(meta["keywords"], "测试, 网站, MCP")
        self.assertEqual(meta["charset"], "UTF-8")

    def test_extract_links(self):
        """测试链接提取"""
        links = extract_links(MOCK_HTML_SIMPLE, "https://example.com")
        self.assertEqual(len(links), 2)  # 排除锚点和javascript链接
        # 第一个链接应该是关于页面（内部链接）
        self.assertEqual(links[0]["href"], "https://example.com/about")
        # 第二个链接是外部链接
        self.assertEqual(links[1]["href"], "https://other-site.com")

    def test_extract_links_exclude_anchor_and_js(self):
        """测试链接提取排除锚点和javascript链接"""
        links = extract_links(MOCK_HTML_SIMPLE, "https://example.com")
        hrefs = [l["href"] for l in links]
        self.assertNotIn("#section", hrefs)
        self.assertNotIn("javascript:void(0)", hrefs)

    def test_extract_forms(self):
        """测试表单提取"""
        forms = extract_forms(MOCK_HTML_SIMPLE)
        self.assertEqual(len(forms), 1)
        form = forms[0]
        self.assertEqual(form["action"], "/api/contact")
        self.assertEqual(form["method"], "POST")
        self.assertGreaterEqual(len(form["inputs"]), 2)
        self.assertEqual(form["inputs"][0]["name"], "name")
        self.assertEqual(form["inputs"][1]["name"], "email")

    def test_extract_scripts(self):
        """测试脚本提取"""
        scripts = extract_scripts(MOCK_HTML_SIMPLE)
        self.assertEqual(len(scripts), 1)
        self.assertEqual(scripts[0]["src"], "/static/app.js")


class TestWebsiteAnalyzer(unittest.TestCase):
    """测试网站分析器"""

    def test_analyze_html_simple(self):
        """测试简单HTML分析"""
        analyzer = WebsiteAnalyzer()
        report = analyzer.analyze_html(MOCK_HTML_SIMPLE, "https://example.com")

        self.assertEqual(report.url, "https://example.com")
        self.assertEqual(report.domain, "example.com")
        self.assertEqual(report.title, "测试网站 - 首页")
        self.assertEqual(report.description, "这是一个测试网站")
        self.assertGreater(len(report.links), 0)
        self.assertEqual(len(report.forms), 1)
        self.assertGreater(len(report.images), 0)

    def test_analyze_html_with_api(self):
        """测试包含API的HTML分析"""
        analyzer = WebsiteAnalyzer()
        report = analyzer.analyze_html(MOCK_HTML_WITH_API, "https://example.com")

        self.assertGreater(len(report.api_endpoints), 0)
        # 检查是否检测到API端点
        endpoint_paths = [ep["path"] for ep in report.api_endpoints]
        self.assertTrue(
            any("/api/" in path for path in endpoint_paths),
            "应该检测到API端点"
        )

    def test_analyze_html_react_detection(self):
        """测试React技术栈检测"""
        analyzer = WebsiteAnalyzer()
        report = analyzer.analyze_html(MOCK_HTML_REACT, "https://example.com")

        self.assertIn("React", report.tech_stack)

    def test_analyze_html_structured_data(self):
        """测试结构化数据检测"""
        analyzer = WebsiteAnalyzer()
        report = analyzer.analyze_html(MOCK_HTML_WITH_STRUCTURED_DATA, "https://example.com")

        self.assertGreater(len(report.data_patterns), 0)
        pattern_types = [p["type"] for p in report.data_patterns]
        self.assertIn("structured_data", pattern_types)
        self.assertIn("data_attributes", pattern_types)

    def test_analyze_html_stats(self):
        """测试统计信息"""
        analyzer = WebsiteAnalyzer()
        report = analyzer.analyze_html(MOCK_HTML_SIMPLE, "https://example.com")

        self.assertIn("html_length", report.stats)
        self.assertIn("links_total", report.stats)
        self.assertIn("forms_count", report.stats)
        self.assertIn("scripts_count", report.stats)
        self.assertIn("images_count", report.stats)
        self.assertGreater(report.stats["html_length"], 0)
        self.assertGreater(report.stats["images_count"], 0)

    def test_analyze_html_internal_external_links(self):
        """测试内外部链接分类"""
        analyzer = WebsiteAnalyzer()
        report = analyzer.analyze_html(MOCK_HTML_SIMPLE, "https://example.com")

        self.assertGreater(len(report.internal_links), 0)
        self.assertGreater(len(report.external_links), 0)

    def test_analyze_invalid_url(self):
        """测试无效URL分析"""
        analyzer = WebsiteAnalyzer()
        # analyze方法会尝试获取URL，这里只测试analyze_html
        report = analyzer.analyze_html("<html></html>", "not-a-valid-url")
        # 即使URL格式不正确，analyze_html也应该能工作
        self.assertIsInstance(report, AnalysisReport)

    def test_analyze_empty_html(self):
        """测试空HTML分析"""
        analyzer = WebsiteAnalyzer()
        report = analyzer.analyze_html("", "https://example.com")

        self.assertEqual(report.title, "")
        self.assertEqual(report.links, [])
        self.assertEqual(report.forms, [])

    def test_analyze_html_with_forms_api(self):
        """测试表单中的API端点检测"""
        analyzer = WebsiteAnalyzer()
        report = analyzer.analyze_html(MOCK_HTML_WITH_API, "https://example.com")

        # 表单action中包含/api/应该被检测为API端点
        form_endpoints = [
            ep for ep in report.api_endpoints
            if ep.get("source") == "form"
        ]
        self.assertGreater(len(form_endpoints), 0)


class TestConvenienceFunctions(unittest.TestCase):
    """测试便捷函数"""

    def test_analyze_html_function(self):
        """测试analyze_html便捷函数"""
        report = analyze_html(MOCK_HTML_SIMPLE, "https://example.com")
        self.assertIsInstance(report, AnalysisReport)
        self.assertEqual(report.title, "测试网站 - 首页")


class TestAnalyzerEdgeCases(unittest.TestCase):
    """测试分析器的边界情况"""

    def test_malformed_html(self):
        """测试格式错误的HTML"""
        analyzer = WebsiteAnalyzer()
        report = analyzer.analyze_html(
            "<html><head><title>测试</title><body><p>未关闭标签",
            "https://example.com"
        )
        self.assertIsInstance(report, AnalysisReport)
        self.assertEqual(report.title, "测试")

    def test_html_with_special_chars(self):
        """测试包含特殊字符的HTML"""
        html = """\
        <html><head><title>测试 &amp; 特殊字符 &lt;HTML&gt;</title></head>
        <body><p>内容包含 "引号" 和 '单引号'</p></body></html>
        """
        analyzer = WebsiteAnalyzer()
        report = analyzer.analyze_html(html, "https://example.com")
        self.assertIn("测试", report.title)

    def test_html_with_many_links(self):
        """测试包含大量链接的HTML"""
        links_html = "<html><head><title>链接测试</title></head><body>"
        for i in range(100):
            links_html += f'<a href="/page/{i}">页面{i}</a>\n'
        links_html += "</body></html>"

        analyzer = WebsiteAnalyzer()
        report = analyzer.analyze_html(links_html, "https://example.com")
        self.assertEqual(len(report.links), 100)
        self.assertEqual(len(report.internal_links), 100)


if __name__ == "__main__":
    unittest.main()
