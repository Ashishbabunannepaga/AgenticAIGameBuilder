import os
import sys
import re
import time
import google.generativeai as genai
from dotenv import load_dotenv
from google.api_core.exceptions import ResourceExhausted

load_dotenv()

API_KEY = os.environ.get("GEMINI_API_KEY")
if not API_KEY:
    print("Error: GEMINI_API_KEY environment variable not set. Please check your .env file.")
    sys.exit(1)

genai.configure(api_key=API_KEY)
MODEL_NAME = "gemini-1.5-pro" 

def setup_model(system_instruction):
    return genai.GenerativeModel(
        model_name=MODEL_NAME,
        system_instruction=system_instruction
    )

# --- Helper Function for API Calls ---
def safe_api_call(func, *args, **kwargs):
    """Wraps API calls with an automatic retry mechanism for rate limits."""
    max_retries = 3
    delay = 20
    
    for attempt in range(max_retries):
        try:
            return func(*args, **kwargs)
        except ResourceExhausted as e:
            print(f"\n [Rate Limit Reached] Google API requested a cooldown.")
            if attempt < max_retries - 1:
                print(f" Waiting {delay} seconds before retrying (Attempt {attempt + 1}/{max_retries})...")
                time.sleep(delay)
            else:
                print("\nError: Repeatedly hit rate limits. Please try again later.")
                raise e

# --- Prompts ---
CLARIFIER_PROMPT = """
You are a Game Requirements Analyst. The user wants to build a web game.
Your goal is to ensure the requirements are clear enough to build a working HTML/JS game.
Look for: Core mechanics, Win/Loss conditions, and Player controls.
- If the request is too vague, ask exactly ONE clarifying question.
- Do NOT ask unnecessary questions. If the basic idea is understandable, accept it.
- If the requirements are clear enough to proceed, respond with EXACTLY and ONLY the word: CLEAR
"""

PLANNER_PROMPT = """
You are a Lead Game Architect. Based on the provided requirements, design a structured plan for the game.
The game MUST be built using Vanilla JavaScript and HTML5 Canvas. Do not rely on external image assets; use basic shapes for rendering.
CRITICAL RULE: The entire game MUST be contained within exactly THREE files: index.html, style.css, and game.js. Do NOT plan for a complex folder structure or multiple JS files. Everything must go into game.js.
Output a structured Markdown document including:
1. Game Mechanics & Rules
2. Controls
3. Game Loop logic
4. Core Systems (Input handling, Rendering, State management)
DO NOT write the actual source code yet.
"""

CODER_PROMPT = """
You are an Expert Game Developer. Based on the provided architectural plan, write the complete, runnable code for the game.
You must output exactly three files: index.html, style.css, and game.js.
Wrap the contents of EACH file in custom XML tags like this:

<file name="index.html">
<!DOCTYPE html>
...html code...
</file>

<file name="style.css">
...css code...
</file>

<file name="game.js">
...javascript code...
</file>

CRITICAL RULES:
- Ensure the game works perfectly when index.html is opened locally.
- Do NOT use markdown code block backticks (```) inside the <file> tags.
- Ensure script and css are linked correctly in the HTML.
"""

def extract_files(text):
    pattern = r'<file name="(.*?)">(.*?)</file>'
    matches = re.findall(pattern, text, re.DOTALL)
    return matches

def main():
    print("=========================================")
    print(" Agentic Game-Builder AI Initialized")
    print("=========================================\n")
    
    user_idea = input("Enter your game idea: ")
    
    # Phase 1: Clarification
    print("\n[Phase 1: Clarification] Thinking...")
    clarifier = setup_model(CLARIFIER_PROMPT)
    chat = clarifier.start_chat(history=[])
    
    max_turns = 3
    turns = 0
    requirements = user_idea
    
    response = safe_api_call(chat.send_message, user_idea)
    
    while "CLEAR" not in response.text.strip().upper() and turns < max_turns:
        print(f"\n Agent: {response.text.strip()}")
        user_answer = input("👤 You: ")
        requirements += f"\nAgent asked: {response.text.strip()}\nUser answered: {user_answer}"
        response = safe_api_call(chat.send_message, user_answer)
        turns += 1

    print("\n Requirements Clarified!")

    # Phase 2: Planning
    print("\n[Phase 2: Planning] Generating architectural plan...")
    planner = setup_model(PLANNER_PROMPT)
    plan_response = safe_api_call(planner.generate_content, f"Here are the game requirements:\n{requirements}")
    
    try:
        plan = plan_response.text
    except ValueError:
        print("\n Error: The AI Planner returned an empty response. Please try again.")
        sys.exit(1)
        
    print("\n Internal Plan Generated:")
    print("-" * 40)
    print(plan)
    print("-" * 40)

    # Phase 3: Execution (Coding)
    print("\n[Phase 3: Execution] Writing code (this may take a minute)...")
    coder = setup_model(CODER_PROMPT)
    code_response = safe_api_call(coder.generate_content, f"Here is the game plan:\n{plan}")
    
    try:
        code_text = code_response.text
    except ValueError:
        print("\n Error: The AI Coder failed to generate the code. This occasionally happens if the model gets confused by the prompt. Please run the script again.")
        sys.exit(1)
    
    # Parse and Save
    files = extract_files(code_text)
    
    if not files:
        print(" Error: The agent failed to format the code correctly.")
        print("Raw output:\n", code_text)
        sys.exit(1)

    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)

    print(f"\n Saving files to ./{output_dir}/...")
    for file_name, file_content in files:
        file_path = os.path.join(output_dir, file_name.strip())
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(file_content.strip())
        print(f"  -> Created {file_name.strip()}")

    print("\n Game generation complete! Open ./output/index.html in your browser to play.")

if __name__ == "__main__":
    main()