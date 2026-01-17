from typing import List, Optional
import asyncio
import aiohttp
import tqdm


async def call_openrouter_single(prompt: str, model: str, api_key: str, token_count_only: bool = False) -> Optional[str | int]:
    """
    Call the OpenRouter API to have an LLM respond to a single prompt.
    
    Args:
        prompt: The prompt to send to the LLM
        model: The model to use (e.g., "openai/gpt-4", "anthropic/claude-3-opus")
        api_key: The OpenRouter API key
        token_count_only: If True, only return the number of input tokens (default: False)
        
    Returns:
        The LLM's response text, or the number of input tokens if token_count_only is True.
        Returns None if the request failed.
        
    Raises:
        aiohttp.ClientError: If the API request fails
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
    
    if token_count_only:
        payload["max_tokens"] = 1  # Minimize output tokens when counting
    
    async with aiohttp.ClientSession() as session:
        async with session.post(url, headers=headers, json=payload) as response:
            response.raise_for_status()
            result = await response.json()
            
            if token_count_only:
                # Return the number of input tokens from usage data
                return result.get("usage", {}).get("prompt_tokens", 0)
            else:
                return result["choices"][0]["message"]["content"]


async def call_openrouter_async(prompts: List[str], model: str, api_key: str, batch_size: int = 3, token_count_only: bool = False) -> List[Optional[str]]:
    """
    Call the OpenRouter API to have an LLM respond to multiple prompts concurrently,
    processing at most batch_size prompts at a time.
    
    Args:
        prompts: List of prompts to send to the LLM
        model: The model to use (e.g., "openai/gpt-4", "anthropic/claude-3-opus")
        api_key: The OpenRouter API key
        batch_size: Maximum number of prompts to process concurrently (default: 10)
        
    Returns:
        List of LLM responses, in the same order as the input prompts
        
    Raises:
        aiohttp.ClientError: If any API request fails
    """
    results = []
    
    for i in tqdm.tqdm(range(0, len(prompts), batch_size), desc="Processing batches"):
        batch = prompts[i:i + batch_size]
        tasks = [call_openrouter_single(prompt, model, api_key, token_count_only=token_count_only) for prompt in batch]
        batch_results = await asyncio.gather(*tasks)
        results.extend(batch_results)
    
    return results


def call_openrouter(prompts: List[str], model: str, api_key: str, batch_size: int = 10, token_count_only: bool = False) -> List[Optional[str]]:
    """
    Synchronous wrapper for the asynchronous call_openrouter_async function.
    
    Args:
        prompts: List of prompts to send to the LLM
        model: The model to use
        api_key: The OpenRouter API key
        batch_size: Maximum number of prompts to process concurrently (default: 10)
        
    Returns:
        List of LLM responses
    """
    return asyncio.run(call_openrouter_async(prompts, model, api_key, batch_size, token_count_only=token_count_only))