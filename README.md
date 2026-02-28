# Agentic Game-Builder AI

Hello! This is my submission for the Agentic AI technical assignment. I've built an autonomous AI agent that takes a simple, natural-language game idea and brings it to life as a playable web game.

The core of this project wasn't just to get an LLM to write code, but to engineer a reliable, multi-step system that can reason, clarify, plan, and execute—much like a real development team.

<br>

DEMOS link: https://drive.google.com/drive/folders/1uB2HVBDwcMboR0DmqNcSNKuN5vUhS6LK?usp=sharing 


---

##  How It Works in 30 Seconds

1.  **You provide a game idea:** Anything from "a snake game" to a detailed paragraph.
2.  **The Agent asks questions:** If your idea is vague, the "Clarifier" agent will ask for more details to ensure it knows what to build.
3.  **The Agent makes a plan:** The "Planner" agent thinks like an architect, designing the game's structure and logic.
4.  **The Agent writes the code:** The "Coder" agent takes the plan and generates the final `index.html`, `style.css`, and `game.js` files.
5.  **You get a playable game:** The finished game is saved to your local machine, ready to play in your browser.

---

##  Getting Started: Running the Agent

This project is fully containerized with Docker, so you can run it anywhere without worrying about dependencies.

### Prerequisites
*   [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running.
*   A Google Gemini API Key. You can get one from [Google AI Studio](https://aistudio.google.com/app/apikey).

### Step 1: Create your `.env` file
The agent needs your API key to work. Create a file named `.env` in the root of this project. **This file is included in `.gitignore` and will not be uploaded to GitHub.**

Inside the `.env` file, add your key like this:
Create .env if needed 
```env
GEMINI_API_KEY=your_actual_api_key_goes_here




Step2: Build Docker Image
     docker build -t game-builder-agent .

Step3: Run the Agent:

# This command runs the agent interactively and maps the container's 
# output folder to a new "output" folder on your machine.

# For Mac/Linux:
docker run -it --rm -v "$(pwd)/output:/app/output" game-builder-agent

# For Windows PowerShell:
# docker run -it --rm -v "${PWD}/output:/app/output" game-builder-agent









## My Architectural Approach
I designed the agent as a **Sequential State Machine**. It’s a simple but incredibly robust pattern that ensures each step is completed successfully before the next one begins. The agent moves through three distinct "personalities" or sub-agents, each with a specific job.


[Your Game Idea] ->  Clarifier -> Planner -> Coder ->  Playable Game




### 1. The Clarifier Agent (Phase 1: Clarification)
*   **Personality:** A meticulous Product Manager.
*   **Goal:** To eliminate ambiguity. It checks the initial prompt for core mechanics, controls, and win/loss conditions. If any are missing, it asks targeted questions until the requirements are solid. It's programmed to stop asking after a few turns to avoid getting stuck in a loop.

### 2. The Planner Agent (Phase 2: Planning)
*   **Personality:** A seasoned Game Architect.
*   **Goal:** To create a blueprint. It takes the fully clarified requirements and produces a detailed technical plan. I specifically instructed it to design a simple, single-file JavaScript architecture to ensure the Coder agent wouldn't get confused and could deliver a runnable game every time.

### 3. The Coder Agent (Phase 3: Execution)
*   **Personality:** A focused Senior Developer.
*   **Goal:** To write clean, working code. It strictly follows the plan from the previous phase and generates the complete HTML, CSS, and JavaScript files, wrapping them in special tags so my Python script can parse and save them.

---

##  Design Choices & Trade-Offs
Every engineering project involves trade-offs. Here are some of the key decisions I made and why:

*   **Custom Python Orchestrator vs. Frameworks (like LangChain):** I chose to write the orchestration logic from scratch in Python. While frameworks like LangChain are powerful, they can add unnecessary complexity and overhead for a well-defined workflow like this. A custom script gave me precise control over the prompts and logic, kept the Docker image lean, and made debugging much more straightforward.

*   **Vanilla JS as the Default:** I instructed the Planner to strongly prefer Vanilla JS with HTML5 Canvas. A framework like Phaser is fantastic, but often requires external image assets. Since an LLM can't generate `.png` files, relying on primitive shapes drawn with the Canvas API guarantees that every game the agent builds is 100% self-contained and will run out-of-the-box.

*   **Full Context Memory:** The entire conversation from the clarification phase is passed down to the Planner and Coder. The trade-off is a slightly higher token cost, but the benefit is immense: the Coder has perfect, unfiltered context of the user's original intent, leading to a final product that more accurately reflects the initial idea.

---

##  Future Improvements (With More Time)
This is a solid foundation, but with more time, here’s how I’d take it to the next level:

1.  **Self-Correction & Debugging Loop:** I would add a fourth "QA Agent" phase. This agent would read the code generated by the Coder, look for common errors (syntax errors, logic bugs, missing event listeners), and send it back to the Coder with instructions for a fix. This would make the system even more reliable.

2.  **Asset Generation:** I'd integrate an image generation API (like DALL-E) to create simple sprites for the player, enemies, and items, moving beyond basic rectangles and circles.

3.  **Interactive Planning:** I would allow the user to see the plan generated by the Planner agent and give feedback or request changes *before* the code is written, saving a full generation cycle if the plan isn't quite right.