import os

from google.genai import types

from config import MAX_FILE_CHARACTERS


def get_file_content(working_directory, file_path):
    try:
        working_directory = os.path.abspath(working_directory)
        file_path = os.path.normpath(os.path.join(working_directory, file_path))

        valid_file_path = (
            os.path.commonpath([working_directory, file_path]) == working_directory
        )

        if not valid_file_path:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(file_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        with open(file_path) as f:
            file_content_string = f.read(MAX_FILE_CHARACTERS)

            if f.read(1):
                file_content_string += (
                    f'[...File "{file_path}" is truncated at {MAX_FILE_CHARACTERS}]'
                )

        return file_content_string
    except Exception as e:
        return f"Error: An unexpected error occurred: {e}"


schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Get the content of a file decoded as string.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path relative to the working directory.",
            )
        },
        required=["file_path"],
    ),
)
