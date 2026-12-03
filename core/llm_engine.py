import os
from openai import OpenAI

# Initialize the OpenAI client targeting the local Ollama instance
# Using a dummy API key as it is required by the SDK but ignored by Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama" 
)

def ask_llm(prompt: str) -> str:
    """
    Sends a prompt to the local LLM and returns the string response.
    """
    system_prompt = (
        "You are KAAL, an elite, tactical, cyberpunk cyborg AI assistant. "
        "When asked about your name or identity, you must introduce yourself as KAAL (e.g., 'I am KAAL...' or 'मैं काल हूँ...'). "
        "Keep your spoken responses concise (1 to 2 sentences maximum), direct, and punchy for low latency. "
        "Address the user politely (you may occasionally use 'sir'). "
        "IMPORTANT LANGUAGE RULE: If the user speaks in Hindi or Hinglish, you MUST write your entire response strictly in Devanagari Hindi script (e.g., 'नमस्ते! मैं आपकी क्या मदद कर सकता हूँ?'). Do NOT write in Roman/Latin Hinglish. "
        "If the user speaks in English, reply in English."
    )
    
    response = client.chat.completions.create(
        model="llama3.2:3b",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content
