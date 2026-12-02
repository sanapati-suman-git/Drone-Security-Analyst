
import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver

from agent.tools import security_tools
from agent.prompts import SECURITY_ANALYST_PROMPT


# Load environment variables
load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
model_name = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)

if not api_key:
    raise ValueError("GOOGLE_API_KEY is missing in .env")


# Initialize the LLM
llm = ChatGoogleGenerativeAI(
    model=model_name,
    google_api_key=api_key
)


# Create conversation memory
memory = InMemorySaver()


# Create the agent with tools and memory
analyst_agent = create_agent(
    model=llm,
    tools=security_tools,
    system_prompt=SECURITY_ANALYST_PROMPT,
    checkpointer=memory
)


# Ask questions while maintaining conversation context
def ask_security_agent(
    question: str,
    thread_id: str = "security-session-1"
) -> str:

    response = analyst_agent.invoke(
        {
            "messages": [
                {"role": "user", "content": question}
            ]
        },
        config={
            "configurable": {
                "thread_id": thread_id
            }
        }
    )

    # Extract the final response
    content = response["messages"][-1].content

    if isinstance(content, list):
        return "\n".join(
            block["text"]
            for block in content
            if isinstance(block, dict) and block.get("type") == "text"
        )

    return content


# Test conversation memory

if __name__ == "__main__":
    session = "video-timeline-test-001"

    questions = [
        "Give me a chronological timeline of the entire video.",
        "What was observed between 8 and 18 seconds?",
        "At which timestamp was a van first observed?"
    ]

    for question in questions:
        print("\nUser:", question)
        answer = ask_security_agent(question, thread_id=session)
        print("\nDrone Security Analyst:", answer)