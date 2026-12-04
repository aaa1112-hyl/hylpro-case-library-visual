"""Build the single maintained download edition."""
from pathlib import Path
import runpy

def main():
    runpy.run_path(str(Path(__file__).with_name("build_compact_downloads.py")), run_name="__main__")

if __name__ == "__main__":
    main()
