#!/usr/bin/env python3
"""Example: Add custom tools to the catalog."""
from tools.catalog import ToolCatalog, Tool


def main():
    catalog = ToolCatalog()
    
    # Add custom tool
    custom_tool = Tool(
        name="send_email",
        description="Send email notification to user",
        domain="communication",
        parameters={
            "recipient": "string",
            "subject": "string",
            "body": "string"
        },
        examples=["Send confirmation email", "Notify user about update"]
    )
    
    catalog.tools[custom_tool.name] = custom_tool
    
    print(f"Added tool: {custom_tool.name}")
    print(f"Total tools: {len(catalog.tools)}")
    print("\nTool definition:")
    print(custom_tool.to_text_chunk())


if __name__ == "__main__":
    main()
