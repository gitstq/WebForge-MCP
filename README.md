<p align="center">
  <h1 align="center">🔥 WebForge-MCP</h1>
  <p align="center">
    <strong>轻量级终端网站智能 MCP Server 生成引擎</strong><br>
    <em>Lightweight Terminal Website Intelligent MCP Server Generation Engine</em>
  </p>
  <p align="center">
    <a href="#-简体中文">简体中文</a> ·
    <a href="#-繁體中文">繁體中文</a> ·
    <a href="#-english">English</a>
  </p>
  <p align="center">
    <img src="https://img.shields.io/badge/Python-3.10+-blue.svg" alt="Python">
    <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
    <img src="https://img.shields.io/badge/Dependencies-Zero_Core-brightgreen.svg" alt="Zero Dependencies">
    <img src="https://img.shields.io/badge/Tests-91%20Passed-success.svg" alt="Tests">
  </p>
</p>

---

# 🇨🇳 简体中文

## 🎉 项目介绍

**WebForge-MCP** 是一款轻量级终端工具，能够智能分析任意网站的结构、API 端点和数据模式，并自动生成符合 **MCP（Model Context Protocol）** 协议规范的 Server 代码。

### 💡 灵感来源

随着 AI Agent 生态的快速发展，MCP 协议已成为连接 AI 模型与外部数据源的标准方式。然而，将现有网站转化为 MCP Server 仍需大量手工编写代码。WebForge-MCP 旨在**一键将任意网站转化为可用的 MCP Server**，让开发者专注于业务逻辑而非协议实现。

### 🌟 自研差异化亮点

- **🚀 零依赖核心**：核心功能仅依赖 Python 标准库，无需安装任何第三方包即可运行
- **🧠 智能分析**：自动识别网站结构、提取 API 端点模式、推断数据类型
- **⚡ 一键生成**：从 URL 到可运行的 MCP Server，只需一条命令
- **🎨 多语言输出**：支持生成 Python 和 TypeScript 两种语言的 MCP Server
- **🧪 内置测试**：自动启动并验证生成的 MCP Server 是否正常工作
- **📦 多格式导出**：支持导出为 Python 文件、TypeScript 文件、JSON Schema 或完整项目

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🔍 **智能网站分析** | 自动提取页面标题、描述、链接、表单、脚本端点、数据模式 |
| 🏗️ **MCP Server 生成** | 根据分析结果自动推导 tools、resources、prompts 并生成完整代码 |
| 🐍 **Python 模板** | 生成基于标准库 `http.server` 的 MCP Server，零运行时依赖 |
| 📘 **TypeScript 模板** | 生成基于 Node.js 的 MCP Server，适配主流 AI 编码工具 |
| 🧪 **自动测试** | 启动生成的 Server 并发送 MCP 协议请求验证功能正确性 |
| 📊 **分析报告** | 输出结构化的网站分析报告，包含技术栈检测、端点清单、数据模式 |
| 🎨 **美观 CLI** | 彩色输出、进度条、表格展示，支持 `--no-color` 模式 |
| 🔒 **隐私优先** | 所有分析在本地完成，不上传任何数据到第三方服务器 |

## 🚀 快速开始

### 环境要求

- **Python** >= 3.10
- **操作系统**：Windows / macOS / Linux
- **可选依赖**：`rich`（美化终端输出）、`requests`（增强 HTTP 请求）

### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/WebForge-MCP.git
cd WebForge-MCP

# 安装（开发模式）
pip install -e .

# 或安装可选依赖以获得最佳体验
pip install -e ".[dev]"
```

### 快速使用

```bash
# 📊 分析网站结构
webforge-mcp analyze https://example.com

# 🏗️ 生成 Python MCP Server
webforge-mcp generate https://example.com --lang python --output ./my-server

# 🏗️ 生成 TypeScript MCP Server
webforge-mcp generate https://example.com --lang typescript --output ./my-server

# 🧪 测试生成的 MCP Server
webforge-mcp test ./my-server/mcp_server.py

# 📦 导出为完整项目
webforge-mcp export https://example.com --format project --output ./full-project

