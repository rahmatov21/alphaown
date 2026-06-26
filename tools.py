import os
import json
import shutil
import subprocess
from pathlib import Path
from duckduckgo_search import DDGS
from utils import normalize_and_validate_path, get_workspace_root

# ---------------------------------------------------------------------------
# Tool Implementations
# ---------------------------------------------------------------------------

def write_file(path: str, content: str) -> str:
    try:
        filepath = normalize_and_validate_path(path)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"Successfully wrote to {path}"
    except Exception as e:
        return f"Error writing file: {str(e)}"

def append_file(path: str, content: str) -> str:
    try:
        filepath = normalize_and_validate_path(path)
        with open(filepath, 'a', encoding='utf-8') as f:
            f.write(content)
        return f"Successfully appended to {path}"
    except Exception as e:
        return f"Error appending to file: {str(e)}"

def read_file(path: str) -> str:
    try:
        filepath = normalize_and_validate_path(path)
        if not filepath.exists():
            return f"Error: File {path} does not exist."
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {str(e)}"

def edit_file(path: str, old_text: str, new_text: str) -> str:
    try:
        filepath = normalize_and_validate_path(path)
        if not filepath.exists():
            return f"Error: File {path} does not exist."
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if old_text not in content:
            return "Error: old_text not found in the file."
            
        content = content.replace(old_text, new_text)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"Successfully edited {path}"
    except Exception as e:
        return f"Error editing file: {str(e)}"

def delete_file(path: str) -> str:
    try:
        filepath = normalize_and_validate_path(path)
        if not filepath.exists():
            return f"Error: File {path} does not exist."
        filepath.unlink()
        return f"Successfully deleted {path}"
    except Exception as e:
        return f"Error deleting file: {str(e)}"

def rename_file(old_path: str, new_path: str) -> str:
    try:
        old_filepath = normalize_and_validate_path(old_path)
        new_filepath = normalize_and_validate_path(new_path)
        if not old_filepath.exists():
            return f"Error: Source file {old_path} does not exist."
        old_filepath.rename(new_filepath)
        return f"Successfully renamed {old_path} to {new_path}"
    except Exception as e:
        return f"Error renaming file: {str(e)}"

def list_directory(path: str = ".") -> str:
    try:
        dirpath = normalize_and_validate_path(path)
        if not dirpath.is_dir():
            return f"Error: {path} is not a directory or does not exist."
        items = list(dirpath.iterdir())
        if not items:
            return "Directory is empty."
        return "\n".join(f"{'[DIR]' if p.is_dir() else '[FILE]'} {p.name}" for p in items)
    except Exception as e:
        return f"Error listing directory: {str(e)}"

def create_directory(path: str) -> str:
    try:
        dirpath = normalize_and_validate_path(path)
        dirpath.mkdir(parents=True, exist_ok=True)
        return f"Successfully created directory {path}"
    except Exception as e:
        return f"Error creating directory: {str(e)}"

def remove_directory(path: str) -> str:
    try:
        dirpath = normalize_and_validate_path(path)
        if not dirpath.is_dir():
            return f"Error: {path} is not a directory or does not exist."
        shutil.rmtree(dirpath)
        return f"Successfully removed directory {path}"
    except Exception as e:
        return f"Error removing directory: {str(e)}"

def current_directory() -> str:
    try:
        return str(get_workspace_root())
    except Exception as e:
        return f"Error getting current directory: {str(e)}"

def file_exists(path: str) -> str:
    try:
        filepath = normalize_and_validate_path(path)
        return "True" if filepath.exists() else "False"
    except Exception as e:
        return f"Error checking file existence: {str(e)}"

def search_files(pattern: str) -> str:
    try:
        workspace = get_workspace_root()
        # Simplified recursive search
        matches = list(workspace.rglob(pattern))
        if not matches:
            return f"No files found matching pattern '{pattern}'"
        return "\n".join(str(p.relative_to(workspace)) for p in matches)
    except Exception as e:
        return f"Error searching files: {str(e)}"

def run_python(file: str) -> str:
    try:
        filepath = normalize_and_validate_path(file)
        if not filepath.exists():
            return f"Error: Python file {file} does not exist."
        
        result = subprocess.run(
            ["python", str(filepath)],
            capture_output=True,
            text=True,
            cwd=get_workspace_root()
        )
        
        output = f"Return code: {result.returncode}\n"
        output += f"Stdout:\n{result.stdout}\n" if result.stdout else "Stdout: <empty>\n"
        output += f"Stderr:\n{result.stderr}\n" if result.stderr else "Stderr: <empty>\n"
        return output
    except Exception as e:
        return f"Error running python script: {str(e)}"

