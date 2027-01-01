import logging

# Must run before `from rag import ...`: rag.py calls load_chunks() at import
# time, and its INFO log is silently dropped while the root logger sits at the
# default WARNING level. basicConfig writes to stderr, which is required here —
# on the stdio transport, stdout is the MCP protocol channel.
logging.basicConfig(level=logging.INFO)

from fastmcp import FastMCP
from rag import search

logger = logging.getLogger(__name__)

mcp = FastMCP("Knowledge Base Server")

@mcp.tool()
def search_knowledge_base(user_query):

    """ Searches the Zorvex Technologies company knowledge base: leave, medical, HR, hiring, tech, incident reports and travel expense policies. Use it for any question about company policies or documents. Returns the most relevant passages with their source."""

    results = search(user_query, 2)

    logger.info(f"Knowledge base search : {user_query}")
    for r in results:
        logger.info(f".    {r['score']:.2f} - {r['source']} #{r['chunk_id']}")

    blocks = []
    for r in results:
        sourceFileName = r["source"]
        chunk_id = r["chunk_id"]
        chunkText = r["text"]

        header = f"{sourceFileName} - #{chunk_id}"
        block = f"{header}\n{chunkText}"
        blocks.append(block)

    return "\n\n".join(blocks)

mcp.run(show_banner=False)