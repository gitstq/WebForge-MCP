"""
内置测试服务器 - 启动生成的MCP Server进行验证

通过发送标准MCP协议请求来验证生成的MCP Server是否正常工作，
并输出详细的测试报告。
"""

import json
import subprocess
import sys
import time
from dataclasses import dataclass, field
from typing import Any

from webforge_mcp.utils import (
    file_exists,
    format_json,
    get_file_extension,
    read_file,
    validate_json,
)


@dataclass
class TestCase:
    """单个测试用例"""
    name: str
    method: str
    params: dict[str, Any]
    expected_contains: list[str] = field(default_factory=list)
    description: str = ""


@dataclass
class TestResult:
    """单个测试结果"""
    name: str
    passed: bool
    response: dict[str, Any] | None = None
    error: str = ""
    duration_ms: float = 0.0
    details: str = ""


@dataclass
class TestReport:
    """测试报告"""
    server_path: str = ""
    total: int = 0
    passed: int = 0
    failed: int = 0
    errors: int = 0
    results: list[TestResult] = field(default_factory=list)
    start_time: str = ""
    end_time: str = ""
    duration_ms: float = 0.0

    @property
    def success_rate(self) -> float:
        """计算成功率"""
        if self.total == 0:
            return 0.0
        return (self.passed / self.total) * 100