# 📦 导出为 JSON Schema
webforge-mcp export https://example.com --format json --output ./schema.json
```

## 📖 详细使用指南

### 1. 分析网站

`analyze` 命令会对目标网站进行全面分析，输出包含以下信息的报告：

```bash
webforge-mcp analyze https://docs.python.org/3/ --verbose
```

输出内容包括：
- 📄 页面基本信息（标题、描述、语言）
- 🔗 所有链接及其类型（内部/外部/锚点）
- 📝 表单信息（方法、动作、输入字段）
- 🛠️ 检测到的技术栈
- 📡 推断的 API 端点模式
- 📊 数据结构模式

### 2. 生成 MCP Server

`generate` 命令根据分析结果生成完整的 MCP Server 代码：

```bash
# 基础用法
webforge-mcp generate https://api.example.com --lang python --output ./server

# 指定服务器名称和端口
webforge-mcp generate https://api.example.com --lang python --output ./server --name "MyAPI" --port 8080
```

生成的 MCP Server 包含：
- **Tools**：基于检测到的端点自动生成工具定义
- **Resources**：基于页面内容生成资源定义
- **Prompts**：基于网站主题生成提示模板
- **完整的错误处理和日志记录**

### 3. 测试 MCP Server

```bash
webforge-mcp test ./server/mcp_server.py
```

测试流程：
1. ✅ 启动 MCP Server 进程
2. 📡 发送 MCP 协议初始化请求
3. 🔍 验证 tools/resources/prompts 列表
4. 🧪 逐一调用工具验证返回结果
5. 📊 输出测试报告

### 4. 导出多格式

```bash
# 导出为 Python 文件
webforge-mcp export https://example.com --format python --output server.py

# 导出为 TypeScript 文件
webforge-mcp export https://example.com --format typescript --output server.ts

# 导出为 JSON Schema
webforge-mcp export https://example.com --format json --output schema.json

# 导出为完整项目目录
webforge-mcp export https://example.com --format project --output ./my-project
```

## 💡 设计思路与迭代规划

### 设计理念

WebForge-MCP 的核心设计理念是**「分析即生成」**——通过对网站的深度分析，自动理解其数据模型和交互模式，从而生成语义准确、功能完备的 MCP Server。

### 技术选型

| 选择 | 原因 |
|------|------|
| Python 标准库 | 零依赖安装，最大化兼容性 |
| `html.parser` | 内置 HTML 解析，无需额外依赖 |
| `argparse` | 标准库 CLI 框架，稳定可靠 |
| `unittest` | 标准库测试框架，零配置 |

### 后续迭代计划

- [ ] 🔄 支持 **JSON Schema** 输入，从 API 文档直接生成
- [ ] 🌐 支持 **SPA（单页应用）** 的动态内容分析
- [ ] 🔐 支持 **认证网站**（Bearer Token、OAuth）
- [ ] 📊 生成 **交互式 Web UI** 管理界面
- [ ] 🧩 支持 **插件系统**，自定义分析规则和生成模板
- [ ] 📝 支持 **OpenAPI/Swagger** 规范导入

## 🤝 贡献指南

欢迎贡献代码！请遵循以下步骤：

1. 🍴 Fork 本仓库
2. 🌿 创建特性分支：`git checkout -b feature/amazing-feature`
3. ✅ 确保所有测试通过：`python -m unittest discover tests/`
4. 📝 提交变更：`git commit -m "feat: 添加某个特性"`
5. 🚀 推送分支：`git push origin feature/amazing-feature`
6. 📮 提交 Pull Request

### 提交规范

遵循 **Angular 提交规范**：

| 类型 | 说明 |
|------|------|
| `feat:` | 新增功能 |
| `fix:` | 修复问题 |
| `docs:` | 文档更新 |
| `refactor:` | 代码重构 |
| `test:` | 测试相关 |
| `chore:` | 构建/工具相关 |

## 📄 开源协议

本项目基于 [MIT 协议](LICENSE) 开源。

---

# 🇹🇼 繁體中文

## 🎉 專案介紹

**WebForge-MCP** 是一款輕量級終端工具，能夠智慧分析任意網站的結構、API 端點和資料模式，並自動生成符合 **MCP（Model Context Protocol）** 協議規範的 Server 程式碼。

### 💡 靈感來源

隨著 AI Agent 生態的快速發展，MCP 協議已成為連接 AI 模型與外部資料源的標準方式。然而，將現有網站轉化為 MCP Server 仍需大量手工編寫程式碼。WebForge-MCP 旨在**一鍵將任意網站轉化為可用的 MCP Server**，讓開發者專注於業務邏輯而非協議實現。

### 🌟 自研差異化亮點

- **🚀 零依賴核心**：核心功能僅依賴 Python 標準庫，無需安裝任何第三方套件即可運行
- **🧠 智慧分析**：自動識別網站結構、提取 API 端點模式、推斷資料型別
- **⚡ 一鍵生成**：從 URL 到可運行的 MCP Server，只需一條命令
- **🎨 多語言輸出**：支援生成 Python 和 TypeScript 兩種語言的 MCP Server
- **🧪 內建測試**：自動啟動並驗證生成的 MCP Server 是否正常工作
- **📦 多格式匯出**：支援匯出為 Python 檔案、TypeScript 檔案、JSON Schema 或完整專案

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🔍 **智慧網站分析** | 自動提取頁面標題、描述、連結、表單、腳本端點、資料模式 |
| 🏗️ **MCP Server 生成** | 根據分析結果自動推導 tools、resources、prompts 並生成完整程式碼 |
| 🐍 **Python 模板** | 生成基於標準庫 `http.server` 的 MCP Server，零執行期依賴 |
| 📘 **TypeScript 模板** | 生成基於 Node.js 的 MCP Server，適配主流 AI 編碼工具 |
| 🧪 **自動測試** | 啟動生成的 Server 並發送 MCP 協議請求驗證功能正確性 |
| 📊 **分析報告** | 輸出結構化的網站分析報告，包含技術棧檢測、端點清單、資料模式 |
| 🎨 **美觀 CLI** | 彩色輸出、進度條、表格展示，支援 `--no-color` 模式 |
| 🔒 **隱私優先** | 所有分析在本機完成，不上傳任何資料到第三方伺服器 |

## 🚀 快速開始

### 環境要求

- **Python** >= 3.10
- **作業系統**：Windows / macOS / Linux
- **可選依賴**：`rich`（美化終端輸出）、`requests`（增強 HTTP 請求）

### 安裝

```bash
# 複製倉庫
git clone https://github.com/gitstq/WebForge-MCP.git
cd WebForge-MCP