def run_shell(command: str) -> str:
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            cwd=get_workspace_root()
        )
        
        output = f"Return code: {result.returncode}\n"
        output += f"Stdout:\n{result.stdout}\n" if result.stdout else "Stdout: <empty>\n"
        output += f"Stderr:\n{result.stderr}\n" if result.stderr else "Stderr: <empty>\n"
        return output
    except Exception as e:
        return f"Error running shell command: {str(e)}"

def search_web(query: str) -> str:
    try:
        results = DDGS().text(query, max_results=5)
        if not results:
            return f"No results found for query '{query}'"
        
        output = []
        for r in results:
            output.append(f"Title: {r.get('title')}\nURL: {r.get('href')}\nSnippet: {r.get('body')}\n")
        return "\n---\n".join(output)
    except Exception as e:
        return f"Error searching the web: {str(e)}"

# ---------------------------------------------------------------------------
# Tool Dispatcher
# ---------------------------------------------------------------------------

AVAILABLE_TOOLS = {
    "write_file": write_file,
    "append_file": append_file,
    "read_file": read_file,
    "edit_file": edit_file,
    "delete_file": delete_file,
    "rename_file": rename_file,
    "list_directory": list_directory,
    "create_directory": create_directory,
    "remove_directory": remove_directory,
    "current_directory": current_directory,
    "file_exists": file_exists,
    "search_files": search_files,
    "run_python": run_python,
    "run_shell": run_shell,
    "search_web": search_web,
}

def execute_tool(name: str, args: dict) -> str:
    """Executes a tool by name with the given arguments."""
    if name not in AVAILABLE_TOOLS:
        return f"Error: Tool '{name}' is not recognized."
    
    try:
        return AVAILABLE_TOOLS[name](**args)
    except TypeError as e:
        return f"Error: Invalid arguments for tool '{name}': {str(e)}"
    except Exception as e:
        return f"Error executing tool '{name}': {str(e)}"

# ---------------------------------------------------------------------------
# OpenAI Tool Declarations
# ---------------------------------------------------------------------------

TOOLS_DECLARATION = [
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Writes complete content to a file, overwriting if it exists.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path to the file"},
                    "content": {"type": "string", "description": "Content to write"}
                },
                "required": ["path", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "append_file",
            "description": "Appends content to the end of a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path to the file"},
                    "content": {"type": "string", "description": "Content to append"}
                },
                "required": ["path", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Reads the content of a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path to the file"}
                },
                "required": ["path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "edit_file",
            "description": "Replaces a specific string of text within a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path to the file"},
                    "old_text": {"type": "string", "description": "The exact text to be replaced"},
                    "new_text": {"type": "string", "description": "The new text to insert"}
                },
                "required": ["path", "old_text", "new_text"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_file",
            "description": "Deletes a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path to the file"}
                },
                "required": ["path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "rename_file",
            "description": "Renames a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "old_path": {"type": "string", "description": "Current path to the file"},
                    "new_path": {"type": "string", "description": "New path for the file"}
                },
                "required": ["old_path", "new_path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_directory",
            "description": "Lists contents of a directory. Defaults to the current workspace root.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path to the directory (optional, defaults to '.')"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_directory",
            "description": "Creates a new directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path to the new directory"}
                },
                "required": ["path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "remove_directory",
            "description": "Removes a directory and all its contents recursively.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path to the directory"}
                },
                "required": ["path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "current_directory",
            "description": "Returns the absolute path of the current workspace.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "file_exists",
            "description": "Checks if a file exists.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path to the file"}
                },
                "required": ["path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_files",
            "description": "Searches for files matching a glob pattern.",
            "parameters": {
                "type": "object",
                "properties": {
                    "pattern": {"type": "string", "description": "Glob pattern (e.g., '*.py', '**/*.txt')"}
                },
                "required": ["pattern"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "run_python",
            "description": "Executes a python script locally.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file": {"type": "string", "description": "Path to the python file to run"}
                },
                "required": ["file"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "run_shell",
            "description": "Executes a shell command locally inside the workspace folder.",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "The shell command string to execute"}
                },
                "required": ["command"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "Searches the web using DuckDuckGo and returns summaries of the top results.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "The search query string"}
                },
                "required": ["query"]
            }
        }
    }
]
