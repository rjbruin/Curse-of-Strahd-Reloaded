import requests
from typing import Optional


def call_openrouter(prompt: str, model: str, api_key: str) -> Optional[str]:
    """
    Call the OpenRouter API to have an LLM respond to a prompt.
    
    Args:
        prompt: The prompt to send to the LLM
        model: The model to use (e.g., "openai/gpt-4", "anthropic/claude-3-opus")
        api_key: The OpenRouter API key
        
    Returns:
        The LLM's response text, or None if the request failed
        
    Raises:
        requests.exceptions.RequestException: If the API request fails
    """
    url = "https://openrouter.ai/api/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ]
    }
    
    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()  # Raise an exception for bad status codes
    
    result = response.json()
    return result["choices"][0]["message"]["content"]
