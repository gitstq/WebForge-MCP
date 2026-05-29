"""
代码模板模块 - MCP Server的Python/TypeScript模板

包含完整的MCP协议Server代码模板，支持Python和TypeScript两种语言。
模板中包含错误处理、日志、类型注解等完整实现。
"""

from typing import Any

from webforge_mcp.utils import snake_to_camel, snake_to_pascal, sanitize_filename


# ============================================================
# Python MCP Server 模板
# ============================================================

PYTHON_SERVER_TEMPLATE = '''\
#!/usr/bin/env python3
"""
{project_name} - 自动生成的MCP Server

由 WebForge-MCP 根据 {source_url} 的分析结果自动生成。
生成时间: {generated_at}
"""

import json
import sys
import logging
from typing import Any

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger(__name__)


# ============================================================
# MCP 协议处理
# ============================================================

class MCPServer:
    """
    MCP Server 实现

    基于JSON-RPC 2.0协议的MCP Server，支持tools、resources和prompts。
    使用stdio进行通信。
    """

    def __init__(self, name: str, version: str = "1.0.0"):
        """
        初始化MCP Server

        Args:
            name: Server名称
            version: Server版本
        """
        self.name = name
        self.version = version
        self.tools: list[dict[str, Any]] = []
        self.resources: list[dict[str, Any]] = []
        self.prompts: list[dict[str, Any]] = []
        self._request_id = 0

    def tool(self, name: str, description: str, input_schema: dict[str, Any] | None = None):
        """
        工具注册装饰器

        Args:
            name: 工具名称
            description: 工具描述
            input_schema: 输入参数的JSON Schema
        """
        def decorator(func):
            self.tools.append({{
                "name": name,
                "description": description,
                "inputSchema": input_schema or {{
                    "type": "object",
                    "properties": {{}},
                }},
            }})
            func._mcp_tool_name = name
            func._mcp_tool_schema = input_schema
            return func
        return decorator

    def resource(self, uri: str, name: str, description: str, mime_type: str = "text/plain"):
        """
        资源注册装饰器

        Args:
            uri: 资源URI
            name: 资源名称
            description: 资源描述
            mime_type: MIME类型
        """
        def decorator(func):
            self.resources.append({{
                "uri": uri,
                "name": name,
                "description": description,
                "mimeType": mime_type,
            }})
            func._mcp_resource_uri = uri
            return func
        return decorator

    def prompt(self, name: str, description: str, arguments: list[dict[str, Any]] | None = None):
        """
        提示注册装饰器

        Args:
            name: 提示名称
            description: 提示描述
            arguments: 参数列表
        """
        def decorator(func):
            self.prompts.append({{
                "name": name,
                "description": description,
                "arguments": arguments or [],
            }})
            func._mcp_prompt_name = name
            return func
        return decorator

    def _make_response(self, result: Any) -> dict[str, Any]:
        """构造JSON-RPC响应"""
        self._request_id += 1
        return {{
            "jsonrpc": "2.0",
            "id": self._request_id,
            "result": result,
        }}

    def _make_error(self, code: int, message: str) -> dict[str, Any]:
        """构造JSON-RPC错误响应"""
        self._request_id += 1
        return {{
            "jsonrpc": "2.0",
            "id": self._request_id,
            "error": {{
                "code": code,
                "message": message,
            }},
        }}

    def handle_initialize(self, params: dict[str, Any]) -> dict[str, Any]:
        """处理initialize请求"""
        return {{
            "protocolVersion": "2024-11-05",
            "capabilities": {{
                "tools": {{"listChanged": False}},
                "resources": {{"subscribe": False, "listChanged": False}},
                "prompts": {{"listChanged": False}},
            }},
            "serverInfo": {{
                "name": self.name,
                "version": self.version,
            }},
        }}

    def handle_list_tools(self, params: dict[str, Any]) -> dict[str, Any]:
        """处理tools/list请求"""
        return {{"tools": self.tools}}

    def handle_list_resources(self, params: dict[str, Any]) -> dict[str, Any]:
        """处理resources/list请求"""
        return {{"resources": self.resources}}

    def handle_list_prompts(self, params: dict[str, Any]) -> dict[str, Any]:
        """处理prompts/list请求"""
        return {{"prompts": self.prompts}}

    def handle_request(self, message: dict[str, Any]) -> dict[str, Any]:
        """
        处理JSON-RPC请求

        Args:
            message: JSON-RPC请求消息

        Returns:
            JSON-RPC响应消息
        """
        method = message.get("method", "")
        params = message.get("params", {{}})
        req_id = message.get("id", self._request_id + 1)
        self._request_id = req_id

        logger.info(f"收到请求: method={{method}}, id={{req_id}}")

        try:
            if method == "initialize":
                result = self.handle_initialize(params)
            elif method == "notifications/initialized":
                return {{}}  # 通知不需要响应
            elif method == "tools/list":
                result = self.handle_list_tools(params)
            elif method == "resources/list":
                result = self.handle_list_resources(params)
            elif method == "prompts/list":
                result = self.handle_list_prompts(params)
            elif method.startswith("tools/call"):
                result = self._handle_tool_call(params)
            elif method.startswith("resources/read"):
                result = self._handle_resource_read(params)
            elif method.startswith("prompts/get"):
                result = self._handle_prompt_get(params)
            elif method == "ping":
                result = {{}}
            else:
                return self._make_error(-32601, f"未知方法: {{method}}")

            return {{
                "jsonrpc": "2.0",
                "id": req_id,
                "result": result,
            }}

        except Exception as e:
            logger.error(f"处理请求出错: {{e}}")
            return {{
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {{
                    "code": -32603,
                    "message": f"内部错误: {{e}}",
                }},
            }}

    def _handle_tool_call(self, params: dict[str, Any]) -> dict[str, Any]:
        """处理工具调用"""
        tool_name = params.get("name", "")
        arguments = params.get("arguments", {{}})

        logger.info(f"调用工具: {{tool_name}}, 参数: {{arguments}}")

        # 查找并执行对应的工具函数
        for attr_name in dir(self):
            attr = getattr(self, attr_name)
            if callable(attr) and hasattr(attr, "_mcp_tool_name"):
                if attr._mcp_tool_name == tool_name:
                    try:
                        result = attr(**arguments)
                        return {{
                            "content": [
                                {{
                                    "type": "text",
                                    "text": str(result),
                                }}
                            ],
                        }}
                    except Exception as e:
                        return {{
                            "content": [
                                {{
                                    "type": "text",
                                    "text": f"工具执行错误: {{e}}",
                                }},
                            ],
                            "isError": True,
                        }}

        return {{
            "content": [
                {{
                    "type": "text",
                    "text": f"未知工具: {{tool_name}}",
                }},
            ],
            "isError": True,
        }}

    def _handle_resource_read(self, params: dict[str, Any]) -> dict[str, Any]:
        """处理资源读取"""
        uri = params.get("uri", "")
        logger.info(f"读取资源: {{uri}}")

        for attr_name in dir(self):
            attr = getattr(self, attr_name)
            if callable(attr) and hasattr(attr, "_mcp_resource_uri"):
                if attr._mcp_resource_uri == uri:
                    try:
                        result = attr()
                        return {{
                            "contents": [
                                {{
                                    "uri": uri,
                                    "mimeType": "text/plain",
                                    "text": str(result),
                                }}
                            ],
                        }}
                    except Exception as e:
                        return {{
                            "contents": [
                                {{
                                    "uri": uri,
                                    "mimeType": "text/plain",
                                    "text": f"资源读取错误: {{e}}",
                                }}
                            ],
                        }}

        return {{
            "contents": [
                {{
                    "uri": uri,
                    "mimeType": "text/plain",
                    "text": f"未知资源: {{uri}}",
                }}
            ],
        }}

    def _handle_prompt_get(self, params: dict[str, Any]) -> dict[str, Any]:
        """处理提示获取"""
        prompt_name = params.get("name", "")
        arguments = params.get("arguments", {{}})
        logger.info(f"获取提示: {{prompt_name}}")

        for attr_name in dir(self):
            attr = getattr(self, attr_name)
            if callable(attr) and hasattr(attr, "_mcp_prompt_name"):
                if attr._mcp_prompt_name == prompt_name:
                    try:
                        result = attr(**arguments)
                        return {{
                            "messages": [
                                {{
                                    "role": "user",
                                    "content": {{
                                        "type": "text",
                                        "text": str(result),
                                    }},
                                }}
                            ],
                        }}
                    except Exception as e:
                        return {{
                            "messages": [
                                {{
                                    "role": "user",
                                    "content": {{
                                        "type": "text",
                                        "text": f"提示获取错误: {{e}}",
                                    }},
                                }}
                            ],
                        }}

        return {{
            "messages": [
                {{
                    "role": "user",
                    "content": {{
                        "type": "text",
                        "text": f"未知提示: {{prompt_name}}",
                    }},
                }}
            ],
        }}

    def run_stdio(self) -> None:
        """通过stdio运行MCP Server"""
        logger.info(f"{{self.name}} v{{self.version}} 启动 (stdio模式)")
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                message = json.loads(line)
                response = self.handle_request(message)
                if response:  # 通知不需要响应
                    print(json.dumps(response, ensure_ascii=False))
                    sys.stdout.flush()
            except json.JSONDecodeError as e:
                logger.error(f"JSON解析错误: {{e}}")
                error_resp = self._make_error(-32700, f"解析错误: {{e}}")
                print(json.dumps(error_resp, ensure_ascii=False))
                sys.stdout.flush()


# ============================================================
# 工具实现
# ============================================================

server = MCPServer(name="{project_name}", version="1.0.0")

{tools_code}

{resources_code}

{prompts_code}


# ============================================================
# 入口
# ============================================================

if __name__ == "__main__":
    server.run_stdio()
'''

