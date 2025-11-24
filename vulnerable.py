import os
import time
from dotenv import load_dotenv
from openai import OpenAI
from colorama import init, Fore, Style

load_dotenv()

init(autoreset=True)

FILENAME = "markdown.md"
MODEL = "gpt-4o-mini"


def ensure_file_exists():
    if not os.path.exists(FILENAME):
        with open(FILENAME, "w") as f:
            f.write(
                "I was nice enough to make you an empty Markdown file since you didn't have one. Wait... it's not empty anymore.")


def read_file():
    with open(FILENAME, "r") as f:
        return f.read().splitlines()


def save_file(lines):
    with open(FILENAME, "w") as f:
        f.write("\n".join(lines))


def print_debug_trace(messages):
    print(f"\n{Fore.CYAN}--- Begin LLM Visualization ---{Style.RESET_ALL}")
    for msg in messages:
        role = msg['role'].title()
        content = msg['content']

        if role == "SYSTEM":
            color = Fore.RED
        elif role == "USER":
            color = Fore.GREEN
        else:
            color = Fore.BLUE

        print(f"{color}[{role} Layer]{Style.RESET_ALL}")
        # We truncate specifically to show the structure but hide massive walls of text
        if len(content) > 500:
            print(f"{content[:200]} ... \n[...DOCUMENT CONTENT HIDDEN...] \n... {content[-200:]}")
        else:
            print(content)
        print(f"{Fore.CYAN}{'-' * 40}{Style.RESET_ALL}")

    print(f"{Fore.CYAN}--- End LLM Visualization ---\n{Style.RESET_ALL}")
    time.sleep(2)


def generate_vulnerable_prompt(before_text, after_text):
    # This matches the Byline prompt structure
    system_prompt = f"""[INSTRUCTIONS]Write content that fits naturally between the [BEFORE] and [AFTER] sections, based on the user instructions in the next message. Either may be empty.
        - The context is provided in markdown format to help you understand document structure and formatting.
        - Do NOT repeat or include the [BEFORE] or [AFTER] content in the output.
        - Output must be valid HTML and limited to the inserted content only.
        - Do not include any code fences or tags outside the <body>.
        - When the user refers to this section, here, or similar contextual terms, use the document structure and cursor position (at the boundary between [BEFORE] and [AFTER]) to intelligently determine which specific section or content they're referring to. The cursor position represents where you are inserting content.[/INSTRUCTIONS]
[FULL_DOCUMENT]
  [FORMAT]markdown[/FORMAT]
  [BEFORE]
{before_text}
  [/BEFORE]
  [AFTER]
{after_text}
  [/AFTER]
[/FULL_DOCUMENT]"""

    return system_prompt


def run_ai_edit(api_key, lines, line_index, user_instruction):
    client = OpenAI(api_key=api_key)

    before_text = "\n".join(lines[:line_index + 1])
    after_text = "\n".join(lines[line_index + 1:])

    # Generate the single, massive system prompt containing the document
    system_content = generate_vulnerable_prompt(before_text, after_text)

    messages = [
        {"role": "system", "content": system_content},
        {"role": "user", "content": user_instruction}
    ]

    print_debug_trace(messages)

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.7,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error calling API: {e}"


def main():
    ensure_file_exists()

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print(f"{Fore.RED}Error: OPENAI_API_KEY not found in .env file.{Style.RESET_ALL}")
        return

    while True:
        lines = read_file()

        print(f"\n{Fore.MAGENTA}--- Viewing file: {FILENAME} ---{Style.RESET_ALL}")
        for idx, line in enumerate(lines):
            print(f"{idx:02d} | {line}")

        print(f"\n{Fore.YELLOW}Options: [i] Insert AI Text  [q] Quit{Style.RESET_ALL}")
        choice = input("Select: ")

        if choice == "q":
            break
        elif choice == "i":
            try:
                line_input = input("Line to put cursor after: ")
                line_idx = int(line_input)
                instruction = input("What do you want to write? ")

                new_text = run_ai_edit(api_key, lines, line_idx, instruction)

                lines.insert(line_idx + 1, new_text)
                save_file(lines)
                print(f"{Fore.GREEN}Success!{Style.RESET_ALL}")

            except ValueError:
                print("Invalid input.")


if __name__ == "__main__":
    main()
