import argparse
import zipfile
from xml.etree import ElementTree as ET
from html.parser import HTMLParser

def extract_passage_from_epub(epub_path, start_string, end_string):
    """
    Scan an EPUB file for a passage between start_string and end_string.
    
    Args:
        epub_path: Path to the EPUB file
        start_string: Beginning marker for the passage
        end_string: Ending marker for the passage
    
    Returns:
        The passage text between start_string and end_string, or None if not found
    """
    try:
        with zipfile.ZipFile(epub_path, 'r') as epub:
            # Get the content.opf file to find chapter files
            namespaces = {
                'opf': 'http://www.idpf.org/2007/opf',
                'container': 'urn:oasis:names:tc:opendocument:xmlns:container'
            }
            
            # Find all .xhtml or .html files
            text_content = ""
            for file_info in epub.filelist:
                if file_info.filename.endswith(('.xhtml', '.html', '.xml')):
                    try:
                        content = epub.read(file_info.filename).decode('utf-8')
                        text_content += content + "\n"
                    except:
                        continue
            
            # Find the passage
            start_idx = text_content.find(start_string)
            if start_idx == -1:
                return None
            
            end_idx = text_content.find(end_string, start_idx)
            if end_idx == -1:
                print(f"End string '{end_string}' not found after start string.")
                return None

            passage = text_content[start_idx:end_idx + len(end_string)]
            
            # Remove XML tags for cleaner output
            class MLStripper(HTMLParser):
                def __init__(self):
                    super().__init__()
                    self.reset()
                    self.fed = []
                def handle_data(self, d):
                    self.fed.append(d)
                def get_data(self):
                    return ''.join(self.fed)
            
            stripper = MLStripper()
            stripper.feed(passage)
            return stripper.get_data()
    
    except Exception as e:
        print(f"Error reading EPUB: {e}")
        return None

def extract_from_start_n_characters(epub_path, start_string, num_characters):
    """
    Extract a passage starting from start_string and extending for num_characters.
    
    Args:
        epub_path: Path to the EPUB file
        start_string: Beginning marker for the passage
        num_characters: Number of characters to extract after start_string

    Returns:
        The passage text starting from start_string for num_characters, or None if not found
    """
    try:
        with zipfile.ZipFile(epub_path, 'r') as epub:
            text_content = ""
            for file_info in epub.filelist:
                if file_info.filename.endswith(('.xhtml', '.html', '.xml')):
                    try:
                        content = epub.read(file_info.filename).decode('utf-8')
                        text_content += content + "\n"
                    except:
                        continue
            
            start_idx = text_content.find(start_string)
            if start_idx == -1:
                return None
            
            end_idx = start_idx + len(start_string) + num_characters
            passage = text_content[start_idx:end_idx]
            
            class MLStripper(HTMLParser):
                def __init__(self):
                    super().__init__()
                    self.reset()
                    self.fed = []
                def handle_data(self, d):
                    self.fed.append(d)
                def get_data(self):
                    return ''.join(self.fed)
            
            stripper = MLStripper()
            stripper.feed(passage)
            return stripper.get_data()
    
    except Exception as e:
        print(f"Error reading EPUB: {e}")
        return None

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extract passage from EPUB")
    parser.add_argument("epub_path", help="Path to the EPUB file")
    parser.add_argument("start_string", help="Start string of the passage")
    parser.add_argument("end_string", help="End string of the passage")
    args = parser.parse_args()

    epub_file = args.epub_path
    start = args.start_string
    end = args.end_string
    result = extract_passage_from_epub(epub_file, start, end)
    if result:
        print(result)
    else:
        print("Passage not found")