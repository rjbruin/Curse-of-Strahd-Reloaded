import argparse
from openrouter import call_openrouter

MODEL = "google/gemma-3-27b-it:free"
PROMPT_TEMPLATE = """
You are a translater that converts English text to Dutch.
The text to translate is from a D&D fifth edition module, given in Markdown files used in Obsidian.
Please retain all game-specific terminology and proper nouns in their original English form, 
as well as using the Dutchified version of "casting", e.g. "ik cast", "zij casten", etc.
Retain any Markdown syntax in the translated text.
Respond only with the translated text, without any additional commentary.
Translate the following text: {text}
"""

api_key = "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"

def translate_dnd(text: str, model: str = MODEL) -> str:
    formatted_prompt = PROMPT_TEMPLATE.format(text=text)
    
    response = call_openrouter(
        prompt=formatted_prompt,
        model=model,
        api_key=api_key,
    )

    if response is None:
        raise ValueError("Translation failed or returned no response.")
    
    return response

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Translate D&D text from English to Dutch.")
    parser.add_argument("file", type=str, help="The file containing English text to translate.")
    parser.add_argument("--model", type=str, default=MODEL, help="The model to use for translation.")
    parser.add_argument("--out", type=str, help="File to save the translated text.")
    args = parser.parse_args()

    with open(args.file, "r", encoding="utf-8") as f:
        text = f.read()
    
    translated_text = translate_dnd(text, model=args.model)
    print(translated_text)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(translated_text)    
        print(f"\nTranslated text saved to {args.out}")
    