# Python工具函数模板
PYTHON_TOOL_TEMPLATE = '''\
@server.tool(
    name="{tool_name}",
    description="{tool_description}",
    input_schema={tool_schema},
)
def {tool_func_name}({tool_params}) -> str:
    """
    {tool_docstring}

    {tool_params_doc}
    """
    try:
{tool_body}
    except Exception as e:
        raise RuntimeError(f"执行工具 {tool_name} 时出错: {{e}}")
'''

# Python资源函数模板
PYTHON_RESOURCE_TEMPLATE = '''\
@server.resource(
    uri="{resource_uri}",
    name="{resource_name}",
    description="{resource_description}",
    mime_type="{resource_mime_type}",
)
def {resource_func_name}() -> str:
    """
    {resource_docstring}
    """
    {resource_body}
'''

# Python提示函数模板
PYTHON_PROMPT_TEMPLATE = '''\
@server.prompt(
    name="{prompt_name}",
    description="{prompt_description}",
    arguments={prompt_arguments},
)
def {prompt_func_name}({prompt_params}) -> str:
    """
    {prompt_docstring}
    """
    {prompt_body}
'''


# ============================================================
# TypeScript MCP Server 模板
# ============================================================

TYPESCRIPT_SERVER_TEMPLATE = '''\
/**
 * {project_name} - 自动生成的MCP Server
 *
 * 由 WebForge-MCP 根据 {source_url} 的分析结果自动生成。
 * 生成时间: {generated_at}
 */

import {{ Server }} from "@modelcontextprotocol/sdk/server/index.js";
import {{ StdioServerTransport }} from "@modelcontextprotocol/sdk/server/stdio.js";
import {{
  CallToolRequestSchema,
  ListResourcesRequestSchema,
  ListToolsRequestSchema,
  ListPromptsRequestSchema,
  ReadResourceRequestSchema,
  GetPromptRequestSchema,
}} from "@modelcontextprotocol/sdk/types.js";

// ============================================================
// MCP Server 创建
// ============================================================

const server = new Server(
  {{
    name: "{project_name}",
    version: "1.0.0",
  }},
  {{
    capabilities: {{
      tools: {{ listChanged: false }},
      resources: {{ subscribe: false, listChanged: false }},
      prompts: {{ listChanged: false }},
    }},
  }}
);

// ============================================================
// 工具定义
// ============================================================

interface ToolDefinition {{
  name: string;
  description: string;
  inputSchema: any;
  handler: (args: any) => Promise<string>;
}}

const tools: ToolDefinition[] = [
{ts_tools_code}
];

// ============================================================
// 资源定义
// ============================================================

interface ResourceDefinition {{
  uri: string;
  name: string;
  description: string;
  mimeType: string;
  handler: () => Promise<string>;
}}

const resources: ResourceDefinition[] = [
{ts_resources_code}
];

// ============================================================
// 提示定义
// ============================================================

interface PromptDefinition {{
  name: string;
  description: string;
  arguments: any[];
  handler: (args: any) => Promise<string>;
}}

const prompts: PromptDefinition[] = [
{ts_prompts_code}
];

// ============================================================
// 请求处理
// ============================================================

server.setRequestHandler(ListToolsRequestSchema, async () => ({{
  tools: tools.map((t) => ({{
    name: t.name,
    description: t.description,
    inputSchema: t.inputSchema,
  }})),
}}));

server.setRequestHandler(CallToolRequestSchema, async (request) => {{
  const {{ name, arguments: args }} = request.params;
  const tool = tools.find((t) => t.name === name);

  if (!tool) {{
    return {{
      content: [{{ type: "text", text: `未知工具: ${{name}}` }}],
      isError: true,
    }};
  }}

  try {{
    const result = await tool.handler(args || {{}});
    return {{
      content: [{{ type: "text", text: result }}],
    }};
  }} catch (error: any) {{
    return {{
      content: [{{ type: "text", text: `工具执行错误: ${{error.message}}` }}],
      isError: true,
    }};
  }}
}});

server.setRequestHandler(ListResourcesRequestSchema, async () => ({{
  resources: resources.map((r) => ({{
    uri: r.uri,
    name: r.name,
    description: r.description,
    mimeType: r.mimeType,
  }})),
}}));

server.setRequestHandler(ReadResourceRequestSchema, async (request) => {{
  const {{ uri }} = request.params;
  const resource = resources.find((r) => r.uri === uri);

  if (!resource) {{
    return {{
      contents: [{{ uri, mimeType: "text/plain", text: `未知资源: ${{uri}}` }}],
    }};
  }}

  try {{
    const result = await resource.handler();
    return {{
      contents: [{{ uri, mimeType: resource.mimeType, text: result }}],
    }};
  }} catch (error: any) {{
    return {{
      contents: [{{ uri, mimeType: "text/plain", text: `资源读取错误: ${{error.message}}` }}],
    }};
  }}
}});

server.setRequestHandler(ListPromptsRequestSchema, async () => ({{
  prompts: prompts.map((p) => ({{
    name: p.name,
    description: p.description,
    arguments: p.arguments,
  }})),
}});

server.setRequestHandler(GetPromptRequestSchema, async (request) => {{
  const {{ name, arguments: args }} = request.params;
  const prompt = prompts.find((p) => p.name === name);

  if (!prompt) {{
    return {{
      messages: [{{ role: "user", content: {{ type: "text", text: `未知提示: ${{name}}` }} }}],
    }};
  }}

  try {{
    const result = await prompt.handler(args || {{}});
    return {{
      messages: [{{ role: "user", content: {{ type: "text", text: result }} }}],
    }};
  }} catch (error: any) {{
    return {{
      messages: [{{ role: "user", content: {{ type: "text", text: `提示获取错误: ${{error.message}}` }} }}],
    }};
  }}
}});

// ============================================================
// 启动服务器
// ============================================================

async function main() {{
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("{project_name} v1.0.0 启动 (stdio模式)");
}}

main().catch((error) => {{
  console.error("服务器启动失败:", error);
  process.exit(1);
}});
'''

