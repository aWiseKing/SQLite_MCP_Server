import asyncio
import logging
from typing import Any, Sequence

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
    
)
from .database import DatabaseManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("sqlite-mcp")

async def serve(db_path: str):
    """
    Starts the MCP server for SQLite operations.
    启动 SQLite 操作的 MCP 服务。

    Args:
        db_path (str): The path to the SQLite database file.
                       SQLite 数据库文件的路径。
    """
    
    # Initialize database manager
    db = DatabaseManager(db_path)
    
    # Initialize MCP Server
    app = Server("sqlite-mcp")

    @app.list_tools()
    async def list_tools() -> list[Tool]:
        """
        Lists the available tools provided by this server.
        列出此服务器提供的可用工具。
        
        Returns:
            list[Tool]: A list of Tool objects describing the available operations.
                        描述可用操作的 Tool 对象列表。
        """
        return [
            Tool(
                name="read_query",
                description="Execute a SELECT query on the SQLite database. Returns the results as a list of dictionaries. \n执行 SQLite 数据库的 SELECT 查询。以字典列表形式返回结果。",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The SQL SELECT query to execute (e.g., 'SELECT * FROM users'). \n要执行的 SQL SELECT 查询（例如 'SELECT * FROM users'）。"
                        }
                    },
                    "required": ["query"]
                }
            ),
            Tool(
                name="write_query",
                description="Execute an INSERT, UPDATE, or DELETE query on the SQLite database. \n执行 SQLite 数据库的 INSERT、UPDATE 或 DELETE 查询。",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The SQL modification query to execute. \n要执行的 SQL 修改查询。"
                        }
                    },
                    "required": ["query"]
                }
            ),
            Tool(
                name="list_tables",
                description="List all tables in the database. \n列出数据库中的所有表。",
                inputSchema={
                    "type": "object",
                    "properties": {},
                }
            ),
            Tool(
                name="describe_table",
                description="Get the schema information for a specific table. \n获取特定表的架构信息。",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "table_name": {
                            "type": "string",
                            "description": "The name of the table to describe. \n要描述的表名。"
                        }
                    },
                    "required": ["table_name"]
                }
            )
        ]

    @app.call_tool()
    async def call_tool(name: str, arguments: Any) -> Sequence[TextContent | ImageContent | EmbeddedResource]:
        """
        Handles the execution of a called tool.
        处理被调用工具的执行。

        Args:
            name (str): The name of the tool to execute.
                        要执行的工具名称。
            arguments (Any): The arguments provided for the tool.
                             为工具提供的参数。

        Returns:
            Sequence[TextContent | ImageContent | EmbeddedResource]: The result of the tool execution.
                                                                     工具执行的结果。
        """
        if name == "read_query":
            query = arguments.get("query")
            if not query:
                raise ValueError("Query is required")
            try:
                results = db.execute_read_query(query)
                return [TextContent(type="text", text=str(results))]
            except Exception as e:
                return [TextContent(type="text", text=f"Error executing read query: {str(e)}")]

        elif name == "write_query":
            query = arguments.get("query")
            if not query:
                raise ValueError("Query is required")
            try:
                result = db.execute_write_query(query)
                return [TextContent(type="text", text=result)]
            except Exception as e:
                return [TextContent(type="text", text=f"Error executing write query: {str(e)}")]

        elif name == "list_tables":
            try:
                tables = db.list_tables()
                return [TextContent(type="text", text=str(tables))]
            except Exception as e:
                return [TextContent(type="text", text=f"Error listing tables: {str(e)}")]

        elif name == "describe_table":
            table_name = arguments.get("table_name")
            if not table_name:
                raise ValueError("Table name is required")
            try:
                schema = db.get_table_schema(table_name)
                return [TextContent(type="text", text=str(schema))]
            except Exception as e:
                return [TextContent(type="text", text=f"Error describing table: {str(e)}")]

        else:
            raise ValueError(f"Unknown tool: {name}")

    # Run the server using stdin/stdout
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )
