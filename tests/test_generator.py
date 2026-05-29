"""
生成器测试模块 - 测试MCP Server代码生成器的核心功能

使用unittest标准库，包含mock数据，不依赖网络。
"""

import json
import os
import tempfile
import unittest
from pathlib import Path

from webforge_mcp.analyzer import AnalysisReport, analyze_html
from webforge_mcp.generator import MCPGenerator, generate_mcp_server, GenerationResult


# ============================================================
# Mock 分析报告
# ============================================================

def create_mock_report() -> AnalysisReport:
    """创建用于测试的模拟分析报告"""
    report = AnalysisReport()
    report.url = "https://example.com"
    report.domain = "example.com"
    report.base_url = "https://example.com"
    report.title = "示例网站"
    report.description = "这是一个示例网站"
    report.keywords = ["示例", "网站", "测试"]
    report.links = [
        {"href": "https://example.com/about", "text": "关于"},
        {"href": "https://example.com/contact", "text": "联系"},
        {"href": "https://other.com", "text": "外部"},
    ]
    report.internal_links = report.links[:2]
    report.external_links = report.links[2:]
    report.forms = [
        {
            "action": "/api/contact",
            "method": "POST",
            "inputs": [
                {"type": "text", "name": "name", "placeholder": "姓名"},
                {"type": "email", "name": "email", "placeholder": "邮箱"},
            ],
        }
    ]
    report.scripts = [{"src": "/app.js", "type": "text/javascript"}]
    report.images = [{"src": "/logo.png", "alt": "Logo"}]
    report.api_endpoints = [
        {"path": "/api/users", "method": "GET", "source": "script"},
        {"path": "/api/posts", "method": "POST", "source": "script"},
    ]
    report.tech_stack = ["React"]
    report.data_patterns = []
    report.stats = {
        "html_length": 5000,
        "links_total": 3,
        "links_internal": 2,
        "links_external": 1,
        "forms_count": 1,
        "scripts_count": 1,
        "images_count": 1,
        "api_endpoints_count": 2,
        "tech_stack_count": 1,
        "data_patterns_count": 0,
    }
    return report


def create_empty_report() -> AnalysisReport:
    """创建空的分析报告"""
    report = AnalysisReport()
    report.url = "https://minimal.com"
    report.domain = "minimal.com"
    report.base_url = "https://minimal.com"
    report.title = ""
    report.description = ""
    report.links = []
    report.internal_links = []
    report.external_links = []
    report.forms = []
    report.scripts = []
    report.images = []
    report.api_endpoints = []
    report.tech_stack = []
    report.data_patterns = []
    report.stats = {
        "html_length": 100,
        "links_total": 0,
        "links_internal": 0,
        "links_external": 0,
        "forms_count": 0,
        "scripts_count": 0,
        "images_count": 0,
        "api_endpoints_count": 0,
        "tech_stack_count": 0,
        "data_patterns_count": 0,
    }
    return report


