"""
工具函数模块 - URL处理、HTML解析、JSON处理、文件操作等

本模块仅使用Python标准库，提供WebForge-MCP项目所需的所有基础工具函数。
"""

import json
import os
import re
import urllib.parse
import urllib.request
import ssl
from html.parser import HTMLParser
from pathlib import Path
from typing import Any


# ============================================================
# URL 处理工具
# ============================================================

def normalize_url(url: str) -> str:
    """
    规范化URL，确保格式正确

    Args:
        url: 待规范化的URL字符串

    Returns:
        规范化后的URL字符串
    """
    url = url.strip()
    # 如果没有协议前缀，默认添加 https
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    # 移除末尾的斜杠
    parsed = urllib.parse.urlparse(url)
    if parsed.path:
        path = parsed.path.rstrip("/")
        url = urllib.parse.urlunparse(parsed._replace(path=path))
    return url


def validate_url(url: str) -> bool:
    """
    验证URL格式是否合法

    Args:
        url: 待验证的URL字符串

    Returns:
        URL是否合法
    """
    try:
        result = urllib.parse.urlparse(url)
        return all([
            result.scheme in ("http", "https"),
            result.netloc,  # 域名不为空
            "." in result.netloc,  # 域名中包含点号
        ])
    except Exception:
        return False


def extract_domain(url: str) -> str:
    """
    从URL中提取域名

    Args:
        url: URL字符串

    Returns:
        域名字符串（不含协议和路径）
    """
    parsed = urllib.parse.urlparse(normalize_url(url))
    return parsed.netloc


def extract_base_url(url: str) -> str:
    """
    从URL中提取基础URL（协议+域名）

    Args:
        url: URL字符串

    Returns:
        基础URL字符串
    """
    parsed = urllib.parse.urlparse(normalize_url(url))
    return f"{parsed.scheme}://{parsed.netloc}"


def resolve_url(base_url: str, relative_url: str) -> str:
    """
    将相对URL解析为绝对URL

    Args:
        base_url: 基础URL
        relative_url: 相对URL

    Returns:
        解析后的绝对URL
    """
    return urllib.parse.urljoin(base_url, relative_url)


def is_same_domain(url1: str, url2: str) -> bool:
    """
    判断两个URL是否属于同一域名

    Args:
        url1: 第一个URL
        url2: 第二个URL

    Returns:
        是否属于同一域名
    """
    domain1 = extract_domain(url1).lower()
    domain2 = extract_domain(url2).lower()
    return domain1 == domain2


# ============================================================
# HTML 解析工具
# ============================================================

class HTMLTagExtractor(HTMLParser):
    """
    自定义HTML解析器，用于提取特定标签及其属性
    """

    def __init__(self, target_tags: list[str] | None = None):
        """
        初始化解析器

        Args:
            target_tags: 需要提取的目标标签列表，为None时提取所有标签
        """
        super().__init__()
        self.target_tags = set(t.lower() for t in (target_tags or []))
        self.results: list[dict[str, Any]] = []
        self._current_data = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """处理开始标签"""
        tag_lower = tag.lower()
        if not self.target_tags or tag_lower in self.target_tags:
            attr_dict = {k: v for k, v in attrs if v is not None}
            self.results.append({
                "tag": tag_lower,
                "attrs": attr_dict,
                "data": "",
            })

    def handle_data(self, data: str) -> None:
        """处理标签内的文本数据"""
        if self.results:
            self.results[-1]["data"] += data.strip()

    def get_results(self) -> list[dict[str, Any]]:
        """获取解析结果"""
        return [r for r in self.results if r["data"] or r["attrs"]]


class HTMLMetaExtractor(HTMLParser):
    """
    专门用于提取HTML meta标签信息的解析器
    """

    def __init__(self):
        super().__init__()
        self.metas: list[dict[str, str]] = []
        self.title: str = ""
        self._in_title = False
        self._title_data = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """处理开始标签"""
        if tag.lower() == "meta":
            attr_dict = {k.lower(): (v or "") for k, v in attrs}
            if "name" in attr_dict or "property" in attr_dict or "charset" in attr_dict:
                self.metas.append(attr_dict)
        elif tag.lower() == "title":
            self._in_title = True
            self._title_data = ""

    def handle_endtag(self, tag: str) -> None:
        """处理结束标签"""
        if tag.lower() == "title" and self._in_title:
            self._in_title = False
            self.title = self._title_data.strip()

    def handle_data(self, data: str) -> None:
        """处理文本数据"""
        if self._in_title:
            self._title_data += data

    def get_meta_by_name(self, name: str) -> str:
        """根据name属性获取meta标签的content"""
        name = name.lower()
        for meta in self.metas:
            if meta.get("name", "").lower() == name:
                return meta.get("content", "")
        return ""

    def get_meta_by_property(self, property_name: str) -> str:
        """根据property属性获取meta标签的content"""
        property_name = property_name.lower()
        for meta in self.metas:
            if meta.get("property", "").lower() == property_name:
                return meta.get("content", "")
        return ""


