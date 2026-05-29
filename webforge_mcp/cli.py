"""
CLI入口模块 - 命令行界面

提供美观的命令行交互界面，支持analyze、generate、test、export等子命令。
支持rich库美化输出（可选依赖）。
"""

import argparse
import json
import sys
import time
from typing import Sequence

from webforge_mcp import __version__, check_dependencies


# ============================================================
# 颜色输出工具
# ============================================================

class ColorOutput:
    """
    终端颜色输出工具

    支持带颜色和不带颜色两种模式，不依赖外部库。
    """

    # ANSI颜色代码
    COLORS = {
        "red": "\033[91m",
        "green": "\033[92m",
        "yellow": "\033[93m",
        "blue": "\033[94m",
        "magenta": "\033[95m",
        "cyan": "\033[96m",
        "white": "\033[97m",
        "bold": "\033[1m",
        "dim": "\033[2m",
        "reset": "\033[0m",
    }

    def __init__(self, no_color: bool = False):
        """
        初始化颜色输出

        Args:
            no_color: 是否禁用颜色
        """
        self.no_color = no_color

    def _colorize(self, text: str, color: str) -> str:
        """给文本添加颜色"""
        if self.no_color:
            return text
        code = self.COLORS.get(color, "")
        reset = self.COLORS["reset"]
        return f"{code}{text}{reset}"

    def red(self, text: str) -> str:
        return self._colorize(text, "red")

    def green(self, text: str) -> str:
        return self._colorize(text, "green")

    def yellow(self, text: str) -> str:
        return self._colorize(text, "yellow")

    def blue(self, text: str) -> str:
        return self._colorize(text, "blue")

    def cyan(self, text: str) -> str:
        return self._colorize(text, "cyan")

    def bold(self, text: str) -> str:
        return self._colorize(text, "bold")

    def dim(self, text: str) -> str:
        return self._colorize(text, "dim")

    def print_success(self, text: str) -> None:
        print(f"  {self.green('[OK]')} {text}")

    def print_error(self, text: str) -> None:
        print(f"  {self.red('[X]')} {text}", file=sys.stderr)

    def print_warning(self, text: str) -> None:
        print(f"  {self.yellow('[!]')} {text}")

    def print_info(self, text: str) -> None:
        print(f"  {self.cyan('[i]')} {text}")

    def print_step(self, step: int, total: int, text: str) -> None:
        """打印步骤信息"""
        progress = f"[{step}/{total}]"
        print(f"  {self.blue(progress)} {text}")


# ============================================================
# 进度条
# ============================================================

class SimpleProgressBar:
    """
    简单的终端进度条

    不依赖外部库，使用标准输出实现。
    """

    def __init__(self, total: int, width: int = 40, no_color: bool = False):
        """
        初始化进度条

        Args:
            total: 总任务数
            width: 进度条宽度（字符数）
            no_color: 是否禁用颜色
        """
        self.total = total
        self.width = width
        self.no_color = no_color
        self.current = 0

    def update(self, current: int | None = None, description: str = "") -> None:
        """
        更新进度条

        Args:
            current: 当前进度（为None时自动+1）
            description: 进度描述
        """
        if current is not None:
            self.current = current
        else:
            self.current += 1

        ratio = min(self.current / self.total, 1.0) if self.total > 0 else 0
        filled = int(self.width * ratio)
        empty = self.width - filled

        if self.no_color:
            bar = "[" + "=" * filled + " " * empty + "]"
        else:
            bar = (
                "\033[92m[" + "=" * filled + "\033[0m"
                + " " * empty + "]"
            )

        percent = f"{ratio * 100:.0f}%"
        desc = f" {description}" if description else ""
        print(f"\r  {bar} {percent}{desc}", end="", flush=True)

        if self.current >= self.total:
            print()  # 完成时换行

    def finish(self) -> None:
        """完成进度条"""
        self.update(self.total)


# ============================================================
# 表格输出
# ============================================================

