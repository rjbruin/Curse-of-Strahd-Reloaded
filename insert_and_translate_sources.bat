conda activate curseofstrahd
python .\tools\insert_source_from_annotations.py --epub_path '.\Curse of Strahd.epub' ".\nl\Act I - Into the Mists"
python .\tools\translate_all.py ".\nl\Act I - Into the Mists" --only_marked --model gemma-free