# 安裝（開發模式）
pip install -e .

# 或安裝可選依賴以獲得最佳體驗
pip install -e ".[dev]"
```

### 快速使用

```bash
# 📊 分析網站結構
webforge-mcp analyze https://example.com

# 🏗️ 生成 Python MCP Server
webforge-mcp generate https://example.com --lang python --output ./my-server

# 🏗️ 生成 TypeScript MCP Server
webforge-mcp generate https://example.com --lang typescript --output ./my-server

# 🧪 測試生成的 MCP Server
webforge-mcp test ./my-server/mcp_server.py

# 📦 匯出為完整專案
webforge-mcp export https://example.com --format project --output ./full-project

# 📦 匯出為 JSON Schema
webforge-mcp export https://example.com --format json --output ./schema.json
```

## 📖 詳細使用指南

### 1. 分析網站

`analyze` 命令會對目標網站進行全面分析，輸出包含以下資訊的報告：

```bash
webforge-mcp analyze https://docs.python.org/3/ --verbose
```

輸出內容包括：
- 📄 頁面基本資訊（標題、描述、語言）
- 🔗 所有連結及其類型（內部/外部/錨點）
- 📝 表單資訊（方法、動作、輸入欄位）
- 🛠️ 偵測到的技術棧
- 📡 推斷的 API 端點模式
- 📊 資料結構模式

### 2. 生成 MCP Server

`generate` 命令根據分析結果生成完整的 MCP Server 程式碼：

```bash
# 基礎用法
webforge-mcp generate https://api.example.com --lang python --output ./server

# 指定伺服器名稱和連接埠
webforge-mcp generate https://api.example.com --lang python --output ./server --name "MyAPI" --port 8080
```

生成的 MCP Server 包含：
- **Tools**：基於偵測到的端點自動生成工具定義
- **Resources**：基於頁面內容生成資源定義
- **Prompts**：基於網站主題生成提示模板
- **完整的錯誤處理和日誌記錄**

### 3. 測試 MCP Server

```bash
webforge-mcp test ./server/mcp_server.py
```

測試流程：
1. ✅ 啟動 MCP Server 進程
2. 📡 發送 MCP 協議初始化請求
3. 🔍 驗證 tools/resources/prompts 列表
4. 🧪 逐一呼叫工具驗證回傳結果
5. 📊 輸出測試報告

### 4. 匯出多格式

```bash
# 匯出為 Python 檔案
webforge-mcp export https://example.com --format python --output server.py

# 匯出為 TypeScript 檔案
webforge-mcp export https://example.com --format typescript --output server.ts

# 匯出為 JSON Schema
webforge-mcp export https://example.com --format json --output schema.json

