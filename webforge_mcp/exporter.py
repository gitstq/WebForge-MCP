"""
多格式导出模块 - 支持导出为Python/TypeScript/JSON Schema

将MCP Server定义导出为多种格式，包括独立的代码文件、JSON Schema
和完整的项目目录结构。
"""

import json
from dataclasses import dataclass, field
from typing import Any

from webforge_mcp.analyzer import AnalysisReport
from webforge_mcp.generator import MCPGenerator, GenerationResult
from webforge_mcp.utils import (
    ensure_directory,
    format_json,
    sanitize_filename,
    write_file,
)


@dataclass
class ExportResult:
    """
    导出结果

    包含导出的文件列表和元数据。
    """
    # 导出格式
    format: str = ""
    # 导出目录
    output_dir: str = ""
    # 导出的文件列表
    files: list[dict[str, str]] = field(default_factory=list)
    # 错误信息
    errors: list[str] = field(default_factory=list)


class Exporter:
    """
    多格式导出器

    将MCP Server定义和分析报告导出为多种格式。
    """

    def __init__(self, verbose: bool = False):
        """
        初始化导出器

        Args:
            verbose: 是否输出详细日志
        """
        self.verbose = verbose

    def _log(self, message: str) -> None:
        """输出日志"""
        if self.verbose:
            print(f"[导出器] {message}")

    def export(
        self,
        report: AnalysisReport,
        fmt: str = "python",
        output_dir: str = "./output",
    ) -> ExportResult:
        """
        导出MCP Server到指定格式

        Args:
            report: 网站分析报告
            fmt: 导出格式 (python/typescript/json/project)
            output_dir: 输出目录

        Returns:
            ExportResult: 导出结果
        """
        result = ExportResult(format=fmt, output_dir=output_dir)

        try:
            if fmt == "python":
                self._export_python(report, output_dir, result)
            elif fmt in ("typescript", "ts"):
                self._export_typescript(report, output_dir, result)
            elif fmt == "json":
                self._export_json(report, output_dir, result)
            elif fmt == "project":
                self._export_project(report, output_dir, result)
            else:
                result.errors.append(f"不支持的导出格式: {fmt}")
        except Exception as e:
            result.errors.append(f"导出失败: {e}")
            self._log(f"导出失败: {e}")

        return result

    def _export_python(
        self,
        report: AnalysisReport,
        output_dir: str,
        result: ExportResult,
    ) -> None:
        """导出为Python文件"""
        self._log("导出为Python格式...")
        generator = MCPGenerator(verbose=self.verbose)
        gen_result = generator.generate(report, language="python", output_dir=output_dir)

        if gen_result.errors:
            result.errors.extend(gen_result.errors)

        for f in gen_result.files:
            result.files.append(f)

        self._log(f"Python导出完成: {len(result.files)} 个文件")

    def _export_typescript(
        self,
        report: AnalysisReport,
        output_dir: str,
        result: ExportResult,
    ) -> None:
        """导出为TypeScript文件"""
        self._log("导出为TypeScript格式...")
        generator = MCPGenerator(verbose=self.verbose)
        gen_result = generator.generate(
            report, language="typescript", output_dir=output_dir
        )

        if gen_result.errors:
            result.errors.extend(gen_result.errors)

        for f in gen_result.files:
            result.files.append(f)

        self._log(f"TypeScript导出完成: {len(result.files)} 个文件")

    def _export_json(
        self,
        report: AnalysisReport,
        output_dir: str,
        result: ExportResult,
    ) -> None:
        """导出为JSON Schema文件"""
        self._log("导出为JSON格式...")
        ensure_directory(output_dir)

        # 生成工具、资源、提示定义
        generator = MCPGenerator(verbose=self.verbose)
        gen_result = generator.generate(report, language="python")

        # 构建完整的JSON Schema
        schema = {
            "schema_version": "1.0.0",
            "server": {
                "name": gen_result.project_name,
                "version": "1.0.0",
                "description": f"基于 {report.url} 分析结果生成的MCP Server",
            },
            "source": {
                "url": report.url,
                "domain": report.domain,
                "analyzed_at": report.timestamp,
            },
            "tools": self._extract_tool_schemas(report, gen_result),
            "resources": self._extract_resource_schemas(report),
            "prompts": self._extract_prompt_schemas(report),
            "metadata": {
                "tech_stack": report.tech_stack,
                "stats": report.stats,
            },
        }

        # 写入JSON文件
        schema_file = f"{output_dir}/mcp-schema.json"
        write_file(schema_file, format_json(schema, indent=2))
        result.files.append({"path": schema_file, "type": "schema"})

        # 同时导出分析报告
        report_file = f"{output_dir}/analysis-report.json"
        write_file(report_file, format_json(report.to_dict(), indent=2))
        result.files.append({"path": report_file, "type": "report"})

        self._log(f"JSON导出完成: {len(result.files)} 个文件")

    def _export_project(
        self,
        report: AnalysisReport,
        output_dir: str,
        result: ExportResult,
    ) -> None:
        """导出为完整项目目录"""
        self._log("导出为完整项目...")
        ensure_directory(output_dir)

        # 生成Python版本
        python_dir = f"{output_dir}/python"
        py_result = self.export(report, "python", python_dir)
        result.files.extend(py_result.files)

        # 生成TypeScript版本
        ts_dir = f"{output_dir}/typescript"
        ts_result = self.export(report, "typescript", ts_dir)
        result.files.extend(ts_result.files)

        # 生成JSON Schema
        json_dir = f"{output_dir}/schema"
        json_result = self.export(report, "json", json_dir)
        result.files.extend(json_result.files)

        # 生成项目总README
        readme_content = self._generate_project_readme(report, result)
        readme_file = f"{output_dir}/README.md"
        write_file(readme_file, readme_content)
        result.files.append({"path": readme_file, "type": "docs"})

        self._log(f"项目导出完成: {len(result.files)} 个文件")

    def _extract_tool_schemas(
        self, report: AnalysisReport, gen_result: GenerationResult
    ) -> list[dict[str, Any]]:
        """提取工具的JSON Schema定义"""
        tools = []
        generator = MCPGenerator()
        derived_tools = generator._derive_tools(report)

        for tool in derived_tools:
            tools.append({
                "name": tool["name"],
                "description": tool["description"],
                "inputSchema": tool["input_schema"],
            })

        return tools

    def _extract_resource_schemas(self, report: AnalysisReport) -> list[dict[str, Any]]:
        """提取资源的JSON Schema定义"""
        resources = []
        generator = MCPGenerator()
        derived_resources = generator._derive_resources(report)

        for res in derived_resources:
            resources.append({
                "uri": res["uri"],
                "name": res["name"],
                "description": res["description"],
                "mimeType": res["mime_type"],
            })

        return resources

    def _extract_prompt_schemas(self, report: AnalysisReport) -> list[dict[str, Any]]:
        """提取提示的JSON Schema定义"""
        prompts = []
        generator = MCPGenerator()
        derived_prompts = generator._derive_prompts(report)

        for prompt in derived_prompts:
            prompts.append({
                "name": prompt["name"],
                "description": prompt["description"],
                "arguments": prompt["arguments"],
            })

        return prompts

    def _generate_project_readme(
        self, report: AnalysisReport, result: ExportResult
    ) -> str:
        """生成项目总README"""
        return f"""# {report.domain} - MCP Server 项目

由 WebForge-MCP 自动生成的MCP Server项目，基于对 {report.url} 的分析。

## 项目结构

```
output/
├── python/          # Python MCP Server
├── typescript/      # TypeScript MCP Server
├── schema/          # JSON Schema 定义
└── README.md        # 本文件
```

## 源网站信息

- **URL**: {report.url}
- **标题**: {report.title}
- **描述**: {report.description}
- **技术栈**: {", ".join(report.tech_stack) if report.tech_stack else "未知"}

## 统计信息

- 页面链接数: {report.stats.get("links_total", 0)}
- 表单数: {report.stats.get("forms_count", 0)}
- API端点数: {report.stats.get("api_endpoints_count", 0)}
- 图片数: {report.stats.get("images_count", 0)}

## 快速开始

### Python版本

```bash
cd python
python {sanitize_filename(f"mcp-{report.domain.replace('.', '-')}")}.py
```

### TypeScript版本

```bash
cd typescript
npm install
npm run build
npm start
```

## 许可

MIT
"""


def export_mcp_server(
    report: AnalysisReport,
    fmt: str = "python",
    output_dir: str = "./output",
    verbose: bool = False,
) -> ExportResult:
    """
    便捷函数：导出MCP Server

    Args:
        report: 网站分析报告
        fmt: 导出格式
        output_dir: 输出目录
        verbose: 是否输出详细日志

    Returns:
        ExportResult: 导出结果
    """
    exporter = Exporter(verbose=verbose)
    return exporter.export(report, fmt=fmt, output_dir=output_dir)