class SimpleTable:
    """
    简单的终端表格输出

    不依赖外部库，支持对齐和边框。
    """

    def __init__(self, title: str = "", no_color: bool = False):
        """
        初始化表格

        Args:
            title: 表格标题
            no_color: 是否禁用颜色
        """
        self.title = title
        self.no_color = no_color
        self.headers: list[str] = []
        self.rows: list[list[str]] = []
        self.col_widths: list[int] = []

    def set_headers(self, headers: list[str]) -> None:
        """设置表头"""
        self.headers = headers
        self.col_widths = [len(h) for h in headers]

    def add_row(self, row: list[str]) -> None:
        """添加行"""
        self.rows.append(row)
        for i, cell in enumerate(row):
            if i < len(self.col_widths):
                self.col_widths[i] = max(self.col_widths[i], len(str(cell)))

    def print(self) -> None:
        """打印表格"""
        color = ColorOutput(self.no_color)

        # 计算总宽度
        total_width = sum(self.col_widths) + len(self.col_widths) * 3 + 1

        if self.title:
            print(f"\n  {color.bold(self.title)}")
            print(f"  {'-' * total_width}")

        # 表头
        header_parts = []
        for i, h in enumerate(self.headers):
            width = self.col_widths[i] if i < len(self.col_widths) else len(h)
            header_parts.append(f" {h:<{width}} ")
        print(f"  |{'|'.join(header_parts)}|")

        # 分隔线
        sep_parts = []
        for w in self.col_widths:
            sep_parts.append("-" * (w + 2))
        print(f"  |{'|'.join(sep_parts)}|")

        # 数据行
        for row in self.rows:
            row_parts = []
            for i, cell in enumerate(row):
                width = self.col_widths[i] if i < len(self.col_widths) else len(str(cell))
                row_parts.append(f" {str(cell):<{width}} ")
            print(f"  |{'|'.join(row_parts)}|")


# ============================================================
# 命令处理函数
# ============================================================

def cmd_analyze(args: argparse.Namespace) -> int:
    """
    处理analyze命令 - 分析网站

    Args:
        args: 命令行参数

    Returns:
        退出码
    """
    color = ColorOutput(no_color=args.no_color)

    print(f"\n{color.bold('WebForge-MCP')} - 网站分析")
    print(f"{'=' * 50}\n")

    url = args.url
    print(f"  目标: {color.cyan(url)}")
    print()

    # 步骤1: 验证URL
    from webforge_mcp.utils import validate_url, normalize_url
    url = normalize_url(url)
    if not validate_url(url):
        color.print_error(f"无效的URL: {url}")
        return 1

    color.print_success("URL验证通过")

    # 步骤2: 获取网页
    color.print_info("正在获取网页内容...")
    try:
        from webforge_mcp.analyzer import WebsiteAnalyzer
        analyzer = WebsiteAnalyzer(timeout=args.timeout, verbose=args.verbose)
        report = analyzer.analyze(url)
    except Exception as e:
        color.print_error(f"分析失败: {e}")
        return 1

    if report.errors:
        for err in report.errors:
            color.print_warning(err)

    # 步骤3: 显示分析结果
    print()
    color.print_success(f"分析完成 ({report.stats.get('html_length', 0)} 字符)")

    # 基本信息
    print(f"\n{color.bold('基本信息')}")
    print(f"  标题:     {report.title or '(无)'}")
    print(f"  描述:     {(report.description or '(无)')[:80]}")
    print(f"  域名:     {report.domain}")
    print(f"  关键词:   {', '.join(report.keywords[:5]) or '(无)'}")

    # 技术栈
    if report.tech_stack:
        print(f"\n{color.bold('技术栈')}")
        for tech in report.tech_stack:
            color.print_info(tech)

    # 统计表格
    table = SimpleTable(title="页面统计", no_color=args.no_color)
    table.set_headers(["项目", "数量"])
    table.add_row(["内部链接", str(report.stats.get("links_internal", 0))])
    table.add_row(["外部链接", str(report.stats.get("links_external", 0))])
    table.add_row(["表单", str(report.stats.get("forms_count", 0))])
    table.add_row(["脚本", str(report.stats.get("scripts_count", 0))])
    table.add_row(["图片", str(report.stats.get("images_count", 0))])
    table.add_row(["API端点", str(report.stats.get("api_endpoints_count", 0))])
    table.add_row(["数据模式", str(report.stats.get("data_patterns_count", 0))])
    table.print()

    # API端点
    if report.api_endpoints:
        print(f"\n{color.bold('检测到的API端点')}")
        for ep in report.api_endpoints[:10]:
            method_color = {
                "GET": "green", "POST": "yellow",
                "PUT": "blue", "DELETE": "red",
            }.get(ep.get("method", "GET"), "white")
            method = getattr(color, method_color, color.white)(ep.get("method", "GET"))
            print(f"  {method:6s} {ep.get('path', '')}")

    # 表单
    if report.forms:
        print(f"\n{color.bold('检测到的表单')}")
        for i, form in enumerate(report.forms[:5]):
            action = form.get("action", "(无action)")
            method = form.get("method", "GET")
            inputs_count = len(form.get("inputs", []))
            print(f"  表单{i+1}: {method} {action} ({inputs_count}个字段)")

    # 导出JSON（可选）
    if args.output:
        from webforge_mcp.utils import save_json_file
        output_path = args.output
        save_json_file(report.to_dict(), output_path)
        color.print_success(f"分析报告已保存到: {output_path}")

    return 0