def extract_tags(html: str, tags: list[str] | None = None) -> list[dict[str, Any]]:
    """
    从HTML中提取指定标签

    Args:
        html: HTML字符串
        tags: 要提取的标签列表，为None时提取所有标签

    Returns:
        标签信息列表，每个元素包含tag、attrs、data字段
    """
    extractor = HTMLTagExtractor(tags)
    try:
        extractor.feed(html)
    except Exception:
        pass
    return extractor.get_results()


def extract_meta(html: str) -> dict[str, str]:
    """
    从HTML中提取meta信息

    Args:
        html: HTML字符串

    Returns:
        包含title、description、keywords等meta信息的字典
    """
    extractor = HTMLMetaExtractor()
    try:
        extractor.feed(html)
    except Exception:
        pass

    return {
        "title": extractor.title,
        "description": extractor.get_meta_by_name("description"),
        "keywords": extractor.get_meta_by_name("keywords"),
        "og:title": extractor.get_meta_by_property("og:title"),
        "og:description": extractor.get_meta_by_property("og:description"),
        "og:type": extractor.get_meta_by_property("og:type"),
        "viewport": extractor.get_meta_by_name("viewport"),
        "charset": next(
            (m.get("charset", "") for m in extractor.metas if "charset" in m), ""
        ),
    }


def extract_links(html: str, base_url: str = "") -> list[dict[str, str]]:
    """
    从HTML中提取所有链接

    Args:
        html: HTML字符串
        base_url: 用于解析相对链接的基础URL

    Returns:
        链接信息列表，每个元素包含href和text字段
    """
    links = []
    extractor = HTMLTagExtractor(["a"])
    try:
        extractor.feed(html)
    except Exception:
        return links

    for item in extractor.get_results():
        href = item["attrs"].get("href", "")
        if href:
            # 跳过锚点链接和javascript链接
            if href.startswith("#") or href.startswith("javascript:"):
                continue
            if base_url:
                href = resolve_url(base_url, href)
            links.append({
                "href": href,
                "text": item["data"][:200],  # 限制文本长度
            })
    return links


def extract_forms(html: str) -> list[dict[str, Any]]:
    """
    从HTML中提取所有表单信息

    Args:
        html: HTML字符串

    Returns:
        表单信息列表
    """
    forms = []
    extractor = HTMLTagExtractor(["form", "input", "select", "textarea", "button"])
    try:
        extractor.feed(html)
    except Exception:
        return forms

    current_form: dict[str, Any] | None = None
    for item in extractor.results:
        tag = item["tag"]
        if tag == "form":
            if current_form:
                forms.append(current_form)
            current_form = {
                "action": item["attrs"].get("action", ""),
                "method": item["attrs"].get("method", "GET").upper(),
                "inputs": [],
            }
        elif current_form is not None and tag in ("input", "select", "textarea", "button"):
            input_info = {
                "type": item["attrs"].get("type", "text"),
                "name": item["attrs"].get("name", ""),
                "placeholder": item["attrs"].get("placeholder", ""),
                "tag": tag,
            }
            # 移除空值字段
            current_form["inputs"].append({
                k: v for k, v in input_info.items() if v
            })

    if current_form:
        forms.append(current_form)
    return forms


def extract_scripts(html: str) -> list[dict[str, str]]:
    """
    从HTML中提取所有script标签信息

    Args:
        html: HTML字符串

    Returns:
        script信息列表，包含src和type字段
    """
    scripts = []
    extractor = HTMLTagExtractor(["script"])
    try:
        extractor.feed(html)
    except Exception:
        return scripts

    for item in extractor.get_results():
        src = item["attrs"].get("src", "")
        script_type = item["attrs"].get("type", "")
        scripts.append({
            "src": src,
            "type": script_type if script_type else "text/javascript",
        })
    return scripts


