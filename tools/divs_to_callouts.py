import argparse
import os
from pathlib import Path
import tqdm


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Translate D&D text from English to Dutch.")
    parser.add_argument("directory", type=str, help="The directory containing English text files to translate.")
    parser.add_argument("--out_dir", type=str, help="Directory to save the translated text files.")
    args = parser.parse_args()

    input_dir = Path(args.directory)
    output_dir = Path(args.out_dir) if args.out_dir else input_dir
    os.makedirs(output_dir, exist_ok=True) if output_dir else None

    total_tokens = 0
    total_cost = 0.
    files = list(input_dir.glob("*.md"))
    for file_path in tqdm.tqdm(files, desc="Converting files", total=len(files)):
        out_file = output_dir / file_path.name if output_dir else None
        
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()

            # Find all occurrences of <div class="description"> using regex
            import re
            matches = re.findall(r'<div class="?description"?>(.*?)</div>', text, re.DOTALL)
            for match in matches:
                description_content = match.strip()
                # Remove <p></p>
                description_content = re.sub(r'</?p>', '', description_content)

                # Replace div with callout format
                callout_text = f'> [!quote]+ **Tekst**'
                callout_text += f'\n> {description_content.replace("\n", "\n> \n> ")}\n'

                text = text.replace(f'<div class="description">{match}</div>', callout_text)
                text = text.replace(f'<div class=description>{match}</div>', callout_text)

        if out_file:
            with open(out_file, "w", encoding="utf-8") as f:
                f.write(text)