def cmd_generate(args: argparse.Namespace) -> int:
    """
    处理generate命令 - 生成MCP Server

    Args:
        args: 命令行参数

    Returns:
        退出码
    """
    color = ColorOutput(no_color=args.no_color)

    print(f"\n{color.bold('WebForge-MCP')} - MCP Server 生成")
    print(f"{'=' * 50}\n")

    url = args.url
    lang = args.lang or "python"
    output = args.output or "./output"

    print(f"  目标: {color.cyan(url)}")
    print(f"  语言: {color.cyan(lang)}")
    print(f"  输出: {color.cyan(output)}")
    print()

    # 步骤1: 分析网站
    color.print_info("步骤 1/2: 分析网站...")
    from webforge_mcp.analyzer import WebsiteAnalyzer
    try:
        analyzer = WebsiteAnalyzer(timeout=args.timeout, verbose=args.verbose)
        report = analyzer.analyze(url)
    except Exception as e:
        color.print_error(f"网站分析失败: {e}")
        return 1

    if report.errors:
        for err in report.errors:
            color.print_warning(err)

    color.print_success(f"网站分析完成: {report.title or report.domain}")

    # 步骤2: 生成代码
    color.print_info("步骤 2/2: 生成MCP Server代码...")
    from webforge_mcp.generator import MCPGenerator

    generator = MCPGenerator(verbose=args.verbose)
    result = generator.generate(report, language=lang, output_dir=output)

    if result.errors:
        for err in result.errors:
            color.print_error(err)
        return 1

    # 显示结果
    print()
    color.print_success("代码生成完成!")
    print(f"\n{color.bold('生成结果')}")
    print(f"  项目名称: {result.project_name}")
    print(f"  语言:     {lang}")
    print(f"  工具数:   {result.tools_count}")
    print(f"  资源数:   {result.resources_count}")
    print(f"  提示数:   {result.prompts_count}")
    print(f"  代码长度: {len(result.code)} 字符")

    if result.files:
        print(f"\n{color.bold('生成文件')}")
        for f in result.files:
            color.print_info(f["path"])

    return 0


def cmd_test(args: argparse.Namespace) -> int:
    """
    处理test命令 - 测试MCP Server

    Args:
        args: 命令行参数

    Returns:
        退出码
    """
    color = ColorOutput(no_color=args.no_color)

    print(f"\n{color.bold('WebForge-MCP')} - MCP Server 测试")
    print(f"{'=' * 50}\n")

    server_path = args.server_path
    print(f"  Server: {color.cyan(server_path)}")
    print()

    from webforge_mcp.tester import MCPServerTester

    tester = MCPServerTester(verbose=args.verbose)
    report = tester.test_server(server_path)
    tester.print_report(report)

    return 0 if report.success_rate >= 80 else 1


def cmd_export(args: argparse.Namespace) -> int:
    """
    处理export命令 - 导出

    Args:
        args: 命令行参数

    Returns:
        退出码
    """
    color = ColorOutput(no_color=args.no_color)

    print(f"\n{color.bold('WebForge-MCP')} - 导出")
    print(f"{'=' * 50}\n")

    url = args.url
    fmt = args.format or "python"
    output = args.output or "./output"

    print(f"  目标: {color.cyan(url)}")
    print(f"  格式: {color.cyan(fmt)}")
    print(f"  输出: {color.cyan(output)}")
    print()

    # 分析网站
    color.print_info("正在分析网站...")
    from webforge_mcp.analyzer import WebsiteAnalyzer
    try:
        analyzer = WebsiteAnalyzer(timeout=args.timeout, verbose=args.verbose)
        report = analyzer.analyze(url)
    except Exception as e:
        color.print_error(f"网站分析失败: {e}")
        return 1

    if report.errors:
        for err in report.errors:
            color.print_warning(err)

    # 导出
    color.print_info(f"正在导出为 {fmt} 格式...")
    from webforge_mcp.exporter import Exporter

    exporter = Exporter(verbose=args.verbose)
    result = exporter.export(report, fmt=fmt, output_dir=output)

    if result.errors:
        for err in result.errors:
            color.print_error(err)
        return 1

    # 显示结果
    print()
    color.print_success("导出完成!")
    print(f"\n{color.bold('导出文件')}")
    for f in result.files:
        color.print_info(f["path"])

    return 0


