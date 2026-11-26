
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()


def load_llm():

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY not found in .env file")

    llm = ChatGroq(
        model="qwen/qwen3.8-27b",
        temperature=0.2,
        api_key=api_key
    )

    return llm


if __name__ == "__main__":

    llm = load_llm()

    response = llm.invoke(
        "Explain why strong passwords are important."
    )

    print("\nGroq LLM Response:\n")
    print(response.content)