class TestMCPGenerator(unittest.TestCase):
    """测试MCP Server生成器"""

    def setUp(self):
        """测试前准备"""
        self.generator = MCPGenerator()
        self.report = create_mock_report()

    def test_generate_python(self):
        """测试Python代码生成"""
        result = self.generator.generate(self.report, language="python")
        self.assertIsInstance(result, GenerationResult)
        self.assertEqual(result.language, "python")
        self.assertGreater(len(result.code), 0)
        self.assertEqual(result.errors, [])

    def test_generate_typescript(self):
        """测试TypeScript代码生成"""
        result = self.generator.generate(self.report, language="typescript")
        self.assertIsInstance(result, GenerationResult)
        self.assertEqual(result.language, "typescript")
        self.assertGreater(len(result.code), 0)
        self.assertEqual(result.errors, [])

    def test_generate_unsupported_language(self):
        """测试不支持的语言"""
        result = self.generator.generate(self.report, language="go")
        self.assertGreater(len(result.errors), 0)

    def test_python_code_contains_server_class(self):
        """测试Python代码包含MCPServer类"""
        result = self.generator.generate(self.report, language="python")
        self.assertIn("class MCPServer", result.code)
        self.assertIn("def run_stdio", result.code)

    def test_python_code_contains_tools(self):
        """测试Python代码包含工具定义"""
        result = self.generator.generate(self.report, language="python")
        self.assertIn("@server.tool(", result.code)

    def test_python_code_contains_resources(self):
        """测试Python代码包含资源定义"""
        result = self.generator.generate(self.report, language="python")
        self.assertIn("@server.resource(", result.code)

    def test_python_code_contains_prompts(self):
        """测试Python代码包含提示定义"""
        result = self.generator.generate(self.report, language="python")
        self.assertIn("@server.prompt(", result.code)

    def test_typescript_code_contains_server(self):
        """测试TypeScript代码包含Server定义"""
        result = self.generator.generate(self.report, language="typescript")
        self.assertIn("new Server(", result.code)
        self.assertIn("StdioServerTransport", result.code)

    def test_typescript_code_contains_tools(self):
        """测试TypeScript代码包含工具定义"""
        result = self.generator.generate(self.report, language="typescript")
        self.assertIn("CallToolRequestSchema", result.code)

    def test_generated_tools_count(self):
        """测试生成的工具数量"""
        result = self.generator.generate(self.report, language="python")
        # 应该至少有默认工具 + API端点工具 + 表单工具
        self.assertGreater(result.tools_count, 0)

    def test_generated_resources_count(self):
        """测试生成的资源数量"""
        result = self.generator.generate(self.report, language="python")
        self.assertGreater(result.resources_count, 0)

    def test_generated_prompts_count(self):
        """测试生成的提示数量"""
        result = self.generator.generate(self.report, language="python")
        self.assertGreater(result.prompts_count, 0)

    def test_project_name(self):
        """测试项目名称生成"""
        result = self.generator.generate(self.report, language="python")
        self.assertIn("example", result.project_name)
        self.assertIn("mcp-", result.project_name)

    def test_generate_with_empty_report(self):
        """测试空报告生成"""
        empty_report = create_empty_report()
        result = self.generator.generate(empty_report, language="python")
        self.assertGreater(len(result.code), 0)
        # 空报告也应该生成默认工具
        self.assertGreater(result.tools_count, 0)

    def test_generate_with_errors(self):
        """测试包含错误的报告"""
        error_report = create_mock_report()
        error_report.errors.append("测试错误")
        result = self.generator.generate(error_report, language="python")
        self.assertGreater(len(result.code), 0)
        # 生成应该仍然成功
        self.assertGreater(len(result.code), 0)

    def test_python_code_is_valid_syntax(self):
        """测试生成的Python代码语法正确"""
        result = self.generator.generate(self.report, language="python")
        try:
            compile(result.code, "<string>", "exec")
        except SyntaxError as e:
            self.fail(f"生成的Python代码语法错误: {e}")


