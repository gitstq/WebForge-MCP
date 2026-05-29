# WebForge-MCP

轻量级终端网站智能MCP Server生成引擎。

通过分析目标网站的结构、API端点和数据模式，自动生成符合MCP协议规范的Server代码。

## 特性

- Python 3.10+ 兼容，核心功能零外部依赖
- 智能网站分析：提取页面结构、API端点、数据模式
- 自动生成MCP Server：支持Python和TypeScript
- 多格式导出：Python/TypeScript/JSON Schema/完整项目
- 内置测试：自动验证生成的MCP Server
- 美观的CLI界面

## 安装

```bash
pip install -e .
```

## 使用

```bash
# 分析网站
webforge-mcp analyze https://example.com

# 生成MCP Server
webforge-mcp generate https://example.com --lang python --output ./output

# 测试MCP Server
webforge-mcp test ./output/mcp-server.py

# 导出为多种格式
webforge-mcp export https://example.com --format project --output ./project
```

## 许可

MIT
