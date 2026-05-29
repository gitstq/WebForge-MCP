"""
MCP Server代码生成器 - 根据分析结果生成标准MCP协议Server代码

将网站分析报告转换为可运行的MCP Server代码，
支持Python和TypeScript两种输出语言。
"""

import json
from dataclasses import dataclass, field
from typing import Any

from webforge_mcp.analyzer import AnalysisReport
from webforge_mcp.templates import (
    render_python_server,
    render_typescript_server,
)
from webforge_mcp.utils import (
    extract_domain,
    normalize_url,
    sanitize_filename,
    snake_to_camel,
    snake_to_pascal,
)


@dataclass
class GenerationResult:
    """
    代码生成结果

    包含生成的代码、文件列表和元数据。
    """
    # 生成的代码内容
    code: str = ""
    # 语言
    language: str = ""
    # 项目名称
    project_name: str = ""
    # 生成的文件列表
    files: list[dict[str, str]] = field(default_factory=list)
    # 工具数量
    tools_count: int = 0
    # 资源数量
    resources_count: int = 0
    # 提示数量
    prompts_count: int = 0
    # 错误信息
    errors: list[str] = field(default_factory=list)


class MCPGenerator:
    """
    MCP Server 代码生成器

    根据网站分析报告，智能生成MCP协议Server代码。
    支持从页面结构、API端点、表单等信息自动推导出
    合适的tools、resources和prompts。
    """

    def __init__(self, verbose: bool = False):
        """
        初始化生成器

        Args:
            verbose: 是否输出详细日志
        """
        self.verbose = verbose

    def _log(self, message: str) -> None:
        """输出日志"""
        if self.verbose:
            print(f"[生成器] {message}")

    def generate(
        self,
        report: AnalysisReport,
        language: str = "python",
        output_dir: str = "",
    ) -> GenerationResult:
        """
        根据分析报告生成MCP Server代码

        Args:
            report: 网站分析报告
            language: 输出语言 (python/typescript)
            output_dir: 输出目录

        Returns:
            GenerationResult: 生成结果
        """
        result = GenerationResult(language=language)

        if report.errors:
            result.errors.extend(report.errors)
            self._log(f"分析报告包含 {len(report.errors)} 个错误")

        # 生成项目名称
        domain = report.domain or extract_domain(report.url)
        project_name = sanitize_filename(f"mcp-{domain.replace('.', '-')}") or "mcp-server"
        result.project_name = project_name

        self._log(f"项目名称: {project_name}")
        self._log(f"目标语言: {language}")

        # 从分析报告中推导工具、资源、提示
        tools = self._derive_tools(report)
        resources = self._derive_resources(report)
        prompts = self._derive_prompts(report)

        result.tools_count = len(tools)
        result.resources_count = len(resources)
        result.prompts_count = len(prompts)

        self._log(f"生成工具: {len(tools)} 个")
        self._log(f"生成资源: {len(resources)} 个")
        self._log(f"生成提示: {len(prompts)} 个")

        # 渲染代码
        try:
            if language == "python":
                code = render_python_server(
                    project_name=project_name,
                    source_url=report.url,
                    tools=tools,
                    resources=resources,
                    prompts=prompts,
                )
            elif language in ("typescript", "ts"):
                code = render_typescript_server(
                    project_name=project_name,
                    source_url=report.url,
                    tools=tools,
                    resources=resources,
                    prompts=prompts,
                )
            else:
                result.errors.append(f"不支持的语言: {language}")
                return result

            result.code = code
            self._log(f"代码生成成功，长度: {len(code)} 字符")
        except Exception as e:
            result.errors.append(f"代码渲染失败: {e}")
            return result

        # 如果指定了输出目录，写入文件
        if output_dir:
            self._write_files(result, output_dir, language)

        return result

    def _derive_tools(self, report: AnalysisReport) -> list[dict[str, Any]]:
        """
        从分析报告中推导MCP工具定义

        根据页面中的API端点、表单、链接等信息，
        生成对应的MCP工具。

        Args:
            report: 网站分析报告

        Returns:
            工具定义列表
        """
        tools: list[dict[str, Any]] = []
        seen_names: set[str] = set()

        def add_tool(name: str, description: str, schema: dict[str, Any]) -> None:
            """添加工具（去重）"""
            safe_name = sanitize_filename(name)
            if safe_name not in seen_names:
                seen_names.add(safe_name)
                tools.append({
                    "name": safe_name,
                    "description": description,
                    "input_schema": schema,
                })

        # 1. 从API端点生成工具
        for endpoint in report.api_endpoints:
            path = endpoint.get("path", "")
            method = endpoint.get("method", "GET")
            source = endpoint.get("source", "")

            # 从路径推导工具名称
            tool_name = self._path_to_tool_name(path, method)
            description = f"调用 {method} {path} 接口"

            # 根据HTTP方法生成不同的参数schema
            schema = {
                "type": "object",
                "properties": {},
            }

            if method in ("POST", "PUT", "PATCH"):
                schema["properties"]["body"] = {
                    "type": "string",
                    "description": f"请求体(JSON格式) - {method} {path}",
                }
            elif method == "GET":
                # 从路径中提取可能的查询参数
                path_params = self._extract_path_params(path)
                for param in path_params:
                    schema["properties"][param] = {
                        "type": "string",
                        "description": f"查询参数: {param}",
                    }

            # 添加通用参数
            schema["properties"]["url"] = {
                "type": "string",
                "description": f"完整的API URL（默认: {report.base_url}{path}）",
                "default": f"{report.base_url}{path}",
            }

            add_tool(tool_name, description, schema)

        # 2. 从表单生成工具
        for i, form in enumerate(report.forms):
            action = form.get("action", "")
            method = form.get("method", "POST")
            inputs = form.get("inputs", [])

            tool_name = f"submit_form_{i + 1}" if not action else sanitize_filename(f"submit_{action}")
            description = f"提交表单 ({method} {action or '当前页面'})"

            schema = {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "description": "表单提交地址",
                        "default": action or "",
                    },
                },
            }

            for inp in inputs:
                inp_name = inp.get("name", "")
                inp_type = inp.get("type", "text")
                inp_placeholder = inp.get("placeholder", "")

                if inp_name:
                    prop_type = "string"
                    if inp_type == "number":
                        prop_type = "number"
                    elif inp_type == "checkbox":
                        prop_type = "boolean"

                    schema["properties"][inp_name] = {
                        "type": prop_type,
                        "description": inp_placeholder or f"表单字段: {inp_name}",
                    }

            add_tool(tool_name, description, schema)

        # 3. 生成页面信息查询工具
        if report.title:
            add_tool(
                "get_page_info",
                f"获取 {report.domain} 的页面基本信息",
                {
                    "type": "object",
                    "properties": {
                        "url": {
                            "type": "string",
                            "description": "要查询的页面URL",
                            "default": report.url,
                        },
                    },
                },
            )

        # 4. 生成链接搜索工具
        if report.links:
            add_tool(
                "search_links",
                f"在 {report.domain} 的页面中搜索链接",
                {
                    "type": "object",
                    "properties": {
                        "keyword": {
                            "type": "string",
                            "description": "搜索关键词（匹配链接文本或URL）",
                        },
                        "link_type": {
                            "type": "string",
                            "description": "链接类型过滤",
                            "enum": ["all", "internal", "external"],
                            "default": "all",
                        },
                    },
                },
            )

        # 5. 生成内容获取工具
        add_tool(
            "fetch_page_content",
            f"获取 {report.domain} 页面的文本内容",
            {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "要获取的页面URL",
                        "default": report.url,
                    },
                    "extract_mode": {
                        "type": "string",
                        "description": "提取模式",
                        "enum": ["text", "html", "links", "forms"],
                        "default": "text",
                    },
                },
            },
        )

        # 如果没有推导出任何工具，生成默认工具
        if not tools:
            add_tool(
                "query_website",
                f"查询 {report.domain} 网站信息",
                {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "查询内容",
                        },
                    },
                },
            )

        return tools

    def _derive_resources(self, report: AnalysisReport) -> list[dict[str, Any]]:
        """
        从分析报告中推导MCP资源定义

        Args:
            report: 网站分析报告

        Returns:
            资源定义列表
        """
        resources: list[dict[str, Any]] = []

        # 页面信息资源
        if report.title:
            resources.append({
                "uri": f"webforge://{report.domain}/page-info",
                "name": "页面信息",
                "description": f"{report.domain} 的页面基本信息，包括标题、描述等",
                "mime_type": "application/json",
            })

        # 链接列表资源
        if report.links:
            resources.append({
                "uri": f"webforge://{report.domain}/links",
                "name": "页面链接",
                "description": f"{report.domain} 页面中包含的所有链接",
                "mime_type": "application/json",
            })

        # 表单资源
        if report.forms:
            resources.append({
                "uri": f"webforge://{report.domain}/forms",
                "name": "页面表单",
                "description": f"{report.domain} 页面中包含的所有表单",
                "mime_type": "application/json",
            })

        # API端点资源
        if report.api_endpoints:
            resources.append({
                "uri": f"webforge://{report.domain}/api-endpoints",
                "name": "API端点",
                "description": f"{report.domain} 检测到的API端点列表",
                "mime_type": "application/json",
            })

        # 技术栈资源
        if report.tech_stack:
            resources.append({
                "uri": f"webforge://{report.domain}/tech-stack",
                "name": "技术栈",
                "description": f"{report.domain} 使用的技术栈信息",
                "mime_type": "application/json",
            })

        return resources

    def _derive_prompts(self, report: AnalysisReport) -> list[dict[str, Any]]:
        """
        从分析报告中推导MCP提示定义

        Args:
            report: 网站分析报告

        Returns:
            提示定义列表
        """
        prompts: list[dict[str, Any]] = []

        # 网站分析提示
        prompts.append({
            "name": "analyze_page",
            "description": f"分析 {report.domain} 的页面结构和内容",
            "arguments": [
                {
                    "name": "focus_area",
                    "description": "关注的分析领域",
                    "required": False,
                },
            ],
        })

        # 数据提取提示
        if report.forms or report.api_endpoints:
            prompts.append({
                "name": "extract_data",
                "description": f"从 {report.domain} 提取特定数据",
                "arguments": [
                    {
                        "name": "target",
                        "description": "要提取的数据目标",
                        "required": True,
                    },
                    {
                        "name": "format",
                        "description": "输出格式",
                        "required": False,
                    },
                ],
            })

        # 内容生成提示
        prompts.append({
            "name": "generate_summary",
            "description": f"生成 {report.domain} 页面的内容摘要",
            "arguments": [
                {
                    "name": "max_length",
                    "description": "摘要最大长度",
                    "required": False,
                },
            ],
        })

        return prompts

    def _path_to_tool_name(self, path: str, method: str) -> str:
        """
        将API路径转换为工具名称

        Args:
            path: API路径
            method: HTTP方法

        Returns:
            工具名称
        """
        # 移除前导斜杠
        path = path.lstrip("/")
        # 先处理路径参数占位符（:id, {id}, <id>）
        import re as _re
        name = _re.sub(r"[:{<][a-zA-Z_]\w*[}>]?", "", path)
        # 替换路径分隔符
        name = name.replace("/", "_").replace("-", "_").replace(".", "_")
        # 添加方法前缀
        method_prefix = {
            "GET": "get",
            "POST": "create",
            "PUT": "update",
            "PATCH": "patch",
            "DELETE": "delete",
        }.get(method, "call")

        tool_name = f"{method_prefix}_{name}"
        # 清理连续下划线
        tool_name = "_".join(p for p in tool_name.split("_") if p)
        return sanitize_filename(tool_name) or f"{method_prefix}_api"

    def _extract_path_params(self, path: str) -> list[str]:
        """
        从路径中提取可能的查询参数名

        Args:
            path: URL路径

        Returns:
            参数名列表
        """
        params = []
        # 匹配路径中的参数占位符，如 :id, {id}, <id>
        placeholders = []
        for pattern in [r":(\w+)", r"\{(\w+)\}", r"<(\w+)>"]:
            matches = __import__("re").findall(pattern, path)
            placeholders.extend(matches)

        if placeholders:
            params.extend(placeholders)

        return params

    def _write_files(
        self,
        result: GenerationResult,
        output_dir: str,
        language: str,
    ) -> None:
        """
        将生成的代码写入文件

        Args:
            result: 生成结果
            output_dir: 输出目录
            language: 编程语言
        """
        from webforge_mcp.utils import ensure_directory, write_file

        ensure_directory(output_dir)

        if language == "python":
            # 写入主文件
            main_file = f"{output_dir}/{result.project_name}.py"
            write_file(main_file, result.code)
            result.files.append({"path": main_file, "type": "main"})

            # 写入README
            readme_content = self._generate_readme(result)
            readme_file = f"{output_dir}/README.md"
            write_file(readme_file, readme_content)
            result.files.append({"path": readme_file, "type": "docs"})

        elif language in ("typescript", "ts"):
            # 写入主文件
            src_dir = f"{output_dir}/src"
            ensure_directory(src_dir)
            main_file = f"{src_dir}/index.ts"
            write_file(main_file, result.code)
            result.files.append({"path": main_file, "type": "main"})

            # 写入package.json
            pkg_content = self._generate_package_json(result)
            pkg_file = f"{output_dir}/package.json"
            write_file(pkg_file, pkg_content)
            result.files.append({"path": pkg_file, "type": "config"})

            # 写入tsconfig.json
            tsconfig_content = self._generate_tsconfig()
            tsconfig_file = f"{output_dir}/tsconfig.json"
            write_file(tsconfig_file, tsconfig_content)
            result.files.append({"path": tsconfig_file, "type": "config"})

            # 写入README
            readme_content = self._generate_readme(result)
            readme_file = f"{output_dir}/README.md"
            write_file(readme_file, readme_content)
            result.files.append({"path": readme_file, "type": "docs"})

        self._log(f"文件已写入: {output_dir}")

    def _generate_readme(self, result: GenerationResult) -> str:
        """生成README文件内容"""
        lang_display = "Python" if result.language == "python" else "TypeScript"
        run_cmd = (
            f"python {result.project_name}.py"
            if result.language == "python"
            else "npm start"
        )

        return f"""# {result.project_name}

自动生成的MCP Server，由 WebForge-MCP 生成。

## 信息

- 语言: {lang_display}
- 工具数量: {result.tools_count}
- 资源数量: {result.resources_count}
- 提示数量: {result.prompts_count}

## 使用方法

### {lang_display}

```bash
# 运行Server
{run_cmd}
```

### MCP配置

在MCP客户端配置中添加:

```json
{{
  "mcpServers": {{
    "{result.project_name}": {{
      "command": "python",
      "args": ["{result.project_name}.py"],
      "cwd": "."
    }}
  }}
}}
```

## 许可

MIT
"""

    def _generate_package_json(self, result: GenerationResult) -> str:
        """生成package.json内容"""
        return json.dumps({
            "name": result.project_name,
            "version": "1.0.0",
            "description": f"自动生成的MCP Server - {result.project_name}",
            "main": "dist/index.js",
            "scripts": {
                "build": "tsc",
                "start": "node dist/index.js",
                "dev": "ts-node src/index.ts",
            },
            "dependencies": {
                "@modelcontextprotocol/sdk": "^1.0.0",
            },
            "devDependencies": {
                "typescript": "^5.3.0",
                "@types/node": "^20.0.0",
                "ts-node": "^10.9.0",
            },
        }, indent=2, ensure_ascii=False)

    def _generate_tsconfig(self) -> str:
        """生成tsconfig.json内容"""
        return json.dumps({
            "compilerOptions": {
                "target": "ES2022",
                "module": "Node16",
                "moduleResolution": "Node16",
                "outDir": "./dist",
                "rootDir": "./src",
                "strict": True,
                "esModuleInterop": True,
                "skipLibCheck": True,
                "forceConsistentCasingInFileNames": True,
                "resolveJsonModule": True,
                "declaration": True,
            },
            "include": ["src/**/*"],
            "exclude": ["node_modules", "dist"],
        }, indent=2)


def generate_mcp_server(
    report: AnalysisReport,
    language: str = "python",
    output_dir: str = "",
    verbose: bool = False,
) -> GenerationResult:
    """
    便捷函数：生成MCP Server代码

    Args:
        report: 网站分析报告
        language: 输出语言
        output_dir: 输出目录
        verbose: 是否输出详细日志

    Returns:
        GenerationResult: 生成结果
    """
    generator = MCPGenerator(verbose=verbose)
    return generator.generate(report, language=language, output_dir=output_dir)
