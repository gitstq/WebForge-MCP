"""
工具函数测试模块 - 测试utils.py中的核心工具函数

使用unittest标准库，包含mock数据，不依赖网络。
"""

import json
import os
import tempfile
import unittest
from pathlib import Path

from webforge_mcp.utils import (
    clean_html,
    detect_tech_stack,
    extract_domain,
    extract_base_url,
    extract_forms,
    extract_links,
    extract_meta,
    extract_scripts,
    extract_tags,
    format_json,
    is_same_domain,
    normalize_url,
    read_file,
    resolve_url,
    sanitize_filename,
    snake_to_camel,
    snake_to_pascal,
    truncate_text,
    validate_json,
    validate_url,
    write_file,
    file_exists,
    get_file_extension,
    load_json_file,
    save_json_file,
    ensure_directory,
)


class TestURLUtils(unittest.TestCase):
    """测试URL处理工具"""

    def test_normalize_url_with_https(self):
        """测试规范化HTTPS URL"""
        self.assertEqual(
            normalize_url("https://example.com"),
            "https://example.com"
        )

    def test_normalize_url_with_http(self):
        """测试规范化HTTP URL"""
        self.assertEqual(
            normalize_url("http://example.com"),
            "http://example.com"
        )

    def test_normalize_url_without_protocol(self):
        """测试无协议前缀的URL"""
        self.assertEqual(
            normalize_url("example.com"),
            "https://example.com"
        )

    def test_normalize_url_with_trailing_slash(self):
        """测试带末尾斜杠的URL"""
        self.assertEqual(
            normalize_url("https://example.com/"),
            "https://example.com"
        )

    def test_normalize_url_with_path(self):
        """测试带路径的URL"""
        self.assertEqual(
            normalize_url("https://example.com/path/"),
            "https://example.com/path"
        )

    def test_normalize_url_strips_whitespace(self):
        """测试去除前后空白"""
        self.assertEqual(
            normalize_url("  https://example.com  "),
            "https://example.com"
        )

    def test_validate_url_valid(self):
        """测试合法URL验证"""
        self.assertTrue(validate_url("https://example.com"))
        self.assertTrue(validate_url("http://example.com/path"))
        self.assertTrue(validate_url("https://sub.example.com"))

    def test_validate_url_invalid(self):
        """测试非法URL验证"""
        self.assertFalse(validate_url(""))
        self.assertFalse(validate_url("not-a-url"))
        self.assertFalse(validate_url("ftp://example.com"))
        self.assertFalse(validate_url("https://"))
        self.assertFalse(validate_url("https://localhost"))

    def test_extract_domain(self):
        """测试域名提取"""
        self.assertEqual(
            extract_domain("https://www.example.com/path"),
            "www.example.com"
        )
        self.assertEqual(
            extract_domain("http://example.com:8080/api"),
            "example.com:8080"
        )

    def test_extract_base_url(self):
        """测试基础URL提取"""
        self.assertEqual(
            extract_base_url("https://www.example.com/path/page"),
            "https://www.example.com"
        )

    def test_resolve_url(self):
        """测试相对URL解析"""
        self.assertEqual(
            resolve_url("https://example.com", "/about"),
            "https://example.com/about"
        )
        self.assertEqual(
            resolve_url("https://example.com/path", "other"),
            "https://example.com/other"
        )
        self.assertEqual(
            resolve_url("https://example.com/path/", "other"),
            "https://example.com/path/other"
        )

    def test_is_same_domain(self):
        """测试同域名判断"""
        self.assertTrue(
            is_same_domain("https://example.com/a", "https://example.com/b")
        )
        self.assertFalse(
            is_same_domain("https://example.com", "https://other.com")
        )
        # 不区分大小写
        self.assertTrue(
            is_same_domain("https://Example.com", "https://example.com")
        )


