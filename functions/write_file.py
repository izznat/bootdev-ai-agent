import os

from google.genai import types


def write_file(working_directory, file_path, content):
    try:
        working_directory = os.path.abspath(working_directory)
        file_path = os.path.normpath(os.path.join(working_directory, file_path))

        valid_file_path = (
            os.path.commonpath([working_directory, file_path]) == working_directory
        )

        if not valid_file_path:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        if os.path.isdir(file_path):
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        with open(file_path, mode="w") as f:
            f.write(content)
            return f'Successfully write to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f"Error: An unexpected error occurred: {e}"


schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Write string to a file. Create new if file does not exist and overwrite if it does exist.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path where the string will be written relative to the working directory.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content decoded as string to be written to the target file.",
            ),
        },
        required=["file_path", "content"],
    ),
)
