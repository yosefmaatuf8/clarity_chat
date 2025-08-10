from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServerStdio, MCPServerSSE
from pydantic_ai.models.openai import OpenAIModel
from pydantic_ai.providers.openai import OpenAIProvider
from typing import Dict, Any
import asyncio
import yaml
from dotenv import load_dotenv
import os
import sys

load_dotenv()
MCP_POSTGRES_SSE_URL = os.getenv("MCP_POSTGRES_SSE_URL", "http://localhost:8000/sse")

postgres_server = MCPServerSSE(url="http://52.1.151.21:8005/sse")

gpt_4o = OpenAIModel(model_name='gpt-4o-2024-08-06', provider=OpenAIProvider(api_key=os.getenv("OPENAI_API_KEY")))



class  ChatBot:
    def __init__(self, client_id: str = None, prompts_path: str = "prompts.yaml"):
        self.client_id = client_id
        self.prompts_path = prompts_path
        self.prompts = self.load_prompts()
        self.system_prompt = self.get_prompt("chatbot_tool",client_id=self.client_id)
        self.agent = Agent(
            model=gpt_4o,
            system_prompt=self.system_prompt,
            instrument=True,
            toolsets=[postgres_server],
        )

    def load_prompts(self) -> Dict[str, Any]:
        try:
            with open(self.prompts_path, "r", encoding="utf-8") as f:
                prompts_template: Dict[str, Any] = yaml.safe_load(f)
            return prompts_template

        except FileNotFoundError:
            raise FileNotFoundError(f"Prompts YAML file not found at: {self.prompts_path}")
        except yaml.YAMLError as e:
            raise ValueError(f"Error parsing YAML file '{self.prompts_path}': {e}")

    def get_prompt(self,name_prompt: str, **kwargs: str) -> str:
        try:
            prompt: str = str(self.prompts[name_prompt])
            # Format the prompt with provided kwargs (if any)
            formatted_prompt = prompt.format(**kwargs)
            return formatted_prompt
        except KeyError:
            raise KeyError(f"Prompt with ID '{name_prompt}' not found in '{self.prompts_path}'.")
        except AttributeError:
            raise TypeError(f"Content for prompt '{name_prompt}' is not a string and cannot be formatted.")
        except Exception as e:
            raise ValueError(f"Error formatting prompt '{name_prompt}': {e}. Check if all placeholders are provided.")

    # ---- main chat loop ----
    async def run(self, initial_query: str | None = None) -> None:
        """
        initial_query: If provided, ask this first; otherwise start with a default question.
        """
        try:
            async with self.agent:
                if initial_query:
                    res = await self.agent.run(initial_query.strip())
                else:
                    # Default starting question
                    res = await self.agent.run("hello")

                print("\n--- Answer ---")
                print(res.output)

                # Interactive follow-up loop with conversation memory
                while True:
                    try:
                        question = input("\n> ").strip()
                        if not question:
                            continue
                        res = await self.agent.run(question, message_history=res.new_messages())
                        print("\n--- Answer ---")
                        print(res.output)
                    except (EOFError, KeyboardInterrupt):
                        print("\n👋 bye")
                        break
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)

# -------- entrypoint --------
async def main():
    # You can change prompts_path or prompt_key if needed
    bot = ChatBot(client_id="CLIENT_ID", prompts_path="prompts.yaml")
    await bot.run(initial_query="מה הסטטוס של כל הפרויקטים הפעילים?")

if __name__ == "__main__":
    asyncio.run(main())