def clean_html(html: str) -> str:
    """
    清洗HTML，移除注释、多余空白等

    Args:
        html: 原始HTML字符串

    Returns:
        清洗后的HTML字符串
    """
    # 移除HTML注释
    html = re.sub(r"<!--.*?-->", "", html, flags=re.DOTALL)
    # 移除多余空行
    html = re.sub(r"\n\s*\n", "\n", html)
    return html.strip()


# ============================================================
# HTTP 请求工具
# ============================================================

def fetch_url(url: str, timeout: int = 15, user_agent: str | None = None) -> str:
    """
    使用标准库urllib获取URL内容

    Args:
        url: 目标URL
        timeout: 超时时间（秒）
        user_agent: 自定义User-Agent

    Returns:
        响应内容字符串

    Raises:
        ValueError: URL无效
        urllib.error.URLError: 请求失败
    """
    if not validate_url(url):
        raise ValueError(f"无效的URL: {url}")

    url = normalize_url(url)

    # 创建不验证SSL的上下文（兼容性考虑）
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    headers = {
        "User-Agent": user_agent or (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    }

    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=timeout, context=ctx) as response:
        # 尝试检测编码
        content_type = response.headers.get("Content-Type", "")
        charset = "utf-8"
        charset_match = re.search(r"charset=([a-zA-Z0-9_-]+)", content_type)
        if charset_match:
            charset = charset_match.group(1)

        raw_data = response.read()
        try:
            return raw_data.decode(charset)
        except (UnicodeDecodeError, LookupError):
            return raw_data.decode("utf-8", errors="replace")


def fetch_url_with_requests(url: str, timeout: int = 15) -> str:
    """
    使用requests库获取URL内容（可选依赖）

    Args:
        url: 目标URL
        timeout: 超时时间（秒）

    Returns:
        响应内容字符串

    Raises:
        ImportError: requests未安装
        ValueError: URL无效
    """
    from webforge_mcp import HAS_REQUESTS

    if not HAS_REQUESTS:
        raise ImportError("requests库未安装，请使用 pip install requests 安装")

    import requests

    if not validate_url(url):
        raise ValueError(f"无效的URL: {url}")

    url = normalize_url(url)
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
    }
    response = requests.get(url, headers=headers, timeout=timeout, verify=False)
    response.raise_for_status()
    return response.text


# ============================================================
# JSON 处理工具
# ============================================================

def format_json(data: Any, indent: int = 2, ensure_ascii: bool = False) -> str:
    """
    格式化JSON数据为美观的字符串

    Args:
        data: 要格式化的数据
        indent: 缩进空格数
        ensure_ascii: 是否转义非ASCII字符

    Returns:
        格式化后的JSON字符串
    """
    return json.dumps(data, indent=indent, ensure_ascii=ensure_ascii, default=str)


def validate_json(json_str: str) -> tuple[bool, Any, str]:
    """
    验证JSON字符串是否合法

    Args:
        json_str: JSON字符串

    Returns:
        元组 (是否合法, 解析后的数据/None, 错误信息/空字符串)
    """
    try:
        data = json.loads(json_str)
        return True, data, ""
    except json.JSONDecodeError as e:
        return False, None, f"JSON解析错误: {e}"
    except Exception as e:
        return False, None, f"未知错误: {e}"


def load_json_file(filepath: str) -> dict:
    """
    从文件加载JSON数据

    Args:
        filepath: JSON文件路径

    Returns:
        解析后的字典

    Raises:
        FileNotFoundError: 文件不存在
        json.JSONDecodeError: JSON格式错误
    """
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json_file(data: Any, filepath: str, indent: int = 2) -> None:
    """
    保存数据到JSON文件

    Args:
        data: 要保存的数据
        filepath: 目标文件路径
        indent: 缩进空格数
    """
    Path(filepath).parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=indent, ensure_ascii=False, default=str)


# ============================================================
# 文件操作工具
# ============================================================

def ensure_directory(path: str) -> Path:
    """
    确保目录存在，不存在则创建

    Args:
        path: 目录路径

    Returns:
        Path对象
    """
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def write_file(filepath: str, content: str, encoding: str = "utf-8") -> Path:
    """
    写入文件，自动创建父目录

    Args:
        filepath: 文件路径
        content: 文件内容
        encoding: 文件编码

    Returns:
        文件的Path对象
    """
    p = Path(filepath)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding=encoding) as f:
        f.write(content)
    return p


