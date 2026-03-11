import argparse
import asyncio
import os
import sys
from src.server import serve

def main():
    """
    Main entry point for the SQLite MCP server.
    SQLite MCP 服务器的主入口点。
    """
    parser = argparse.ArgumentParser(description="SQLite MCP Server")
    parser.add_argument(
        "--db", 
        type=str, 
        help="Path to the SQLite database file. \nSQLite 数据库文件的路径。",
        required=True
    )
    
    args = parser.parse_args()
    
    db_path = args.db
    
    # Check if the file exists, if not, maybe warn or create? 
    # For now, let's assume it's okay if it doesn't exist (sqlite will create it on write), 
    # but for read operations it might be empty.
    if not os.path.exists(db_path):
        print(f"Warning: Database file '{db_path}' does not exist. It will be created upon first write operation.", file=sys.stderr)

    try:
        asyncio.run(serve(db_path))
    except KeyboardInterrupt:
        print("Server stopped by user.", file=sys.stderr)
    except Exception as e:
        print(f"Server error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
