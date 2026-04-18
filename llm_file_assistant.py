# llm_file_assistant.py

import os
import json
from openai import OpenAI
from dotenv import load_dotenv
import fs_tools

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read a file (PDF, TXT, DOCX) and return its text content and metadata.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "Path to the file"}
                },
                "required": ["filepath"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List all files in a directory, optionally filtered by extension.",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {"type": "string", "description": "Path to the directory"},
                    "extension": {"type": "string", "description": "Optional file extension filter e.g. pdf, txt"},
                },
                "required": ["directory"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write text content to a file. Creates directories if they don't exist.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "Destination file path"},
                    "content": {"type": "string", "description": "Text content to write"},
                },
                "required": ["filepath", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_in_file",
            "description": "Search for a keyword inside a file. Returns matching lines with surrounding context.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "Path to the file"},
                    "keyword": {"type": "string", "description": "Keyword to search for"},
                },
                "required": ["filepath", "keyword"],
            },
        },
    },
]

def dispatch_tool(name: str, args: dict):
    tool_map = {
        "read_file": fs_tools.read_file,
        "list_files": fs_tools.list_files,
        "write_file": fs_tools.write_file,
        "search_in_file": fs_tools.search_in_file,
    }
    fn = tool_map.get(name)
    if not fn:
        return {"error": f"Unknown tool: {name}"}
    return fn(**args)

def run_assistant(user_query: str):
    print(f"\n{'='*50}")
    print(f"User: {user_query}")
    print(f"{'='*50}")

    messages = [
        {
            "role": "system",
            "content": (
                "You are a file system assistant. "
                "Resumes are stored in the 'resumes/' folder. "
                "Use the provided tools to help the user with file operations. "
                "Always use tools when working with files — do not guess file contents."
            ),
        },
        {"role": "user", "content": user_query},
    ]

    while True:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
        )

        message = response.choices[0].message

        if not message.tool_calls:
            print(f"\nAssistant: {message.content}")
            return message.content

        messages.append(message)

        for tool_call in message.tool_calls:
            name = tool_call.function.name
            args = json.loads(tool_call.function.arguments)

            print(f"\n[Tool Call] {name}({args})")
            result = dispatch_tool(name, args)
            print(f"[Tool Result] {json.dumps(result, indent=2)[:300]}...")  # truncated log

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result),
            })

if __name__ == "__main__":
    run_assistant("Read all resumes in the resumes folder")
    run_assistant("Find resumes mentioning Python experience")
    run_assistant("Create a summary file for resumes/Chirag-Goel.pdf")