from main import mcp


def run_server() -> None:
    """Ejecuta el servidor MCP para administración de EC2."""
    print("Iniciando el servidor MCP de AWS EC2...")
    mcp.run()


if __name__ == "__main__":
    run_server()

