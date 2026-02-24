import zipfile
import os
import shutil
from pathlib import Path

class Extractor:
    def __init__(self, temp_dir="temp_extract"):
        self.temp_dir = Path(temp_dir)
        self.relevant_extensions = {".java", ".kt", ".xml", ".gradle", ".pro", ".properties"}

    def extract_zip(self, zip_path):
        """Extracts the ZIP file to a temporary directory."""
        extract_to = self.temp_dir / Path(zip_path).stem
        if extract_to.exists():
            shutil.rmtree(extract_to)
        
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_to)
        
        return extract_to

    def get_relevant_files(self, directory):
        """Returns a list of relevant Android source files."""
        relevant_files = []
        for root, _, files in os.walk(directory):
            for file in files:
                if any(file.endswith(ext) for ext in self.relevant_extensions):
                    relevant_files.append(Path(root) / file)
        return relevant_files

    def cleanup(self):
        """Removes the temporary extraction directory."""
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)

if __name__ == "__main__":
    # Quick test
    import sys
    if len(sys.argv) > 1:
        ext = Extractor()
        path = ext.extract_zip(sys.argv[1])
        print(f"Extracted to: {path}")
        files = ext.get_relevant_files(path)
        print(f"Found {len(files)} relevant files.")
