import os
import sys
import importlib.util
from flask import Flask

# Muat register_routes & run_server dari app.py di root proyek tanpa bentrok nama modul 'app'
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

_root_spec = importlib.util.spec_from_file_location(
    "root_yolo_app", os.path.join(ROOT_DIR, "app.py")
)
_root_module = importlib.util.module_from_spec(_root_spec)
_root_spec.loader.exec_module(_root_module)

app = Flask(__name__, static_folder=os.path.join(ROOT_DIR, "static"))
_root_module.register_routes(app, default_page="realtime")

if __name__ == "__main__":
    _root_module.run_server(app, "")