class TestHTMLParsingUtils(unittest.TestCase):
    """测试HTML解析工具"""

    def test_extract_tags_all(self):
        """测试提取所有标签"""
        html = '<p>段落1</p><p>段落2</p><div>内容</div>'
        tags = extract_tags(html)
        self.assertEqual(len(tags), 3)

    def test_extract_tags_specific(self):
        """测试提取指定标签"""
        html = '<p>段落</p><a href="/link">链接</a><p>另一个段落</p>'
        tags = extract_tags(html, ["p"])
        self.assertEqual(len(tags), 2)

    def test_extract_meta(self):
        """测试meta提取"""
        html = """\
        <html><head>
            <meta charset="UTF-8">
            <meta name="description" content="测试描述">
            <meta name="keywords" content="关键词1, 关键词2">
            <title>测试标题</title>
        </head></html>
        """
        meta = extract_meta(html)
        self.assertEqual(meta["title"], "测试标题")
        self.assertEqual(meta["description"], "测试描述")
        self.assertEqual(meta["keywords"], "关键词1, 关键词2")
        self.assertEqual(meta["charset"], "UTF-8")

    def test_extract_meta_og_tags(self):
        """测试Open Graph meta标签提取"""
        html = """\
        <html><head>
            <meta property="og:title" content="OG标题">
            <meta property="og:description" content="OG描述">
            <meta property="og:type" content="website">
        </head></html>
        """
        meta = extract_meta(html)
        self.assertEqual(meta["og:title"], "OG标题")
        self.assertEqual(meta["og:description"], "OG描述")
        self.assertEqual(meta["og:type"], "website")

    def test_extract_links(self):
        """测试链接提取"""
        html = """\
        <html><body>
            <a href="/page1">页面1</a>
            <a href="https://other.com">外部</a>
            <a href="#anchor">锚点</a>
            <a href="javascript:void(0)">JS</a>
        </body></html>
        """
        links = extract_links(html, "https://example.com")
        self.assertEqual(len(links), 2)  # 排除锚点和JS链接

    def test_extract_forms(self):
        """测试表单提取"""
        html = """\
        <html><body>
            <form action="/submit" method="POST">
                <input type="text" name="field1" placeholder="字段1">
                <input type="email" name="field2">
                <select name="field3"><option>选项</option></select>
            </form>
        </body></html>
        """
        forms = extract_forms(html)
        self.assertEqual(len(forms), 1)
        self.assertEqual(forms[0]["action"], "/submit")
        self.assertEqual(forms[0]["method"], "POST")
        self.assertEqual(len(forms[0]["inputs"]), 3)

    def test_extract_scripts(self):
        """测试脚本提取"""
        html = """\
        <html><head>
            <script src="/app.js"></script>
            <script type="module" src="/module.js"></script>
            <script>var x = 1;</script>
        </head></html>
        """
        scripts = extract_scripts(html)
        self.assertEqual(len(scripts), 3)
        self.assertEqual(scripts[0]["src"], "/app.js")
        self.assertEqual(scripts[1]["type"], "module")

    def test_clean_html(self):
        """测试HTML清洗"""
        html = "<html><!-- 注释 --><body>内容</body></html>"
        cleaned = clean_html(html)
        self.assertNotIn("<!-- 注释 -->", cleaned)
        self.assertIn("内容", cleaned)


class TestTechStackDetection(unittest.TestCase):
    """测试技术栈检测"""

    def test_detect_react(self):
        """测试React检测"""
        html = '<script src="react.production.min.js"></script>'
        scripts = [{"src": "react.production.min.js", "type": "text/javascript"}]
        techs = detect_tech_stack(html, scripts)
        self.assertIn("React", techs)

    def test_detect_vue(self):
        """测试Vue.js检测"""
        html = '<div id="app" v-cloak></div>'
        scripts = [{"src": "vue.js", "type": "text/javascript"}]
        techs = detect_tech_stack(html, scripts)
        self.assertIn("Vue.js", techs)

    def test_detect_angular(self):
        """测试Angular检测"""
        html = '<div ng-app="myApp" ng-controller="myCtrl"></div>'
        techs = detect_tech_stack(html, [])
        self.assertIn("Angular", techs)

    def test_detect_jquery(self):
        """测试jQuery检测"""
        html = '<script src="jquery.min.js"></script>'
        scripts = [{"src": "jquery.min.js", "type": "text/javascript"}]
        techs = detect_tech_stack(html, scripts)
        self.assertIn("jQuery", techs)

    def test_detect_bootstrap(self):
        """测试Bootstrap检测"""
        html = '<link href="bootstrap.min.css" rel="stylesheet">'
        techs = detect_tech_stack(html, [])
        self.assertIn("Bootstrap", techs)

    def test_detect_tailwind(self):
        """测试Tailwind CSS检测"""
        html = '<script src="https://cdn.tailwindcss.com"></script>'
        scripts = [{"src": "https://cdn.tailwindcss.com", "type": "text/javascript"}]
        techs = detect_tech_stack(html, scripts)
        self.assertIn("Tailwind CSS", techs)

    def test_no_tech_detected(self):
        """测试无技术栈检测"""
        html = "<html><body>纯HTML页面</body></html>"
        techs = detect_tech_stack(html, [])
        self.assertEqual(techs, [])

    def test_no_duplicate_techs(self):
        """测试技术栈不重复"""
        html = '<script src="react.min.js"></script><script src="react-dom.min.js"></script>'
        scripts = [
            {"src": "react.min.js", "type": "text/javascript"},
            {"src": "react-dom.min.js", "type": "text/javascript"},
        ]
        techs = detect_tech_stack(html, scripts)
        self.assertEqual(techs.count("React"), 1)


