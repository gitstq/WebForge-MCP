"""
WebForge-MCP - 轻量级终端网站智能MCP Server生成引擎

通过分析目标网站的结构、API端点和数据模式，自动生成符合MCP协议规范的Server代码。
支持Python和TypeScript两种输出语言，零核心外部依赖。

版本: 0.1.0
许可: MIT
Python: >= 3.10
"""

__version__ = "0.1.0"
__author__ = "WebForge-MCP Contributors"
__license__ = "MIT"

# 尝试导入可选依赖，不可用时提供优雅降级
try:
    from rich.console import Console

    HAS_RICH = True
except ImportError:
    HAS_RICH = False

try:
    import requests as _requests

    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False


def get_version() -> str:
    """获取当前版本号"""
    return __version__


def check_dependencies() -> dict:
    """
    检查可选依赖的安装状态

    Returns:
        dict: 包含各可选依赖是否可用的状态字典
    """
    return {
        "rich": HAS_RICH,
        "requests": HAS_REQUESTS,
    }
