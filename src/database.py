import sqlite3
from typing import List, Dict, Any, Optional
import contextlib

class DatabaseManager:
    """
    Manages SQLite database connections and operations.
    管理 SQLite 数据库连接和操作。
    """

    def __init__(self, db_path: str):
        """
        Initializes the DatabaseManager with the path to the SQLite database.
        初始化 DatabaseManager，指定 SQLite 数据库的路径。

        Args:
            db_path (str): The file path to the SQLite database. 
                           SQLite 数据库的文件路径。
        """
        self.db_path = db_path

    @contextlib.contextmanager
    def get_connection(self):
        """
        Context manager for database connections.
        数据库连接的上下文管理器。

        Yields:
            sqlite3.Connection: A connection object to the SQLite database.
                                SQLite 数据库的连接对象。
        """
        conn = sqlite3.connect(self.db_path)
        # Enable row factory to access columns by name
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def list_tables(self) -> List[str]:
        """
        Retrieves a list of all table names in the database.
        获取数据库中所有表名的列表。

        Returns:
            List[str]: A list of table names.
                       表名列表。
        """
        query = "SELECT name FROM sqlite_master WHERE type='table';"
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query)
            tables = [row['name'] for row in cursor.fetchall()]
            return tables

    def get_table_schema(self, table_name: str) -> List[Dict[str, Any]]:
        """
        Retrieves the schema information for a specific table.
        获取特定表的架构信息。

        Args:
            table_name (str): The name of the table to inspect.
                              要检查的表名。

        Returns:
            List[Dict[str, Any]]: A list of dictionaries, where each dictionary describes a column.
                                  Contains keys like 'cid', 'name', 'type', 'notnull', 'dflt_value', 'pk'.
                                  包含列描述信息的字典列表。
        """
        query = f"PRAGMA table_info({table_name});"
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query)
            # Convert Row objects to dicts
            schema = [dict(row) for row in cursor.fetchall()]
            return schema

    def execute_read_query(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """
        Executes a read-only SQL query (SELECT).
        执行只读 SQL 查询 (SELECT)。

        Args:
            query (str): The SQL query string to execute.
                         要执行的 SQL 查询字符串。
            params (tuple): Optional parameters for the SQL query to prevent injection.
                            SQL 查询的可选参数，用于防止注入。

        Returns:
            List[Dict[str, Any]]: A list of dictionaries representing the rows returned by the query.
                                  查询返回的行列表，每行表示为一个字典。
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            results = [dict(row) for row in cursor.fetchall()]
            return results

    def execute_write_query(self, query: str, params: tuple = ()) -> str:
        """
        Executes a write SQL query (INSERT, UPDATE, DELETE, CREATE, DROP).
        执行写入 SQL 查询 (INSERT, UPDATE, DELETE, CREATE, DROP)。

        Args:
            query (str): The SQL query string to execute.
                         要执行的 SQL 查询字符串。
            params (tuple): Optional parameters for the SQL query.
                            SQL 查询的可选参数。

        Returns:
            str: A message indicating the number of rows affected.
                 指示受影响行数的消息。
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            return f"Query executed successfully. Rows affected: {cursor.rowcount}"