class MCPServerTester:
    """
    MCP Server 测试器

    启动生成的MCP Server进程，通过stdin发送MCP协议请求，
    验证Server的响应是否符合预期。
    """

    def __init__(self, verbose: bool = False):
        """
        初始化测试器

        Args:
            verbose: 是否输出详细日志
        """
        self.verbose = verbose

    def _log(self, message: str) -> None:
        """输出日志"""
        if self.verbose:
            print(f"[测试器] {message}")

    def test_server(self, server_path: str) -> TestReport:
        """
        测试MCP Server

        Args:
            server_path: Server文件路径

        Returns:
            TestReport: 测试报告
        """
        from datetime import datetime

        report = TestReport(server_path=server_path)
        report.start_time = datetime.now().isoformat()
        start_ms = time.time() * 1000

        # 验证文件存在
        if not file_exists(server_path):
            report.errors += 1
            report.results.append(TestResult(
                name="文件检查",
                passed=False,
                error=f"文件不存在: {server_path}",
            ))
            return report

        # 检查文件类型
        ext = get_file_extension(server_path)
        if ext not in ("py", "js", "ts"):
            report.errors += 1
            report.results.append(TestResult(
                name="文件类型检查",
                passed=False,
                error=f"不支持的文件类型: .{ext}，仅支持 .py, .js, .ts",
            ))
            return report

        # 验证代码语法
        syntax_result = self._test_syntax(server_path, ext)
        report.results.append(syntax_result)
        if not syntax_result.passed:
            report.failed += 1
            return report
        report.passed += 1

        # 定义测试用例
        test_cases = self._build_test_cases()

        # 运行测试
        for case in test_cases:
            result = self._run_test_case(server_path, ext, case)
            report.results.append(result)
            report.total += 1
            if result.passed:
                report.passed += 1
            else:
                report.failed += 1

        report.end_time = datetime.now().isoformat()
        report.duration_ms = time.time() * 1000 - start_ms
        report.total = len(report.results)

        return report

    def _test_syntax(self, filepath: str, ext: str) -> TestResult:
        """
        测试代码语法是否正确

        Args:
            filepath: 文件路径
            ext: 文件扩展名

        Returns:
            TestResult: 测试结果
        """
        start_ms = time.time() * 1000

        try:
            if ext == "py":
                # Python语法检查
                result = subprocess.run(
                    [sys.executable, "-m", "py_compile", filepath],
                    capture_output=True,
                    text=True,
                    timeout=10,
                )
                if result.returncode == 0:
                    return TestResult(
                        name="语法检查",
                        passed=True,
                        duration_ms=time.time() * 1000 - start_ms,
                        details="Python语法检查通过",
                    )
                else:
                    return TestResult(
                        name="语法检查",
                        passed=False,
                        error=result.stderr,
                        duration_ms=time.time() * 1000 - start_ms,
                    )
            elif ext in ("js", "ts"):
                # 对于JS/TS，检查文件是否可读且包含基本结构
                content = read_file(filepath)
                if "Server" in content or "MCPServer" in content or "server" in content:
                    return TestResult(
                        name="语法检查",
                        passed=True,
                        duration_ms=time.time() * 1000 - start_ms,
                        details=f"{ext.upper()} 文件结构检查通过（注意：完整语法检查需要安装对应编译器）",
                    )
                else:
                    return TestResult(
                        name="语法检查",
                        passed=False,
                        error="文件中未找到MCP Server相关结构",
                        duration_ms=time.time() * 1000 - start_ms,
                    )
        except subprocess.TimeoutExpired:
            return TestResult(
                name="语法检查",
                passed=False,
                error="语法检查超时",
                duration_ms=time.time() * 1000 - start_ms,
            )
        except Exception as e:
            return TestResult(
                name="语法检查",
                passed=False,
                error=str(e),
                duration_ms=time.time() * 1000 - start_ms,
            )

        return TestResult(
            name="语法检查",
            passed=False,
            error="未知错误",
            duration_ms=time.time() * 1000 - start_ms,
        )

    def _build_test_cases(self) -> list[TestCase]:
        """构建标准MCP协议测试用例"""
        return [
            TestCase(
                name="initialize",
                method="initialize",
                params={
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {"name": "test-client", "version": "1.0.0"},
                },
                expected_contains=["protocolVersion", "capabilities", "serverInfo"],
                description="测试initialize握手",
            ),
            TestCase(
                name="tools/list",
                method="tools/list",
                params={},
                expected_contains=["tools"],
                description="测试工具列表",
            ),
            TestCase(
                name="resources/list",
                method="resources/list",
                params={},
                expected_contains=["resources"],
                description="测试资源列表",
            ),
            TestCase(
                name="prompts/list",
                method="prompts/list",
                params={},
                expected_contains=["prompts"],
                description="测试提示列表",
            ),
            TestCase(
                name="ping",
                method="ping",
                params={},
                expected_contains=[],
                description="测试ping",
            ),
        ]

    def _run_test_case(
        self, server_path: str, ext: str, case: TestCase
    ) -> TestResult:
        """
        运行单个测试用例

        通过启动Server进程并发送MCP请求来测试。

        Args:
            server_path: Server文件路径
            ext: 文件扩展名
            case: 测试用例

        Returns:
            TestResult: 测试结果
        """
        start_ms = time.time() * 1000

        # 构造JSON-RPC请求
        request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": case.method,
            "params": case.params,
        }
        request_str = json.dumps(request, ensure_ascii=False)

        try:
            # 启动Server进程
            if ext == "py":
                cmd = [sys.executable, server_path]
            elif ext in ("js", "ts"):
                cmd = ["node", server_path]
            else:
                return TestResult(
                    name=case.name,
                    passed=False,
                    error=f"不支持的文件类型: {ext}",
                    duration_ms=time.time() * 1000 - start_ms,
                )

            self._log(f"启动进程: {' '.join(cmd)}")

            proc = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )

            # 发送请求并等待响应
            try:
                stdout, stderr = proc.communicate(
                    input=request_str + "\n", timeout=10
                )
            except subprocess.TimeoutExpired:
                proc.kill()
                return TestResult(
                    name=case.name,
                    passed=False,
                    error="请求超时（10秒）",
                    duration_ms=time.time() * 1000 - start_ms,
                )

            # 解析响应
            response_lines = stdout.strip().split("\n")
            if not response_lines or not response_lines[0]:
                return TestResult(
                    name=case.name,
                    passed=False,
                    error="Server无响应输出",
                    stderr_output=stderr[:500],
                    duration_ms=time.time() * 1000 - start_ms,
                )

            last_line = response_lines[-1]
            is_valid, response_data, error_msg = validate_json(last_line)

            if not is_valid:
                return TestResult(
                    name=case.name,
                    passed=False,
                    error=f"响应JSON解析失败: {error_msg}",
                    details=f"原始输出: {last_line[:200]}",
                    duration_ms=time.time() * 1000 - start_ms,
                )

            # 验证响应格式
            if "result" not in response_data and "error" not in response_data:
                return TestResult(
                    name=case.name,
                    passed=False,
                    error="响应中缺少result或error字段",
                    response=response_data,
                    duration_ms=time.time() * 1000 - start_ms,
                )

            # 检查是否有错误
            if "error" in response_data:
                error_info = response_data["error"]
                # ping方法可能返回空结果
                if case.method == "ping" and "result" in response_data:
                    pass  # ping成功
                else:
                    return TestResult(
                        name=case.name,
                        passed=False,
                        error=f"Server返回错误: {error_info.get('message', '未知错误')}",
                        response=response_data,
                        duration_ms=time.time() * 1000 - start_ms,
                    )

            # 验证预期内容
            result_data = response_data.get("result", {})
            details = format_json(result_data, indent=2)

            if case.expected_contains:
                result_str = json.dumps(result_data, ensure_ascii=False)
                missing = [
                    key for key in case.expected_contains
                    if key not in result_str
                ]
                if missing:
                    return TestResult(
                        name=case.name,
                        passed=False,
                        error=f"响应中缺少预期字段: {', '.join(missing)}",
                        response=response_data,
                        details=details,
                        duration_ms=time.time() * 1000 - start_ms,
                    )

            return TestResult(
                name=case.name,
                passed=True,
                response=response_data,
                details=details[:500],
                duration_ms=time.time() * 1000 - start_ms,
            )

        except FileNotFoundError:
            return TestResult(
                name=case.name,
                passed=False,
                error=f"找不到执行程序: {'python' if ext == 'py' else 'node'}",
                duration_ms=time.time() * 1000 - start_ms,
            )
        except Exception as e:
            return TestResult(
                name=case.name,
                passed=False,
                error=f"测试执行异常: {e}",
                duration_ms=time.time() * 1000 - start_ms,
            )

    def print_report(self, report: TestReport) -> None:
        """
        打印测试报告到控制台

        Args:
            report: 测试报告
        """
        # 使用rich美化输出（如果可用）
        try:
            from webforge_mcp import HAS_RICH
            if HAS_RICH:
                self._print_rich_report(report)
                return
        except Exception:
            pass

        # 使用普通文本输出
        self._print_plain_report(report)

    def _print_plain_report(self, report: TestReport) -> None:
        """使用纯文本打印报告"""
        print("\n" + "=" * 60)
        print("  MCP Server 测试报告")
        print("=" * 60)
        print(f"  Server路径: {report.server_path}")
        print(f"  开始时间:   {report.start_time}")
        print(f"  结束时间:   {report.end_time}")
        print(f"  总耗时:     {report.duration_ms:.0f}ms")
        print("-" * 60)

        for result in report.results:
            status = "PASS" if result.passed else "FAIL"
            symbol = "[OK]" if result.passed else "[X]"
            print(f"  {symbol} {result.name} ({result.duration_ms:.0f}ms)")
            if not result.passed and result.error:
                print(f"       错误: {result.error[:100]}")
            if result.details and self.verbose:
                print(f"       详情: {result.details[:200]}")

        print("-" * 60)
        print(f"  总计: {report.total} | 通过: {report.passed} | "
              f"失败: {report.failed} | 成功率: {report.success_rate:.1f}%")
        print("=" * 60 + "\n")

    def _print_rich_report(self, report: TestReport) -> None:
        """使用rich库打印美化的报告"""
        from rich.console import Console
        from rich.table import Table
        from rich.panel import Panel

        console = Console()

        # 标题
        console.print(Panel(
            f"[bold]MCP Server 测试报告[/bold]\n"
            f"Server: {report.server_path}\n"
            f"耗时: {report.duration_ms:.0f}ms",
            title="WebForge-MCP Tester",
        ))

        # 结果表格
        table = Table(title="测试结果")
        table.add_column("状态", style="bold", width=6)
        table.add_column("测试名称", width=20)
        table.add_column("耗时", width=10, justify="right")
        table.add_column("详情", width=40)

        for result in report.results:
            status = "[green]PASS[/green]" if result.passed else "[red]FAIL[/red]"
            detail = result.error[:40] if result.error else (result.details[:40] if result.details else "-")
            table.add_row(
                status,
                result.name,
                f"{result.duration_ms:.0f}ms",
                detail,
            )

        console.print(table)

        # 总结
        color = "green" if report.success_rate >= 80 else ("yellow" if report.success_rate >= 50 else "red")
        console.print(
            f"\n[{color}]总计: {report.total} | "
            f"通过: {report.passed} | "
            f"失败: {report.failed} | "
            f"成功率: {report.success_rate:.1f}%[/{color}]"
        )


def test_mcp_server(
    server_path: str,
    verbose: bool = False,
) -> TestReport:
    """
    便捷函数：测试MCP Server

    Args:
        server_path: Server文件路径
        verbose: 是否输出详细日志

    Returns:
        TestReport: 测试报告
    """
    tester = MCPServerTester(verbose=verbose)
    report = tester.test_server(server_path)
    tester.print_report(report)
    return report
