#!/usr/bin/env python3
"""Put tree data (JSON) into the viewer page and write one self-contained HTML file.

Usage:
    python3 code-tree-explorer/scripts/build.py tree.json my-project-code-tree.html
    python3 code-tree-explorer/scripts/build.py tree.json out.html --viewer code-tree-explorer/assets/viewer.html
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_VIEWER = os.path.join(HERE, "..", "assets", "viewer.html")
MARKERS = re.compile(r"/\*CODETREE_DATA\*/.*?/\*END_CODETREE_DATA\*/", re.S)


def build(data_path, out_path, viewer_path=DEFAULT_VIEWER):
    with open(viewer_path, encoding="utf-8") as f:
        html = f.read()
    with open(data_path, encoding="utf-8") as f:
        data = json.load(f)
    text = json.dumps(data, ensure_ascii=False)
    # Make the JSON safe inside a <script> tag.
    text = text.replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    html, count = MARKERS.subn(lambda m: "/*CODETREE_DATA*/" + text + "/*END_CODETREE_DATA*/", html)
    if count != 1:
        sys.exit("viewer.html must contain the CODETREE_DATA markers exactly once")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Wrote {out_path} ({len(data.get('nodes', {}))} nodes)")


if __name__ == "__main__":
    args = sys.argv[1:]
    viewer = DEFAULT_VIEWER
    if "--viewer" in args:
        i = args.index("--viewer")
        viewer = args[i + 1]
        del args[i:i + 2]
    if len(args) != 2:
        sys.exit(__doc__)
    build(args[0], args[1], viewer)