# TypeScript工具定义模板
TS_TOOL_TEMPLATE = '''\
  {{
    name: "{tool_name}",
    description: "{tool_description}",
    inputSchema: {tool_schema},
    handler: async ({tool_params}): Promise<string> => {{
      try {{
{tool_body}
      }} catch (error: any) {{
        throw new Error(`执行工具 {tool_name} 时出错: ${{error.message}}`);
      }}
    }},
  }},\
'''

# TypeScript资源定义模板
TS_RESOURCE_TEMPLATE = '''\
  {{
    uri: "{resource_uri}",
    name: "{resource_name}",
    description: "{resource_description}",
    mimeType: "{resource_mime_type}",
    handler: async (): Promise<string> => {{
{resource_body}
    }},
  }},\
'''

# TypeScript提示定义模板
TS_PROMPT_TEMPLATE = '''\
  {{
    name: "{prompt_name}",
    description: "{prompt_description}",
    arguments: {prompt_arguments},
    handler: async ({prompt_params}): Promise<string> => {{
{prompt_body}
    }},
  }},\
'''


# ============================================================
# 模板渲染函数
# ============================================================

def render_python_server(
    project_name: str,
    source_url: str,
    tools: list[dict[str, Any]],
    resources: list[dict[str, Any]] | None = None,
    prompts: list[dict[str, Any]] | None = None,
) -> str:
    """
    渲染Python MCP Server代码

    Args:
        project_name: 项目名称
        source_url: 源网站URL
        tools: 工具定义列表
        resources: 资源定义列表
        prompts: 提示定义列表

    Returns:
        渲染后的Python代码字符串
    """
    from datetime import datetime

    # 渲染工具代码
    tools_code_parts = []
    for tool in tools:
        tool_name = tool.get("name", "unnamed_tool")
        tool_desc = tool.get("description", "")
        tool_schema = tool.get("input_schema", {})
        tool_func_name = snake_to_camel(tool_name)

        # 生成参数列表
        properties = tool_schema.get("properties", {})
        params_list = []
        params_doc = []
        for param_name, param_info in properties.items():
            param_type = param_info.get("type", "str")
            params_list.append(f"{param_name}: {param_type} = ''")
            params_doc.append(
                f"    Args:\n        {param_name}: {param_info.get('description', param_name)}"
            )
        params_str = ", ".join(params_list) if params_list else ""

        # 生成工具函数体
        tool_body = '        result = f"工具 {tool_name} 已执行，参数: {arguments}"\n        return result'
        if params_list:
            tool_body = (
                '        result = f"工具 '
                + tool_name
                + ' 已执行"\n'
                + "\n".join(f"        result += f\"\\n  {p.split(':')[0]}: {{{p.split(':')[0]}}}\"" for p in params_list)
                + "\n        return result"
            )

        tools_code_parts.append(
            PYTHON_TOOL_TEMPLATE.format(
                tool_name=tool_name,
                tool_description=tool_desc,
                tool_schema=__import__("json").dumps(tool_schema, indent=8, ensure_ascii=False),
                tool_func_name=tool_func_name,
                tool_params=params_str,
                tool_docstring=tool_desc,
                tool_params_doc="\n".join(params_doc) if params_doc else "",
                tool_body=tool_body,
            )
        )
    tools_code = "\n\n".join(tools_code_parts)

    # 渲染资源代码
    resources_code_parts = []
    for res in (resources or []):
        res_uri = res.get("uri", "")
        res_name = res.get("name", "")
        res_desc = res.get("description", "")
        res_mime = res.get("mime_type", "text/plain")
        res_func_name = snake_to_camel(sanitize_filename(res_name) or "resource")

        resources_code_parts.append(
            PYTHON_RESOURCE_TEMPLATE.format(
                resource_uri=res_uri,
                resource_name=res_name,
                resource_description=res_desc,
                resource_mime_type=res_mime,
                resource_func_name=res_func_name,
                resource_docstring=res_desc,
                resource_body='return f"资源 {res_name} 的内容"',
            )
        )
    resources_code = "\n\n".join(resources_code_parts)

    # 渲染提示代码
    prompts_code_parts = []
    for prompt in (prompts or []):
        prompt_name = prompt.get("name", "")
        prompt_desc = prompt.get("description", "")
        prompt_args = prompt.get("arguments", [])
        prompt_func_name = snake_to_camel(prompt_name)

        # 生成参数列表
        params_list = []
        for arg in prompt_args:
            params_list.append(f"{arg.get('name', 'arg')}: str = ''")
        params_str = ", ".join(params_list) if params_list else ""

        prompts_code_parts.append(
            PYTHON_PROMPT_TEMPLATE.format(
                prompt_name=prompt_name,
                prompt_description=prompt_desc,
                prompt_arguments=__import__("json").dumps(prompt_args, indent=8, ensure_ascii=False),
                prompt_func_name=prompt_func_name,
                prompt_params=params_str,
                prompt_docstring=prompt_desc,
                prompt_body='return f"提示 {prompt_name} 的内容"',
            )
        )
    prompts_code = "\n\n".join(prompts_code_parts)

    return PYTHON_SERVER_TEMPLATE.format(
        project_name=project_name,
        source_url=source_url,
        generated_at=datetime.now().isoformat(),
        tools_code=tools_code,
        resources_code=resources_code,
        prompts_code=prompts_code,
    )


