"""
网站分析引擎 - 分析URL，提取页面结构、API端点、数据模式

使用标准库urllib获取网页内容，html.parser解析HTML结构，
智能提取页面信息并生成结构化的分析报告。
"""

import re
import time
from dataclasses import dataclass, field
from typing import Any

from webforge_mcp.utils import (
    clean_html,
    detect_tech_stack,
    extract_domain,
    extract_forms,
    extract_links,
    extract_meta,
    extract_scripts,
    extract_tags,
    fetch_url,
    is_same_domain,
    normalize_url,
    resolve_url,
    validate_url,
)


@dataclass
class AnalysisReport:
    """
    网站分析报告数据类

    包含网站分析的完整结果，包括基本信息、页面结构、
    API端点、表单、技术栈等。
    """
    # 基本信息
    url: str = ""
    domain: str = ""
    base_url: str = ""
    timestamp: str = ""

    # 页面信息
    title: str = ""
    description: str = ""
    keywords: list[str] = field(default_factory=list)
    meta_info: dict[str, str] = field(default_factory=dict)

    # 页面结构
    links: list[dict[str, str]] = field(default_factory=list)
    internal_links: list[dict[str, str]] = field(default_factory=list)
    external_links: list[dict[str, str]] = field(default_factory=list)
    forms: list[dict[str, Any]] = field(default_factory=list)
    scripts: list[dict[str, str]] = field(default_factory=list)
    images: list[dict[str, str]] = field(default_factory=list)

    # API端点
    api_endpoints: list[dict[str, Any]] = field(default_factory=list)

    # 技术栈
    tech_stack: list[str] = field(default_factory=list)

    # 数据模式
    data_patterns: list[dict[str, Any]] = field(default_factory=list)

    # 统计信息
    stats: dict[str, int] = field(default_factory=dict)

    # 错误信息
    errors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """将分析报告转换为字典"""
        return {
            "url": self.url,
            "domain": self.domain,
            "base_url": self.base_url,
            "timestamp": self.timestamp,
            "title": self.title,
            "description": self.description,
            "keywords": self.keywords,
            "meta_info": self.meta_info,
            "links_count": len(self.links),
            "internal_links": self.internal_links[:50],  # 限制数量
            "external_links": self.external_links[:50],
            "forms": self.forms,
            "scripts_count": len(self.scripts),
            "images_count": len(self.images),
            "api_endpoints": self.api_endpoints,
            "tech_stack": self.tech_stack,
            "data_patterns": self.data_patterns,
            "stats": self.stats,
            "errors": self.errors,
        }


