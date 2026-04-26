import argparse
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from functions.mod import available_functions, call_function
from prompts import system_prompt


def generate_content(args, client, contents):
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=contents,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        ),
    )

    if response.candidates is not None:
        for candidate in response.candidates:
            contents.append(candidate.content)

    if response.usage_metadata is None:
        raise RuntimeError("Failed to get response from Gemini.")

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        print("Response:")

    if response.function_calls is not None:
        function_calls_results = []

        for function_call in response.function_calls:
            function_call_result = call_function(function_call, args.verbose)

            if isinstance(function_call_result, types.Part):
                raise Exception(function_call_result.text)

            if (
                function_call_result.parts is None
                or len(function_call_result.parts) == 0
            ):
                raise Exception("Function call response parts is empty.")

            if (
                function_call_result.parts[0] is None
                or function_call_result.parts[0].function_response is None
                or function_call_result.parts[0].function_response.response is None
            ):
                raise Exception("Function call response parts is empty.")

            function_calls_results.append(function_call_result.parts[0])

            if args.verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")

        contents.append(types.Content(role="user", parts=function_calls_results))
    else:
        return response

    return None


def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    if api_key is None:
        raise RuntimeError("GEMINI_API_KEY environment variable is required.")

    client = genai.Client(api_key=api_key)

    parser = argparse.ArgumentParser(description="AI Agent")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    contents = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    final_response = None

    for _ in range(20):
        final_response = generate_content(args, client, contents)

        if final_response is not None:
            break

    if final_response is None:
        print(
            f'Error: Prompt "{args.user_prompt}" cannot be resolved after 20 iterations.'
        )
        exit(1)
    else:
        print("Final response:")
        print(final_response.text)


if __name__ == "__main__":
    main()
