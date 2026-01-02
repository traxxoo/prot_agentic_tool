import os
from config import MAX_CHARS
from google.genai import types

def get_file_content(working_directory, file_path):
    try:
        abs_working_dir = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(abs_working_dir, file_path))
        if not os.path.commonpath([abs_working_dir, target_file]) == abs_working_dir:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        file_content_string = ""
        with open(target_file, "r") as f:
            content = f.read(MAX_CHARS)
            extra = f.read(1)
            if len(content) == MAX_CHARS and extra != "":
                file_content_string = content
                file_content_string += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
            else:
                file_content_string = content
        return file_content_string
    except Exception as e:
        return f"Error: an error occurred {e}"



schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="display the content of the specified file, if it's above 10000 words, truncate it and mention that at the end of the output",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="file path from where you have to display the conent",
            ),
        },
    ),
)
        