class TestGeneratorFileOutput(unittest.TestCase):
    """测试生成器文件输出"""

    def setUp(self):
        """测试前准备"""
        self.temp_dir = tempfile.mkdtemp()
        self.generator = MCPGenerator()
        self.report = create_mock_report()

    def tearDown(self):
        """测试后清理"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def test_generate_python_to_file(self):
        """测试Python代码写入文件"""
        output_dir = os.path.join(self.temp_dir, "python_output")
        result = self.generator.generate(
            self.report, language="python", output_dir=output_dir
        )
        self.assertGreater(len(result.files), 0)

        # 检查文件是否存在
        for f in result.files:
            self.assertTrue(os.path.exists(f["path"]), f"文件不存在: {f['path']}")

    def test_generate_typescript_to_file(self):
        """测试TypeScript代码写入文件"""
        output_dir = os.path.join(self.temp_dir, "ts_output")
        result = self.generator.generate(
            self.report, language="typescript", output_dir=output_dir
        )
        self.assertGreater(len(result.files), 0)

        # 检查文件是否存在
        for f in result.files:
            self.assertTrue(os.path.exists(f["path"]), f"文件不存在: {f['path']}")

    def test_typescript_has_package_json(self):
        """测试TypeScript项目包含package.json"""
        output_dir = os.path.join(self.temp_dir, "ts_pkg")
        result = self.generator.generate(
            self.report, language="typescript", output_dir=output_dir
        )
        file_paths = [f["path"] for f in result.files]
        pkg_json = next((p for p in file_paths if "package.json" in p), None)
        self.assertIsNotNone(pkg_json, "应该生成package.json")

    def test_typescript_has_tsconfig(self):
        """测试TypeScript项目包含tsconfig.json"""
        output_dir = os.path.join(self.temp_dir, "ts_tsconfig")
        result = self.generator.generate(
            self.report, language="typescript", output_dir=output_dir
        )
        file_paths = [f["path"] for f in result.files]
        tsconfig = next((p for p in file_paths if "tsconfig.json" in p), None)
        self.assertIsNotNone(tsconfig, "应该生成tsconfig.json")

    def test_python_has_readme(self):
        """测试Python项目包含README"""
        output_dir = os.path.join(self.temp_dir, "py_readme")
        result = self.generator.generate(
            self.report, language="python", output_dir=output_dir
        )
        file_paths = [f["path"] for f in result.files]
        readme = next((p for p in file_paths if "README" in p), None)
        self.assertIsNotNone(readme, "应该生成README.md")


class TestConvenienceFunctions(unittest.TestCase):
    """测试便捷函数"""

    def test_generate_mcp_server(self):
        """测试generate_mcp_server便捷函数"""
        report = create_mock_report()
        result = generate_mcp_server(report, language="python")
        self.assertIsInstance(result, GenerationResult)
        self.assertGreater(len(result.code), 0)


class TestToolDerivation(unittest.TestCase):
    """测试工具推导逻辑"""

    def test_api_endpoints_to_tools(self):
        """测试API端点转换为工具"""
        generator = MCPGenerator()
        report = create_mock_report()
        tools = generator._derive_tools(report)

        # 应该包含从API端点推导的工具
        tool_names = [t["name"] for t in tools]
        self.assertTrue(
            any("api" in name or "users" in name or "posts" in name for name in tool_names),
            "应该从API端点推导出工具"
        )

    def test_forms_to_tools(self):
        """测试表单转换为工具"""
        generator = MCPGenerator()
        report = create_mock_report()
        tools = generator._derive_tools(report)

        # 应该包含从表单推导的工具
        tool_names = [t["name"] for t in tools]
        self.assertTrue(
            any("form" in name or "submit" in name for name in tool_names),
            "应该从表单推导出工具"
        )

    def test_path_to_tool_name(self):
        """测试路径转换为工具名称"""
        generator = MCPGenerator()

        self.assertEqual(generator._path_to_tool_name("/api/users", "GET"), "get_api_users")
        self.assertEqual(generator._path_to_tool_name("/api/posts", "POST"), "create_api_posts")
        # 路径参数占位符被移除
        self.assertEqual(generator._path_to_tool_name("/api/users/:id", "GET"), "get_api_users")
        self.assertEqual(generator._path_to_tool_name("/api/users/{id}", "PUT"), "update_api_users")

    def test_extract_path_params(self):
        """测试路径参数提取"""
        generator = MCPGenerator()

        params = generator._extract_path_params("/api/users/:id")
        self.assertIn("id", params)

        params = generator._extract_path_params("/api/users/{userId}")
        self.assertIn("userId", params)

        params = generator._extract_path_params("/api/users/<id>")
        self.assertIn("id", params)


if __name__ == "__main__":
    unittest.main()
