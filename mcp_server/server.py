from mcp.server.fastmcp import FastMCP

mcp = FastMCP("repare-tools")

@mcp.tool()
def ping() -> str:
    """Teste rápido pra validar que o MCP server está respondendo."""
    return "pong"

def main() -> None:
    mcp.run()

if __name__ == "__main__":
    main()
