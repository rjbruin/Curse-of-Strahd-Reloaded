import re
import argparse
from openrouter import call_openrouter
from typing import List, Union

MODELS = {
    "gemma-free": "google/gemma-3-27b-it:free",
    "gemma": "google/gemma-3-4b-it",
    "claude-haiku": "anthropic/claude-haiku-4.5",
    "claude-opus": "anthropic/claude-opus-4.5",
}
COST = {
    "anthropic/claude-opus-4.5": 0.000039333333333333,
}
MODEL = "gemma-free"


PROMPT_TEMPLATE = """
You are a translater that converts English text to Dutch.
The text to translate is from a D&D fifth edition module, given in Markdown files used in Obsidian.
Please retain all game-specific terminology and proper nouns in their original English form, 
as well as using the Dutchified version of "casting", e.g. "ik cast", "zij casten", etc.
Retain any Markdown syntax in the translated text, including Obsidian-specific syntax like internal links ([[link]]), tags (#tag), callouts ([!info]+) and metadata.
Respond only with the translated text, without any additional commentary.
Translate the following text: {text}
"""

api_key = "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"

def translate_dnd(texts: List[str], model: str = MODEL, batch_size: int = 3, token_count_only: bool = False) -> Union[str,int]:
    formatted_prompts = [PROMPT_TEMPLATE.format(text=text) for text in texts]
    
    responses = call_openrouter(
        prompts=formatted_prompts,
        model=model,
        api_key=api_key,
        batch_size=batch_size,
        token_count_only=token_count_only,
    )

    if responses is None:
        raise ValueError("Translation failed or returned no response.")
    
    if token_count_only:
        total_input_tokens = sum(responses)  # type: ignore
        if model in COST:
            total_cost = total_input_tokens * COST[model]
            return (total_input_tokens, total_cost)
        return (total_input_tokens, None)
    
    return responses

def translate(file, model, batch_size, by_heading, token_count_only, out, only_marked=False):
    model = MODELS.get(model, model)

    with open(file, "r", encoding="utf-8") as f:
        text = f.readlines()

    texts = []
    if only_marked:
        full_text = "".join(text)
        matches = re.findall(r'<translate>(.*?)</translate>', full_text, re.DOTALL)
        texts = [match.strip() for match in matches]
        queries = [f"<translate>{match}</translate>" for match in texts]

        print(full_text)
    elif by_heading:
        sections = []
        current_section = []
        for line in text:
            if line.startswith("#"):
                if current_section:
                    sections.append("".join(current_section))
                    current_section = []
            current_section.append(line)
        if current_section:
            sections.append("".join(current_section))
        texts = sections
    else:
        texts = ["".join(text)]
    
    translated_texts = translate_dnd(texts, model=model, batch_size=batch_size, token_count_only=token_count_only)

    if only_marked:
        for original, translated in zip(queries, translated_texts):
            full_text = full_text.replace(original, translated)
        with open(out, "w", encoding="utf-8") as f:
            f.write(full_text)
        print(f"\nTranslated text saved to {file}")

    if out and not token_count_only:
        with open(out, "w", encoding="utf-8") as f:
            f.writelines(translated_texts)
        print(f"\nTranslated text saved to {out}")
    
    if token_count_only:
        return translated_texts

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Translate D&D text from English to Dutch.")
    parser.add_argument("file", type=str, help="The file containing English text to translate.")
    parser.add_argument("--model", type=str, default=MODEL, help="The model to use for translation.")
    parser.add_argument("--out", type=str, help="File to save the translated text.")
    parser.add_argument("--by_heading", action="store_true", help="Translate text in parts, by headings.")
    parser.add_argument("--batch_size", type=int, default=3, help="Number of prompts to process concurrently.")
    parser.add_argument("--token_count_only", action="store_true", help="Only count input tokens without translating.")
    args = parser.parse_args()

    out = translate(args.file, args.model, args.batch_size, args.by_heading, args.token_count_only, args.out)

    if args.token_count_only:
        print(f"Total input tokens: {out}")
    
    