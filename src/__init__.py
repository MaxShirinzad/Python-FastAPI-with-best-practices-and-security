import sys
from pathlib import Path

# اضافه کردن مسیر پدر به sys.path
current_dir = Path(__file__).parent
project_root = current_dir.parent
sys.path.append(str(project_root))