import sys
import os
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from config import config
from memory import ConversationMemory
from agent import AIAgent
from utils import Timer, format_execution_time

console = Console()

def print_help():
    help_text = """
    **Available Commands:**
    - `help` / `commands`: Show this help message.
    - `exit` / `quit`: Exit the application.
    - `clear`: Clear the terminal screen.
    - `/reset`: Reset the conversation history.
    - `/model <name>`: Change the AI model (e.g. `/model openai/gpt-4o`).
    - `/save`: Save conversation history to JSON.
    """
    console.print(Panel(Markdown(help_text), title="Commands", border_style="blue"))

def setup_interactive_prompt(agent, memory):
    import prompts
    import importlib
    
    console.print("\n[bold yellow]Analyzing current SYSTEM_PROMPT to generate an enhanced version...[/]")
    
    while True:
        base_prompt = prompts.SYSTEM_PROMPT
        generation_prompt = (
            "Based on the following core instructions, write a comprehensive, detailed, and effective system prompt for yourself. "
            "This will become your actual system prompt for the rest of our chat. "
            "IMPORTANT: Just return the raw system prompt text. Do not use markdown code blocks (like ```) around the text. "
            "Do not include conversational filler like 'Here is the prompt'.\n\n"
            f"Core instructions:\n{base_prompt}"
        )
        
        # We need a temporary memory just for this generation
        temp_memory = ConversationMemory()
        temp_memory.messages = [
            {"role": "system", "content": "You are an expert prompt engineer. Your job is to take raw instructions and turn them into a polished system prompt for an autonomous AI."},
            {"role": "user", "content": generation_prompt}
        ]
        
        try:
            # We'll use the agent's client directly for a simpler request
            console.print("[dim]Thinking...[/]")
            response = agent.client.chat.completions.create(
                model=config.model_name,
                messages=temp_memory.get_messages(),
                temperature=0.7,
                max_tokens=2000,
            )
            generated_prompt = response.choices[0].message.content.strip()
            
            # Remove markdown code blocks if the model ignored instructions
            if generated_prompt.startswith("```") and generated_prompt.endswith("```"):
                lines = generated_prompt.split("\n")
                if len(lines) > 2:
                    generated_prompt = "\n".join(lines[1:-1])
            
            console.print(Panel(generated_prompt, title="Generated System Prompt", border_style="cyan"))
            
            choice = console.input("[bold cyan]Do you want to accept this prompt? (y = accept, r = rewrite, e = edit):[/] ").strip().lower()
            if choice == 'y':
                # Update memory for the current session only, do not save to file
                memory.update_system_prompt(generated_prompt)
                console.print("[bold green]System prompt accepted and applied for this session![/]\n")
                break
            elif choice == 'r':
                console.print("[bold yellow]Rewriting...[/]\n")
                continue
            elif choice == 'e':
                import tempfile
                import subprocess
                
                # Create a temporary file
                fd, path = tempfile.mkstemp(suffix=".txt", text=True)
                with os.fdopen(fd, 'w', encoding='utf-8') as f:
                    f.write(generated_prompt)
                
                console.print("[bold yellow]Opening prompt in your default editor... Save and close the editor when done.[/]")
                
                # Open in notepad (Windows) or default editor
                editor = os.environ.get('EDITOR', 'notepad' if os.name == 'nt' else 'nano')
                subprocess.run([editor, path])
                
                # Read back the edited prompt
                with open(path, 'r', encoding='utf-8') as f:
                    edited_prompt = f.read().strip()
                
                # Clean up the temp file
                os.remove(path)
                
                console.print(Panel(edited_prompt, title="Edited System Prompt", border_style="green"))
                
                confirm = console.input("[bold cyan]Use this edited prompt? (y/n):[/] ").strip().lower()
                if confirm == 'y':
                    memory.update_system_prompt(edited_prompt)
                    console.print("[bold green]Edited system prompt accepted and applied for this session![/]\n")
                    break
                else:
                    console.print("[bold yellow]Edit discarded. Generating a new prompt...[/]\n")
                    continue
            else:
                console.print("[bold red]Invalid choice. Please type 'y', 'r', or 'e'.[/]\n")
                
        except Exception as e:
             console.print(f"[bold red]Error generating prompt: {e}[/]")
             console.print("[bold yellow]Falling back to original prompt.[/]")
             break

def main():
    if not config.openrouter_api_key:
        console.print("[bold red]Error:[/] OPENROUTER_API_KEY environment variable is not set.")
        console.print("Please set it before running this script: `set OPENROUTER_API_KEY=your_key` or `export OPENROUTER_API_KEY=your_key`.")
        sys.exit(1)

    memory = ConversationMemory()
    agent = AIAgent(memory)
    
    # Welcome message
    console.print(Panel("[bold green]Welcome to the OpenRouter AI Coding Agent![/]\nType 'help' for commands.", border_style="green"))
    console.print(f"[dim]Current Workspace:[/] {os.getcwd()}")
    console.print(f"[dim]Current Model:[/] {config.model_name}\n")

    setup_interactive_prompt(agent, memory)

    while True:
        try:
            # Get user input
            user_input = console.input("\n[bold cyan]You:[/] ").strip()
            
            if not user_input:
                continue
                
            # Handle commands
            lower_input = user_input.lower()
            if lower_input in ['exit', 'quit']:
                console.print("[bold green]Goodbye![/]")
                break
            elif lower_input in ['help', 'commands']:
                print_help()
                continue
            elif lower_input == 'clear':
                os.system('cls' if os.name == 'nt' else 'clear')
                continue
            elif lower_input == '/reset':
                memory.reset()
                console.print("[bold yellow]Conversation history reset.[/]")
                continue
            elif lower_input == '/save':
                result = memory.save_to_json()
                console.print(f"[bold green]{result}[/]")
                continue
            elif user_input.startswith('/model '):
                new_model = user_input.split(' ', 1)[1].strip()
                if new_model:
                    config.update_model(new_model)
                    console.print(f"[bold green]Model updated to:[/] {new_model}")
                else:
                    console.print("[bold red]Please specify a model name.[/]")
                continue

            # Process AI response
            console.print("\n[bold magenta]Assistant:[/]")
            
            # Using Timer to track how long the response takes
            with Timer() as t:
                try:
                    for token in agent.chat_stream(user_input):
                        # Print token immediately without newline, flush to ensure it displays
                        print(token, end="", flush=True)
                except KeyboardInterrupt:
                    print("\n[bold yellow]Response interrupted by user.[/]")
            
            print() # Print newline after the stream is done
            console.print(f"\n[dim]Time taken: {format_execution_time(t.duration)}[/]")
            
        except KeyboardInterrupt:
            # Handle Ctrl+C from the input prompt gracefully
            console.print("\n[bold yellow]Type 'exit' to quit or press Ctrl+C again to force quit.[/]")
        except Exception as e:
            console.print(f"\n[bold red]An unexpected error occurred: {str(e)}[/]")

if __name__ == "__main__":
    main()
