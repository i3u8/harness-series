from mcp.server.mcpserver import MCPServer as FastMCP
m = FastMCP("demo")
@m.tool()
def echo(text: str) -> str:
    """Echo text back."""
    return text
@m.tool()
def add(a: int, b: int) -> int:
    """Add two integers."""
    return a + b
m.run()