# 匯出為完整專案目錄
webforge-mcp export https://example.com --format project --output ./my-project
```

## 💡 設計思路與迭代規劃

### 設計理念

WebForge-MCP 的核心設計理念是**「分析即生成」**——透過對網站的深度分析，自動理解其資料模型和互動模式，從而生成語義準確、功能完備的 MCP Server。

### 技術選型

| 選擇 | 原因 |
|------|------|
| Python 標準庫 | 零依賴安裝，最大化相容性 |
| `html.parser` | 內建 HTML 解析，無需額外依賴 |
| `argparse` | 標準庫 CLI 框架，穩定可靠 |
| `unittest` | 標準庫測試框架，零配置 |

### 後續迭代計畫

- [ ] 🔄 支援 **JSON Schema** 輸入，從 API 文件直接生成
- [ ] 🌐 支援 **SPA（單頁應用）** 的動態內容分析
- [ ] 🔐 支援 **認證網站**（Bearer Token、OAuth）
- [ ] 📊 生成 **互動式 Web UI** 管理介面
- [ ] 🧩 支援 **外掛系統**，自訂分析規則和生成模板
- [ ] 📝 支援 **OpenAPI/Swagger** 規範匯入

## 🤝 貢獻指南

歡迎貢獻程式碼！請遵循以下步驟：

1. 🍴 Fork 本倉庫
2. 🌿 建立特性分支：`git checkout -b feature/amazing-feature`
3. ✅ 確保所有測試通過：`python -m unittest discover tests/`
4. 📝 提交變更：`git commit -m "feat: 新增某個特性"`
5. 🚀 推送分支：`git push origin feature/amazing-feature`
6. 📮 提交 Pull Request

### 提交規範

遵循 **Angular 提交規範**：

| 類型 | 說明 |
|------|------|
| `feat:` | 新增功能 |
| `fix:` | 修復問題 |
| `docs:` | 文件更新 |
| `refactor:` | 程式碼重構 |
| `test:` | 測試相關 |
| `chore:` | 建構/工具相關 |

## 📄 開源協議

本專案基於 [MIT 協議](LICENSE) 開源。

---

# 🇬🇧 English

## 🎉 Introduction

**WebForge-MCP** is a lightweight terminal tool that intelligently analyzes any website's structure, API endpoints, and data patterns, then automatically generates **MCP (Model Context Protocol)** compliant Server code.

### 💡 Inspiration

With the rapid growth of the AI Agent ecosystem, MCP has become the standard protocol for connecting AI models with external data sources. However, converting existing websites into MCP Servers still requires significant manual coding effort. WebForge-MCP aims to **transform any website into a functional MCP Server with a single command**, allowing developers to focus on business logic rather than protocol implementation.

### 🌟 Differentiation Highlights

- **🚀 Zero-Dependency Core**: Core functionality relies solely on Python's standard library — no third-party packages needed
- **🧠 Intelligent Analysis**: Automatically identifies website structure, extracts API endpoint patterns, and infers data types
- **⚡ One-Command Generation**: From URL to a runnable MCP Server in a single command
- **🎨 Multi-Language Output**: Generates MCP Servers in both Python and TypeScript
- **🧪 Built-in Testing**: Automatically launches and validates generated MCP Servers
- **📦 Multi-Format Export**: Export as Python file, TypeScript file, JSON Schema, or complete project

## ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🔍 **Smart Website Analysis** | Automatically extracts page titles, descriptions, links, forms, script endpoints, and data patterns |
| 🏗️ **MCP Server Generation** | Auto-derives tools, resources, and prompts from analysis results and generates complete code |
| 🐍 **Python Template** | Generates MCP Server based on `http.server` from the standard library — zero runtime dependencies |
| 📘 **TypeScript Template** | Generates Node.js-based MCP Server, compatible with mainstream AI coding tools |
| 🧪 **Automated Testing** | Launches the generated Server and sends MCP protocol requests to verify functionality |
| 📊 **Analysis Reports** | Outputs structured website analysis reports with tech stack detection, endpoint lists, and data patterns |
| 🎨 **Beautiful CLI** | Colorized output, progress bars, table displays — supports `--no-color` mode |
| 🔒 **Privacy-First** | All analysis runs locally — no data is sent to third-party servers |

## 🚀 Quick Start

### Prerequisites

- **Python** >= 3.10
- **OS**: Windows / macOS / Linux
- **Optional**: `rich` (enhanced terminal output), `requests` (enhanced HTTP requests)

### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/WebForge-MCP.git
cd WebForge-MCP

# Install (development mode)
pip install -e .

# Or install with optional dependencies for the best experience
pip install -e ".[dev]"
```