def render_typescript_server(
    project_name: str,
    source_url: str,
    tools: list[dict[str, Any]],
    resources: list[dict[str, Any]] | None = None,
    prompts: list[dict[str, Any]] | None = None,
) -> str:
    """
    渲染TypeScript MCP Server代码

    Args:
        project_name: 项目名称
        source_url: 源网站URL
        tools: 工具定义列表
        resources: 资源定义列表
        prompts: 提示定义列表

    Returns:
        渲染后的TypeScript代码字符串
    """
    import json
    from datetime import datetime

    # 渲染工具代码
    ts_tools_parts = []
    for tool in tools:
        tool_name = tool.get("name", "unnamed_tool")
        tool_desc = tool.get("description", "")
        tool_schema = tool.get("input_schema", {})

        # 生成参数
        properties = tool_schema.get("properties", {})
        params_list = []
        for param_name in properties:
            params_list.append(f"{param_name}: string")
        params_str = ", ".join(params_list) if params_list else ""

        tool_body = '        return `工具 ' + tool_name + ' 已执行`;'
        if params_list:
            parts = [f"`工具 {tool_name} 已执行`"]
            for p in params_list:
                var_name = p.split(":")[0].strip()
                parts.append(f"`\\n  {var_name}: ${{{var_name}}}`")
            tool_body = "        return " + " + ".join(parts) + ";"

        ts_tools_parts.append(
            TS_TOOL_TEMPLATE.format(
                tool_name=tool_name,
                tool_description=tool_desc,
                tool_schema=json.dumps(tool_schema, indent=6, ensure_ascii=False),
                tool_params=params_str,
                tool_body=tool_body,
            )
        )
    ts_tools_code = "\n".join(ts_tools_parts)

    # 渲染资源代码
    ts_resources_parts = []
    for res in (resources or []):
        res_uri = res.get("uri", "")
        res_name = res.get("name", "")
        res_desc = res.get("description", "")
        res_mime = res.get("mime_type", "text/plain")

        ts_resources_parts.append(
            TS_RESOURCE_TEMPLATE.format(
                resource_uri=res_uri,
                resource_name=res_name,
                resource_description=res_desc,
                resource_mime_type=res_mime,
                resource_body=f'        return `资源 {res_name} 的内容`;',
            )
        )
    ts_resources_code = "\n".join(ts_resources_parts)

    # 渲染提示代码
    ts_prompts_parts = []
    for prompt in (prompts or []):
        prompt_name = prompt.get("name", "")
        prompt_desc = prompt.get("description", "")
        prompt_args = prompt.get("arguments", [])

        params_list = []
        for arg in prompt_args:
            params_list.append(f"{arg.get('name', 'arg')}: string")
        params_str = ", ".join(params_list) if params_list else ""

        ts_prompts_parts.append(
            TS_PROMPT_TEMPLATE.format(
                prompt_name=prompt_name,
                prompt_description=prompt_desc,
                prompt_arguments=json.dumps(prompt_args, indent=6, ensure_ascii=False),
                prompt_params=params_str,
                prompt_body=f'        return `提示 {prompt_name} 的内容`;',
            )
        )
    ts_prompts_code = "\n".join(ts_prompts_parts)

    return TYPESCRIPT_SERVER_TEMPLATE.format(
        project_name=project_name,
        source_url=source_url,
        generated_at=datetime.now().isoformat(),
        ts_tools_code=ts_tools_code,
        ts_resources_code=ts_resources_code,
        ts_prompts_code=ts_prompts_code,
    )


def get_template(lang: str) -> str:
    """
    获取指定语言的Server模板

    Args:
        lang: 语言标识 (python/typescript)

    Returns:
        模板字符串

    Raises:
        ValueError: 不支持的语言
    """
    if lang == "python":
        return PYTHON_SERVER_TEMPLATE
    elif lang in ("typescript", "ts"):
        return TYPESCRIPT_SERVER_TEMPLATE
    else:
        raise ValueError(f"不支持的语言: {lang}，请使用 python 或 typescript")
