import os
from google.genai import types

def write_file(working_directory, file_path, content):
    try:
        abs_working_directory = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(abs_working_directory,file_path))
        if os.path.commonpath([abs_working_directory, target_file]) != abs_working_directory:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        if os.path.isdir(target_file):
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        os.makedirs(os.path.dirname(target_file), exist_ok = True)
        
        with open(target_file, "w") as f:
            f.write(content)

        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)' 
    except Exception as e:
        return f"Error: an error occured {e}"




schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="write text(given/passed into the function) into the specified file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path", "content"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="the path of the file where is to be written",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="the text which should be written in the file",
            ),

        },
    ),
)

