import os
import subprocess

from google.genai import types


def run_python_file(working_directory, file_path, args=None):
    try:
        working_directory = os.path.abspath(working_directory)
        absolute_file_path = os.path.normpath(
            os.path.join(working_directory, file_path)
        )

        valid_file_path = (
            os.path.commonpath([working_directory, absolute_file_path])
            == working_directory
        )

        if not valid_file_path:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(absolute_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not absolute_file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", absolute_file_path]

        if args is not None:
            command.extend(args)

        process = subprocess.run(
            command, cwd=working_directory, text=True, capture_output=True
        )

        result = ""

        if process.returncode != 0:
            result += f"Process exited with code {process.returncode}\n"

        if len(process.stdout) + len(process.stderr) == 0:
            result += "No output produced\n"
        else:
            result += f"STDOUT: {process.stdout}\n"
            result += f"STDERR: {process.stderr}\n"

        return result

    except Exception as e:
        return f"Error: executing Python file: {e}"


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Execute a python script from a file.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Arguments to be passed to the python script.",
            ),
        },
        required=["file_path"],
    ),
)