class TestJSONUtils(unittest.TestCase):
    """测试JSON处理工具"""

    def test_format_json(self):
        """测试JSON格式化"""
        data = {"key": "value", "number": 42}
        formatted = format_json(data)
        self.assertIn('"key": "value"', formatted)
        self.assertIn('"number": 42', formatted)

    def test_format_json_chinese(self):
        """测试JSON格式化中文"""
        data = {"名称": "测试"}
        formatted = format_json(data, ensure_ascii=False)
        self.assertIn("测试", formatted)

    def test_validate_json_valid(self):
        """测试合法JSON验证"""
        is_valid, data, error = validate_json('{"key": "value"}')
        self.assertTrue(is_valid)
        self.assertEqual(data, {"key": "value"})
        self.assertEqual(error, "")

    def test_validate_json_invalid(self):
        """测试非法JSON验证"""
        is_valid, data, error = validate_json("{invalid}")
        self.assertFalse(is_valid)
        self.assertIsNone(data)
        self.assertGreater(len(error), 0)

    def test_validate_json_empty(self):
        """测试空字符串JSON验证"""
        is_valid, data, error = validate_json("")
        self.assertFalse(is_valid)

    def test_save_and_load_json_file(self):
        """测试JSON文件保存和加载"""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "test.json")
            data = {"test": "data", "number": 123}

            save_json_file(data, filepath)
            loaded = load_json_file(filepath)

            self.assertEqual(loaded, data)


class TestFileUtils(unittest.TestCase):
    """测试文件操作工具"""

    def test_ensure_directory(self):
        """测试目录创建"""
        with tempfile.TemporaryDirectory() as tmpdir:
            new_dir = os.path.join(tmpdir, "sub", "dir")
            result = ensure_directory(new_dir)
            self.assertTrue(os.path.isdir(new_dir))
            self.assertIsInstance(result, Path)

    def test_write_and_read_file(self):
        """测试文件写入和读取"""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "test.txt")
            content = "测试内容\n第二行"

            result = write_file(filepath, content)
            self.assertTrue(os.path.exists(filepath))

            read_content = read_file(filepath)
            self.assertEqual(read_content, content)

    def test_write_file_creates_parent_dirs(self):
        """测试写入文件时自动创建父目录"""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "a", "b", "test.txt")
            write_file(filepath, "content")
            self.assertTrue(os.path.exists(filepath))

    def test_file_exists(self):
        """测试文件存在检查"""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "exists.txt")
            write_file(filepath, "content")
            self.assertTrue(file_exists(filepath))
            self.assertFalse(file_exists(os.path.join(tmpdir, "no.txt")))

    def test_get_file_extension(self):
        """测试文件扩展名获取"""
        self.assertEqual(get_file_extension("test.py"), "py")
        self.assertEqual(get_file_extension("test.ts"), "ts")
        self.assertEqual(get_file_extension("test.JSON"), "json")
        self.assertEqual(get_file_extension("noext"), "")


class TestTextUtils(unittest.TestCase):
    """测试文本处理工具"""

    def test_truncate_text_short(self):
        """测试短文本不截断"""
        self.assertEqual(truncate_text("短文本", 100), "短文本")

    def test_truncate_text_long(self):
        """测试长文本截断"""
        result = truncate_text("这是一段很长的文本内容", 10)
        self.assertEqual(len(result), 10)
        self.assertTrue(result.endswith("..."))

    def test_truncate_text_custom_suffix(self):
        """测试自定义截断后缀"""
        result = truncate_text("很长的文本内容", 5, suffix="~")
        self.assertTrue(result.endswith("~"))

    def test_snake_to_camel(self):
        """测试snake_case转camelCase"""
        self.assertEqual(snake_to_camel("hello_world"), "helloWorld")
        self.assertEqual(snake_to_camel("get_api_users"), "getApiUsers")
        self.assertEqual(snake_to_camel("single"), "single")

    def test_snake_to_pascal(self):
        """测试snake_case转PascalCase"""
        self.assertEqual(snake_to_pascal("hello_world"), "HelloWorld")
        self.assertEqual(snake_to_pascal("get_api_users"), "GetApiUsers")

    def test_sanitize_filename(self):
        """测试文件名清理"""
        self.assertEqual(sanitize_filename('file<name>'), "file_name")
        self.assertEqual(sanitize_filename("file:name"), "file_name")
        self.assertEqual(sanitize_filename("  file name  "), "file_name")


if __name__ == "__main__":
    unittest.main()
