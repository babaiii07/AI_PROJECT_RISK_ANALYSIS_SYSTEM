"""
LLM Initializer Module
Initializes and configures the Groq LLM for use across the system.
"""

from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


def get_llm(temperature: float = 0.1) -> ChatGroq:
    """
    Initialize and return a ChatGroq LLM instance.
    
    Args:
        temperature: Temperature setting for the LLM (default: 0.1 for deterministic output)
        
    Returns:
        ChatGroq: Configured Groq LLM instance
        
    Raises:
        ValueError: If GROQ_API_KEY is not set in environment variables
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError(
            "GROQ_API_KEY environment variable is not set. "
            "Please set it using: export GROQ_API_KEY='your-api-key'"
        )
    
    llm = ChatGroq(
        groq_api_key=api_key,
        model_name="openai/gpt-oss-120b",
        temperature=temperature
    )
    
    return llm

