from pathlib import Path
import runpy

root = Path(__file__).resolve().parents[1]
runpy.run_path(str(root / 'research/build_report.py'), run_name='__main__')
runpy.run_path(str(root / 'research/build_demo.py'), run_name='__main__')
