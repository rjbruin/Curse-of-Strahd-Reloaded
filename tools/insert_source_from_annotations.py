import re
import argparse
import os
from pathlib import Path
import tqdm

from insert_source import extract_passage_from_epub, extract_from_start_n_characters


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Find annotations for insert divs and replace with source from D&D module.")
    parser.add_argument("directory", type=str, help="The directory containing the Markdown files to scan.")
    parser.add_argument("--out_dir", type=str, help="Directory to save the converted text files.")
    parser.add_argument("--epub_path", type=str, required=True, help="Path to the EPUB file to extract passages from.")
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

            # Find all occurrences of this format: (description: group1|group2), using regex to capture the groups
            matches = re.findall(r'\(description:\s(.*)\|(.*)\)', text)
            for match in matches:
                print("Match found:", match)

                # Get full passage
                description_content = extract_passage_from_epub(args.epub_path, match[0], match[1])

                if not description_content:
                    print(f"Could not find passage for \"{match[0]}\" to \"{match[1]}\" in {args.epub_path}")

                    print(f"Possible match based on starting string:")
                    print(extract_from_start_n_characters(args.epub_path, match[0], 1000))
                    continue

                # Replace div with callout format
                callout_text = f'> [!example]+ **Module description**'
                callout_text += f'\n> <translate>{description_content.replace("\n", "\n> \n> ")}</translate>\n'

                text = text.replace(f'(description: {match[0]}|{match[1]})', callout_text)

            # Find all occurrences of this format: (text: group1|group2), using regex to capture the groups
            import re
            matches = re.findall(r'\(text:\s(.*)\|(.*)\)', text)
            for match in matches:
                print("Match found:", match)

                # Get full passage
                description_content = extract_passage_from_epub(args.epub_path, match[0], match[1])

                if not description_content:
                    print(f"Could not find passage for \"{match[0]}\" to \"{match[1]}\" in {args.epub_path}")

                    print(f"Possible match based on starting string:")
                    print(extract_from_start_n_characters(args.epub_path, match[0], 1000))
                    continue

                # Replace div with callout format
                callout_text = f'> [!quote]+ **Tekst (module)**'
                callout_text += f'\n> <translate>{description_content.replace("\n", "\n> \n> ")}</translate>\n'

                text = text.replace(f'(text: {match[0]}|{match[1]})', callout_text)

        if out_file:
            with open(out_file, "w", encoding="utf-8") as f:
                f.write(text)