class WebsiteAnalyzer:
    """
    网站分析器

    通过分析目标网站的HTML结构，提取页面信息、链接、表单、
    API端点模式和技术栈等信息，生成结构化的分析报告。
    """

    def __init__(self, timeout: int = 15, verbose: bool = False):
        """
        初始化分析器

        Args:
            timeout: HTTP请求超时时间（秒）
            verbose: 是否输出详细日志
        """
        self.timeout = timeout
        self.verbose = verbose
        self._html: str = ""
        self._url: str = ""

    def _log(self, message: str) -> None:
        """输出日志信息"""
        if self.verbose:
            print(f"[分析器] {message}")

    def analyze(self, url: str) -> AnalysisReport:
        """
        分析目标网站

        Args:
            url: 目标网站URL

        Returns:
            AnalysisReport: 分析报告
        """
        from datetime import datetime

        report = AnalysisReport()
        report.timestamp = datetime.now().isoformat()

        # 验证URL
        url = normalize_url(url)
        if not validate_url(url):
            report.errors.append(f"无效的URL: {url}")
            return report

        self._url = url
        report.url = url
        report.domain = extract_domain(url)
        report.base_url = f"{url.split('://')[0]}://{report.domain}"

        self._log(f"开始分析: {url}")

        # 获取网页内容
        try:
            self._log("正在获取网页内容...")
            self._html = fetch_url(url, timeout=self.timeout)
            self._html = clean_html(self._html)
            self._log(f"获取成功，内容长度: {len(self._html)} 字符")
        except Exception as e:
            report.errors.append(f"获取网页失败: {e}")
            self._log(f"获取网页失败: {e}")
            return report

        # 执行各项分析
        self._analyze_meta(report)
        self._analyze_links(report)
        self._analyze_forms(report)
        self._analyze_scripts(report)
        self._analyze_images(report)
        self._analyze_api_endpoints(report)
        self._analyze_data_patterns(report)
        self._compute_stats(report)

        return report

    def analyze_html(self, html: str, url: str = "") -> AnalysisReport:
        """
        直接分析HTML内容（不发起网络请求）

        Args:
            html: HTML字符串
            url: 可选的URL，用于解析相对链接

        Returns:
            AnalysisReport: 分析报告
        """
        from datetime import datetime

        report = AnalysisReport()
        report.timestamp = datetime.now().isoformat()

        self._html = clean_html(html)
        self._url = url or "https://example.com"
        report.url = self._url
        report.domain = extract_domain(self._url)
        report.base_url = f"{self._url.split('://')[0]}://{report.domain}"

        self._analyze_meta(report)
        self._analyze_links(report)
        self._analyze_forms(report)
        self._analyze_scripts(report)
        self._analyze_images(report)
        self._analyze_api_endpoints(report)
        self._analyze_data_patterns(report)
        self._compute_stats(report)

        return report

    def _analyze_meta(self, report: AnalysisReport) -> None:
        """分析页面meta信息"""
        self._log("分析meta信息...")
        meta = extract_meta(self._html)
        report.meta_info = meta
        report.title = meta.get("title", "")
        report.description = meta.get("description", "")

        # 解析关键词
        keywords_str = meta.get("keywords", "")
        if keywords_str:
            report.keywords = [k.strip() for k in keywords_str.split(",") if k.strip()]

        self._log(f"标题: {report.title}")

    def _analyze_links(self, report: AnalysisReport) -> None:
        """分析页面链接"""
        self._log("分析链接...")
        all_links = extract_links(self._html, report.base_url)
        report.links = all_links

        for link in all_links:
            href = link.get("href", "")
            if is_same_domain(href, report.url):
                report.internal_links.append(link)
            else:
                report.external_links.append(link)

        self._log(
            f"链接统计 - 总计: {len(all_links)}, "
            f"内部: {len(report.internal_links)}, "
            f"外部: {len(report.external_links)}"
        )

    def _analyze_forms(self, report: AnalysisReport) -> None:
        """分析页面表单"""
        self._log("分析表单...")
        report.forms = extract_forms(self._html)
        self._log(f"发现 {len(report.forms)} 个表单")

    def _analyze_scripts(self, report: AnalysisReport) -> None:
        """分析页面脚本"""
        self._log("分析脚本...")
        report.scripts = extract_scripts(self._html)

        # 检测技术栈
        report.tech_stack = detect_tech_stack(self._html, report.scripts)
        self._log(f"发现 {len(report.scripts)} 个脚本, 技术栈: {report.tech_stack}")

    def _analyze_images(self, report: AnalysisReport) -> None:
        """分析页面图片"""
        self._log("分析图片...")
        img_tags = extract_tags(self._html, ["img"])
        for img in img_tags:
            src = img["attrs"].get("src", "")
            alt = img["attrs"].get("alt", "")
            if src:
                if not src.startswith(("http://", "https://", "//", "data:")):
                    src = resolve_url(report.base_url, src)
                report.images.append({"src": src, "alt": alt})
        self._log(f"发现 {len(report.images)} 张图片")

    def _analyze_api_endpoints(self, report: AnalysisReport) -> None:
        """
        分析并推测API端点

        通过分析script标签内容、链接模式等推测可能的API端点。
        """
        self._log("分析API端点...")
        endpoints: list[dict[str, Any]] = []
        seen_patterns: set[str] = set()

        # 从script内容中提取API端点模式
        script_tags = extract_tags(self._html, ["script"])
        for script in script_tags:
            content = script.get("data", "")
            if not content:
                continue

            # 匹配常见的API URL模式
            api_patterns = [
                # fetch/axios 调用
                r'(?:fetch|axios|\.get|\.post|\.put|\.delete|\.patch)\s*\(\s*["\']([^"\']+)["\']',
                # API路径
                r'["\'](?:/api/[^"\']+)["\']',
                r'["\'](?:/v\d+/[^"\']+)["\']',
                # RESTful路径
                r'["\'](?:/[a-z]+/[a-z]+(?:/[^"\']*)?)["\']',
            ]

            for pattern in api_patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                for match in matches:
                    # 过滤掉明显不是API的路径
                    if any(skip in match.lower() for skip in [
                        ".css", ".js", ".png", ".jpg", ".svg", ".ico",
                        ".woff", ".ttf", ".eot", "javascript:", "#",
                    ]):
                        continue
                    if match not in seen_patterns:
                        seen_patterns.add(match)
                        # 推测HTTP方法
                        method = "GET"
                        if any(m in content for m in [".post(", ".put(", ".delete(", ".patch("]):
                            if ".post(" in content[content.find(match):content.find(match) + 50]:
                                method = "POST"
                            elif ".put(" in content[content.find(match):content.find(match) + 50]:
                                method = "PUT"
                            elif ".delete(" in content[content.find(match):content.find(match) + 50]:
                                method = "DELETE"
                        endpoints.append({
                            "path": match,
                            "method": method,
                            "source": "script",
                        })

        # 从链接中提取API端点
        for link in report.internal_links:
            href = link.get("href", "")
            if "/api/" in href or "/v1/" in href or "/v2/" in href:
                if href not in seen_patterns:
                    seen_patterns.add(href)
                    endpoints.append({
                        "path": href,
                        "method": "GET",
                        "source": "link",
                    })

        # 从表单action中提取API端点
        for form in report.forms:
            action = form.get("action", "")
            if action and "/api/" in action:
                if action not in seen_patterns:
                    seen_patterns.add(action)
                    endpoints.append({
                        "path": action,
                        "method": form.get("method", "POST"),
                        "source": "form",
                    })

        report.api_endpoints = endpoints
        self._log(f"发现 {len(endpoints)} 个可能的API端点")

    def _analyze_data_patterns(self, report: AnalysisReport) -> None:
        """
        分析页面中的数据模式

        检测JSON数据结构、数据属性等。
        """
        self._log("分析数据模式...")
        patterns: list[dict[str, Any]] = []

        # 检测script中的JSON数据
        script_tags = extract_tags(self._html, ["script"])
        for script in script_tags:
            content = script.get("data", "")
            script_type = script.get("attrs", {}).get("type", "")

            # 检测 application/ld+json (结构化数据)
            if "application/ld+json" in script_type:
                patterns.append({
                    "type": "structured_data",
                    "format": "JSON-LD",
                    "source": "script",
                    "preview": content[:200] if content else "",
                })

            # 检测内联JSON数据
            if content and ("{" in content and "}" in content):
                # 尝试提取JSON对象
                json_matches = re.findall(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', content)
                for match in json_matches[:5]:  # 限制数量
                    if len(match) > 20:
                        patterns.append({
                            "type": "json_data",
                            "format": "JSON",
                            "source": "script",
                            "preview": match[:200],
                        })

        # 检测data-*属性
        all_tags = extract_tags(self._html)
        data_attrs_count = 0
        data_attrs_examples: list[str] = []
        for tag in all_tags:
            for attr_name in tag.get("attrs", {}):
                if attr_name.startswith("data-"):
                    data_attrs_count += 1
                    if len(data_attrs_examples) < 10:
                        data_attrs_examples.append(f"{attr_name}={tag['attrs'][attr_name][:50]}")

        if data_attrs_count > 0:
            patterns.append({
                "type": "data_attributes",
                "format": "HTML attributes",
                "source": "html",
                "count": data_attrs_count,
                "examples": data_attrs_examples,
            })

        report.data_patterns = patterns
        self._log(f"发现 {len(patterns)} 个数据模式")

    def _compute_stats(self, report: AnalysisReport) -> None:
        """计算页面统计信息"""
        report.stats = {
            "html_length": len(self._html),
            "links_total": len(report.links),
            "links_internal": len(report.internal_links),
            "links_external": len(report.external_links),
            "forms_count": len(report.forms),
            "scripts_count": len(report.scripts),
            "images_count": len(report.images),
            "api_endpoints_count": len(report.api_endpoints),
            "tech_stack_count": len(report.tech_stack),
            "data_patterns_count": len(report.data_patterns),
        }


def analyze_website(url: str, timeout: int = 15, verbose: bool = False) -> AnalysisReport:
    """
    便捷函数：分析网站并返回报告

    Args:
        url: 目标网站URL
        timeout: 超时时间
        verbose: 是否输出详细日志

    Returns:
        AnalysisReport: 分析报告
    """
    analyzer = WebsiteAnalyzer(timeout=timeout, verbose=verbose)
    return analyzer.analyze(url)


def analyze_html(html: str, url: str = "") -> AnalysisReport:
    """
    便捷函数：直接分析HTML内容

    Args:
        html: HTML字符串
        url: 可选的URL

    Returns:
        AnalysisReport: 分析报告
    """
    analyzer = WebsiteAnalyzer()
    return analyzer.analyze_html(html, url)
