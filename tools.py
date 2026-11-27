import os
import shutil
import subprocess
from pathlib import Path

def create_overwrite_file(name: str, content: list) -> str:
    root = Path.cwd().resolve()
    target = Path(name).resolve()
    if root == target or not target.is_relative_to(root):
        return f"Sorry; The file {name} can't be created as its not in workscope of tool"
    try:
        with open(name, "w", encoding="utf-8") as file:
            for line in content:
                file.write(f"{line}\n")

        return f"File {name} created/written successfully."

    except Exception as e:
        return f"Error creating file: {e}"

def read_file(name: str) -> str:
    root = Path.cwd().resolve()
    target = Path(name).resolve()
    if root == target or not target.is_relative_to(root):
        return f"Sorry; The file {name} can't be read as its not in workscope of tool"
    try:
        with open(name, "r", encoding="utf-8") as file:
            return file.read()

    except FileNotFoundError:
        return f'No file with name "{name}" exists.'

    except Exception as e:
        return f"Error reading file: {e}"

def append_file(name: str, content: list) -> str:
    root = Path.cwd().resolve()
    target = Path(name).resolve()
    if root == target or not target.is_relative_to(root):
        return f"Sorry; can't append into the file {name} as its not in the workscope of tool."

    if not os.path.exists(name):
        return f"Error : File {name} doesn't exist to append anything. Need to create the file first."
    
    try:
        with open(name, "a", encoding="utf-8") as file:
            for line in content:
                file.write(f"{line}\n")

        return f"Content successfully appended to {name}."

    except Exception as e:
        return f"Error appending to file: {e}"

def del_file(names: list) -> str:
    root = Path.cwd().resolve()
    result = ""
    files_deleted = 0
    for name in names:
        target = Path(name).resolve()
        if target==root or not target.is_relative_to(root):
            result += f"The file {name} is not in the workscope of tool, therefore it can't be deleted"
            continue
        try:
            os.remove(name)
            files_deleted += 1

        except FileNotFoundError:
            result += f"File named {name} doesn't exist."

        except PermissionError:
            result += f"You don't have permission to delete {name}."

        except Exception as e:
            result += f"Error deleting file {name}: {e}"

    return f"Number of files Deleted Successfuly : {files_deleted}. {result}"

def create_folder(name:str) -> str:
    try:
        if not os.path.exists(name):
            os.makedirs(name,exist_ok=True)
            return f"Folder {name} has been created Successfuly"
        else:
            return f"folder {name} already exists"
    except Exception as e:
        return f"Error creating folder {name}\nError : {e}"

def del_folder(names: list) -> str:
    root = Path.cwd().resolve()
    result = ""
    folders_deleted = 0
    for name in names:
        target = Path(name).resolve()
        if not target.is_relative_to(root):
            result += f"The file {name} is not in the workscope of tool"
            continue
        try:
            shutil.rmtree(name)
            folders_deleted += 1

        except FileNotFoundError:
            result += f"Folder {name} doesn't exist."

        except PermissionError:
            result += f"You don't have permission to delete folder {name}."

        except Exception as e:
            result += f"Error deleting folder: {e}"

    return f"Number of Folders Deleted Successfuly: {folders_deleted}. {result}"

def run_cmd(command: list,timeout=20) -> str:
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            shell=False,
            timeout=timeout
        )

        output = result.stdout
        errors = result.stderr

        return f"""
            "Exit Code" : {result.returncode},
            "Output" : {output},
            "Errors" : {errors}
        """

    except FileNotFoundError:
        return f"Command not found: {command[0]}"

    except Exception as e:
        return f"Error executing command: {e}"


TOOLS = {
    "create_overwrite_file": create_overwrite_file,
    "read_file": read_file,
    "append_file": append_file,
    "del_file": del_file,
    "create_folder":create_folder,
    "del_folder": del_folder,
    "run_cmd": run_cmd
}


tools = {

    "create_overwrite_file": {
        "function": "create_overwrite_file",
        "description": "Creates a new file or overwrites an existing file with the provided content.",
        "parameters": {
            "name": {
                "type": "string",
                "description": "Name or path of the file to create."
            },
            "content": {
                "type": "array",
                "element_type": "string",
                "description": "List of strings containing the lines to write into the file."
            }
        },
        "required": ["name", "content"]
    },

    "read_file": {
        "function": "read_file",
        "description": "Reads and returns the complete contents of an existing file.",
        "parameters": {
            "name": {
                "type": "string",
                "description": "Name or path of the file to read."
            }
        },
        "required": ["name"]
    },

    "append_file": {
        "function": "append_file",
        "description": "Appends new content to the end of an existing file without overwriting its previous contents.",
        "parameters": {
            "name": {
                "type": "string",
                "description": "Name or path of the existing file."
            },
            "content": {
                "type": "array",
                "element_type": "string",
                "description": "List of strings containing the lines to append."
            }
        },
        "required": ["name", "content"]
    },

    "del_file": {
        "function": "del_file",
        "description": "Accepts a list of file names and deletes those files.",
        "parameters": {
            "names": {
                "type": "array",
                "element_type":"string",
                "description": "Name or path of the file to delete."
            }
        },
        "required": ["names"]
    },

    "create_folder":{
        "function":"create_folder",
        "description":"Creates a new folder",
        "parameters":{
            "name":{
                "type":"string",
                "description":"the name of the folder to be created"
            }
        },
        "required":["name"]
    },

    "del_folder": {
        "function": "del_folder",
        "description": "deletes a folder and all its files and subfolders.",
        "parameters": {
            "names": {
                "type": "array",
                "element_type":"string",
                "description": "Name or path of the folder to delete."
            }
        },
        "required": ["names"]
    },

    "run_cmd": {
        "function": "run_cmd",
        "description": "Executes a system command and returns its standard output, errors, and exit code and Have (shell=false). Windows note: run_cmd executes commands with shell=False. Windows shell built-ins such as dir, echo, copy, del, and cd are provided by cmd.exe and are not standalone executables. To use them, invoke them through cmd, for example: run_cmd([\"cmd\", \"/c\", \"dir\"])",

        "parameters": {
            "command": {
                "type": "array",
                "element_type": "string",
                "description": "Command and its arguments as a list of strings. Example: ['python', '--version']."
            },
            "timeout":{
                "type":"int",
                "description":"time to timeout the command if it hangsout just in case, default is 20s if not provided any."
            }
        },
        "required": ["command"]
    }
}