def cmd_version(args: argparse.Namespace) -> int:
    """显示版本信息"""
    color = ColorOutput(no_color=args.no_color)
    print(f"\n  {color.bold('WebForge-MCP')} v{__version__}")
    print(f"  轻量级终端网站智能MCP Server生成引擎\n")

    deps = check_dependencies()
    print(f"  可选依赖:")
    for dep_name, available in deps.items():
        status = color.green("已安装") if available else color.dim("未安装")
        print(f"    {dep_name:12s} {status}")
    print()

    return 0


# ============================================================
# 参数解析
# ============================================================

def build_parser() -> argparse.ArgumentParser:
    """
    构建命令行参数解析器

    Returns:
        argparse.ArgumentParser: 参数解析器
    """
    parser = argparse.ArgumentParser(
        prog="webforge-mcp",
        description="WebForge-MCP - 轻量级终端网站智能MCP Server生成引擎",
        epilog="使用 'webforge-mcp <command> --help' 查看各命令的详细帮助",
    )
    parser.add_argument(
        "--version",
        action="store_true",
        help="显示版本信息",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        default=False,
        help="禁用彩色输出",
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # analyze 命令
    analyze_parser = subparsers.add_parser(
        "analyze",
        help="分析网站结构和内容",
        description="分析目标网站，提取页面结构、API端点、数据模式等信息",
    )
    analyze_parser.add_argument(
        "url",
        help="目标网站URL",
    )
    analyze_parser.add_argument(
        "--output", "-o",
        help="分析报告输出路径（JSON格式）",
        default=None,
    )
    analyze_parser.add_argument(
        "--timeout", "-t",
        type=int,
        default=15,
        help="HTTP请求超时时间（秒），默认15",
    )
    analyze_parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="显示详细输出",
    )

    # generate 命令
    generate_parser = subparsers.add_parser(
        "generate",
        help="生成MCP Server代码",
        description="根据网站分析结果生成MCP协议Server代码",
    )
    generate_parser.add_argument(
        "url",
        help="目标网站URL",
    )
    generate_parser.add_argument(
        "--lang", "-l",
        choices=["python", "typescript", "ts"],
        default="python",
        help="输出语言（默认: python）",
    )
    generate_parser.add_argument(
        "--output", "-o",
        help="输出目录（默认: ./output）",
        default=None,
    )
    generate_parser.add_argument(
        "--timeout", "-t",
        type=int,
        default=15,
        help="HTTP请求超时时间（秒），默认15",
    )
    generate_parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="显示详细输出",
    )

    # test 命令
    test_parser = subparsers.add_parser(
        "test",
        help="测试MCP Server",
        description="启动并测试生成的MCP Server",
    )
    test_parser.add_argument(
        "server_path",
        help="MCP Server文件路径",
    )
    test_parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="显示详细输出",
    )

    # export 命令
    export_parser = subparsers.add_parser(
        "export",
        help="导出为多种格式",
        description="将分析结果导出为Python/TypeScript/JSON Schema等格式",
    )
    export_parser.add_argument(
        "url",
        help="目标网站URL",
    )
    export_parser.add_argument(
        "--format", "-f",
        choices=["python", "typescript", "ts", "json", "project"],
        default="python",
        help="导出格式（默认: python）",
    )
    export_parser.add_argument(
        "--output", "-o",
        help="输出目录（默认: ./output）",
        default=None,
    )
    export_parser.add_argument(
        "--timeout", "-t",
        type=int,
        default=15,
        help="HTTP请求超时时间（秒），默认15",
    )
    export_parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="显示详细输出",
    )

    return parser


# ============================================================
# 主入口
# ============================================================

def main(argv: Sequence[str] | None = None) -> int:
    """
    CLI主入口函数

    Args:
        argv: 命令行参数（为None时使用sys.argv）

    Returns:
        退出码（0=成功，非0=失败）
    """
    parser = build_parser()
    args = parser.parse_args(argv)

    # 处理 --version
    if args.version or args.command is None:
        return cmd_version(args)

    # 分发到对应命令
    command_handlers = {
        "analyze": cmd_analyze,
        "generate": cmd_generate,
        "test": cmd_test,
        "export": cmd_export,
    }

    handler = command_handlers.get(args.command)
    if handler is None:
        parser.print_help()
        return 1

    try:
        return handler(args)
    except KeyboardInterrupt:
        print("\n\n  操作已取消。")
        return 130
    except Exception as e:
        color = ColorOutput(no_color=getattr(args, "no_color", False))
        color.print_error(f"发生未预期的错误: {e}")
        if getattr(args, "verbose", False):
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
