"""Smoke test for the MCP server entry point."""

import asyncio

EXPECTED_TOOLS = {
    "saft_load",
    "saft_validate",
    "saft_summary",
    "saft_query_invoices",
    "saft_tax_summary",
    "saft_query_customers",
    "saft_query_products",
    "saft_get_invoice",
    "saft_anomaly_detect",
    "saft_compare",
    "saft_aging",
    "saft_export",
    "saft_stats",
}


def test_server_imports_and_registers_all_tools():
    """Fails when the installed MCP SDK no longer provides the API server.py is written for."""
    from saft_mcp.server import mcp

    tools = asyncio.run(mcp.list_tools())
    assert {t.name for t in tools} == EXPECTED_TOOLS