### Quick Usage

```bash
# 📊 Analyze website structure
webforge-mcp analyze https://example.com

# 🏗️ Generate a Python MCP Server
webforge-mcp generate https://example.com --lang python --output ./my-server

# 🏗️ Generate a TypeScript MCP Server
webforge-mcp generate https://example.com --lang typescript --output ./my-server

# 🧪 Test the generated MCP Server
webforge-mcp test ./my-server/mcp_server.py

# 📦 Export as a complete project
webforge-mcp export https://example.com --format project --output ./full-project

# 📦 Export as JSON Schema
webforge-mcp export https://example.com --format json --output ./schema.json
```

## 📖 Detailed Usage Guide

### 1. Analyze a Website

The `analyze` command performs a comprehensive analysis of the target website:

```bash
webforge-mcp analyze https://docs.python.org/3/ --verbose
```

Output includes:
- 📄 Basic page info (title, description, language)
- 🔗 All links with their types (internal/external/anchor)
- 📝 Form information (method, action, input fields)
- 🛠️ Detected technology stack
- 📡 Inferred API endpoint patterns
- 📊 Data structure patterns

### 2. Generate an MCP Server

The `generate` command creates a complete MCP Server based on analysis results:

```bash
# Basic usage
webforge-mcp generate https://api.example.com --lang python --output ./server

# Specify server name and port
webforge-mcp generate https://api.example.com --lang python --output ./server --name "MyAPI" --port 8080
```

The generated MCP Server includes:
- **Tools**: Auto-generated tool definitions based on detected endpoints
- **Resources**: Resource definitions based on page content
- **Prompts**: Prompt templates based on the website's theme
- **Complete error handling and logging**

### 3. Test an MCP Server

```bash
webforge-mcp test ./server/mcp_server.py
```

Testing workflow:
1. ✅ Launch the MCP Server process
2. 📡 Send MCP protocol initialization request
3. 🔍 Verify tools/resources/prompts list
4. 🧪 Call each tool and verify return values
5. 📊 Output test report

### 4. Export in Multiple Formats

```bash
# Export as Python file
webforge-mcp export https://example.com --format python --output server.py

# Export as TypeScript file
webforge-mcp export https://example.com --format typescript --output server.ts

# Export as JSON Schema
webforge-mcp export https://example.com --format json --output schema.json

# Export as complete project directory
webforge-mcp export https://example.com --format project --output ./my-project
```

## 💡 Design Philosophy & Roadmap

### Design Philosophy

WebForge-MCP's core design principle is **"Analyze to Generate"** — through deep analysis of a website, it automatically understands data models and interaction patterns, producing semantically accurate and functionally complete MCP Servers.

### Technology Choices

| Choice | Rationale |
|--------|-----------|
| Python Standard Library | Zero-dependency installation, maximum compatibility |
| `html.parser` | Built-in HTML parsing, no extra dependencies |
| `argparse` | Standard library CLI framework, stable and reliable |
| `unittest` | Standard library testing framework, zero configuration |

### Roadmap

- [ ] 🔄 **JSON Schema input** — generate directly from API documentation
- [ ] 🌐 **SPA support** — dynamic content analysis for single-page applications
- [ ] 🔐 **Authenticated sites** — Bearer Token, OAuth support
- [ ] 📊 **Interactive Web UI** — management dashboard
- [ ] 🧩 **Plugin system** — custom analysis rules and generation templates
- [ ] 📝 **OpenAPI/Swagger import** — generate from standard API specs

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. 🍴 Fork this repository
2. 🌿 Create a feature branch: `git checkout -b feature/amazing-feature`
3. ✅ Ensure all tests pass: `python -m unittest discover tests/`
4. 📝 Commit your changes: `git commit -m "feat: add some feature"`
5. 🚀 Push the branch: `git push origin feature/amazing-feature`
6. 📮 Submit a Pull Request

### Commit Convention

Follow the **Angular Commit Convention**:

| Type | Description |
|------|-------------|
| `feat:` | New feature |
| `fix:` | Bug fix |
| `docs:` | Documentation update |
| `refactor:` | Code refactoring |
| `test:` | Test-related |
| `chore:` | Build/tooling related |

## 📄 License

This project is licensed under the [MIT License](LICENSE).
