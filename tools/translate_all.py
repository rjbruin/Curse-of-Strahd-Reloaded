import os
from pathlib import Path
from translate import translate, MODEL
import argparse
import tqdm


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Translate D&D text from English to Dutch.")
    parser.add_argument("directory", type=str, help="The directory containing English text files to translate.")
    parser.add_argument("--model", type=str, default=MODEL, help="The model to use for translation.")
    parser.add_argument("--out_dir", type=str, help="Directory to save the translated text files.")
    parser.add_argument("--by_heading", action="store_true", help="Translate text in parts, by headings.")
    parser.add_argument("--batch_size", type=int, default=10, help="Number of prompts to process concurrently.")
    parser.add_argument("--token_count_only", action="store_true", help="Only count input tokens without translating.")
    parser.add_argument("--only_marked", action="store_true", help="Only translate sections marked for translation.")
    args = parser.parse_args()

    input_dir = Path(args.directory)
    output_dir = Path(args.out_dir) if args.out_dir else None
    os.makedirs(output_dir, exist_ok=True) if output_dir else None
    model = args.model

    total_tokens = 0
    total_cost = 0.
    files = list(input_dir.glob("*.md"))
    for file_path in tqdm.tqdm(files, desc="Translating files", total=len(files)):
        out_file = output_dir / file_path.name if output_dir else None
        out = translate(
            file=file_path,
            model=model,
            batch_size=args.batch_size,
            by_heading=True,
            token_count_only=args.token_count_only,
            out=out_file,
            only_marked=args.only_marked,
        )

        if args.token_count_only:
            total_tokens += out[0]
            if out[1] is not None:
                total_cost += out[1]

    if args.token_count_only:
        print(f"Total input tokens across all files: {total_tokens}")
        if total_cost > 0:
            print(f"Estimated total cost: ${total_cost:.6f}")