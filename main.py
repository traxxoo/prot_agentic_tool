import os
import argparse
import sys 

from dotenv import load_dotenv
from google import genai 
from google.genai import types

from prompts import system_prompt
from call_function import available_functions, call_function
from config import MAX_ITERS




def main():
    parser = argparse.ArgumentParser(description = "Agentic chatbot")
    parser.add_argument("prompt", type=str, help="User input here:") 
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    load_dotenv()

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable not set")

    client = genai.Client(api_key=api_key)
    messages = [types.Content(role="user", parts=[types.Part(text=args.prompt)])]

    if args.verbose:
        print("User prompt:", args.prompt) 

    for _ in range(MAX_ITERS):
        try:
            final_response  = generate_content(client,messages,args.verbose)
            if final_response:
                print("Final response:")
                print(final_response)
                return
        except Exception as e:
            print(f"an error occured in generating response{e}")

    print(f"Maximum iteration reached{MAX_ITERS}")
    sys.exit(1)
                       


def generate_content(client, messages, verbose):
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt)
    )

    if not response.usage_metadata:
        raise RuntimeError("API request failed plz try again")

    if verbose:
        print("Prompt tokens:", response.usage_metadata.prompt_token_count)
        print("Response tokens:", response.usage_metadata.candidates_token_count)

    if response.candidates:
        for item in response.candidates:
            if item.content:
                messages.append(item.content)

    if not response.function_calls:
        return response.text
       
    function_responses = []
    for function_call in response.function_calls:
        result = call_function(function_call, verbose)

        if (
            not result.parts
            or not result.parts[0].function_response
            or not result.parts[0].function_response.response
        ):
            raise RuntimeError(f"Empty function response for {function_call.name}")

        function_responses.append(result.parts[0])

        if verbose:
            print(f"-> {result.parts[0].function_response.response}")

    messages.append(types.Content(role="user", parts=function_responses))
    
if __name__ == "__main__":
    main()