def read_file(filepath: str, encoding: str = "utf-8") -> str:
    """
    读取文件内容

    Args:
        filepath: 文件路径
        encoding: 文件编码

    Returns:
        文件内容字符串

    Raises:
        FileNotFoundError: 文件不存在
    """
    with open(filepath, "r", encoding=encoding) as f:
        return f.read()


def file_exists(filepath: str) -> bool:
    """检查文件是否存在"""
    return Path(filepath).exists()


def get_file_extension(filepath: str) -> str:
    """获取文件扩展名（小写，不含点号）"""
    return Path(filepath).suffix.lstrip(".").lower()


# ============================================================
# 文本处理工具
# ============================================================

def truncate_text(text: str, max_length: int = 200, suffix: str = "...") -> str:
    """
    截断文本到指定长度

    Args:
        text: 原始文本
        max_length: 最大长度
        suffix: 截断后缀

    Returns:
        截断后的文本
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def snake_to_camel(name: str) -> str:
    """
    将snake_case转换为camelCase

    Args:
        name: snake_case字符串

    Returns:
        camelCase字符串
    """
    components = name.split("_")
    return components[0] + "".join(x.title() for x in components[1:])


def snake_to_pascal(name: str) -> str:
    """
    将snake_case转换为PascalCase

    Args:
        name: snake_case字符串

    Returns:
        PascalCase字符串
    """
    return "".join(x.title() for x in name.split("_"))


def sanitize_filename(name: str) -> str:
    """
    清理文件名，移除非法字符

    Args:
        name: 原始文件名

    Returns:
        清理后的安全文件名
    """
    # 移除或替换非法字符
    name = re.sub(r'[<>:"/\\|?*]', "_", name)
    name = re.sub(r"\s+", "_", name)
    return name.strip("_")[:200]


# ============================================================
# 技术栈检测工具
# ============================================================

def detect_tech_stack(html: str, scripts: list[dict[str, str]]) -> list[str]:
    """
    通过HTML内容和script标签检测网站使用的技术栈

    Args:
        html: HTML字符串
        scripts: script标签信息列表

    Returns:
        检测到的技术列表
    """
    techs = []
    html_lower = html.lower()

    # 检测前端框架
    framework_patterns = {
        "React": [
            'react', 'reactdom', 'react.js', 'react.min.js',
            'data-reactroot', 'data-reactid', '__next',
        ],
        "Vue.js": [
            'vue.js', 'vue.min.js', 'v-cloak', 'v-bind', 'v-model',
            '__vue__', 'nuxt',
        ],
        "Angular": [
            'ng-app', 'ng-controller', 'ng-model', 'angular',
            'ng-version',
        ],
        "Svelte": [
            '__svelte', 'svelte',
        ],
        "jQuery": [
            'jquery', 'jquery.min.js',
        ],
        "Bootstrap": [
            'bootstrap', 'bootstrap.min.css', 'bootstrap.min.js',
        ],
        "Tailwind CSS": [
            'tailwind', 'tailwindcss',
        ],
        "Next.js": [
            '__next', '_next', 'next/link',
        ],
        "Nuxt.js": [
            '__nuxt', '_nuxt', 'nuxt-link',
        ],
    }

    for tech, patterns in framework_patterns.items():
        for pattern in patterns:
            if pattern.lower() in html_lower:
                techs.append(tech)
                break

    # 通过script src检测
    for script in scripts:
        src = script.get("src", "").lower()
        if not src:
            continue
        if "react" in src and "react" not in techs:
            techs.append("React")
        if "vue" in src and "Vue.js" not in techs:
            techs.append("Vue.js")
        if "angular" in src and "Angular" not in techs:
            techs.append("Angular")
        if "jquery" in src and "jQuery" not in techs:
            techs.append("jQuery")
        if "bootstrap" in src and "Bootstrap" not in techs:
            techs.append("Bootstrap")
        if "tailwind" in src and "Tailwind CSS" not in techs:
            techs.append("Tailwind CSS")

    # 去重并保持顺序
    seen = set()
    unique_techs = []
    for tech in techs:
        if tech not in seen:
            seen.add(tech)
            unique_techs.append(tech)

    return unique_techs
