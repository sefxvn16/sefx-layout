"""Per-profile data for the sefx-layout checks: folders to skip, folders allowed
to hold many files, binary asset extensions that belong in Git LFS, and
patterns that suggest a display string written straight into code."""

from __future__ import annotations

import re

IMAGE = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".psd", ".kra", ".aseprite", ".exr", ".hdr", ".tga", ".bmp"}
AUDIO = {".wav", ".ogg", ".mp3", ".flac", ".aiff"}
VIDEO = {".mp4", ".webm", ".mov", ".avi"}
FONT = {".ttf", ".otf", ".woff", ".woff2"}
MODEL = {".fbx", ".glb", ".gltf", ".blend", ".obj", ".dae", ".uasset", ".umap"}
DATA = {".parquet", ".h5", ".hdf5", ".pt", ".pth", ".ckpt", ".onnx", ".pkl", ".joblib",
        ".npy", ".npz", ".feather", ".arrow", ".safetensors"}
ARCHIVE = {".zip", ".7z", ".tar", ".gz", ".rar"}

# A quoted value that reads like natural language: a capitalised word ("Play")
# or two words with a space ("Start game"). Keys such as "menu.start" or
# "MENU_START" do not match.
NAT = r"(?:[A-Z][a-z]+\b[^\"\n]*|[^\"\n]*?[A-Za-z]{2,} [A-Za-z]{2,}[^\"\n]*)"
GODOT_PROP = r"\b(?:text|tooltip_text|placeholder_text|title|dialog_text)\s*=\s*\"(" + NAT + r")\""
JSX_TEXT = r">\s*([A-Z][a-z][^<>{}\n]*)<"
UI_ATTR = r"\b(?:title|placeholder|alt|aria-label|label)=[\"']([A-Z][^\"'\n]*)[\"']"
CALL_TEXT = r"\b(?:Text|setText|setTitle)\(\s*[\"']([A-Z][a-z][^\"'\n]*)[\"']"
UNITY_TEXT = r"\.text\s*=\s*\"(" + NAT + r")\""

PROFILES: dict[str, dict] = {
    "game": {
        "skip": {".godot", ".import", "Library", "Temp", "Logs", "obj", "UserSettings",
                 "Binaries", "Intermediate", "Saved", "DerivedDataCache", ".vs"},
        "exempt": {"assets", "art", "audio", "sfx", "music", "sprites", "textures", "models",
                   "fonts", "scenes", "levels", "maps", "materials", "animations", "data",
                   "content", "prefabs", "shaders", "icons", "images"},
        "binary": IMAGE | AUDIO | VIDEO | FONT | MODEL | ARCHIVE,
        "ui": [
            ({".gd"}, GODOT_PROP),
            ({".tscn", ".tres"}, r"^\s*(?:text|tooltip_text|placeholder_text|title)\s*=\s*\"(" + NAT + r")\""),
            ({".cs"}, UNITY_TEXT),
            ({".js", ".ts", ".jsx", ".tsx"}, JSX_TEXT),
        ],
    },
    "web-app": {
        "skip": {".next", ".nuxt", ".svelte-kit", "coverage", "out", ".expo", ".gradle", "Pods",
                 "DerivedData", ".dart_tool", ".turbo", ".vercel", ".angular"},
        "exempt": {"public", "assets", "images", "icons", "fonts", "static", "res", "drawable",
                   "mipmap", "routes", "pages", "app", "components"},
        "binary": IMAGE | AUDIO | VIDEO | FONT | ARCHIVE,
        "ui": [
            ({".jsx", ".tsx", ".vue", ".svelte", ".html", ".astro"}, JSX_TEXT),
            ({".jsx", ".tsx", ".vue", ".svelte", ".html", ".astro"}, UI_ATTR),
            ({".kt", ".java", ".dart"}, CALL_TEXT),
        ],
    },
    "backend-cli": {
        "skip": {".pytest_cache", ".mypy_cache", ".tox", ".ruff_cache", ".gradle"},
        "exempt": {"migrations", "testdata", "fixtures", "schemas"},
        "binary": ARCHIVE,
        "ui": [],
    },
    "data-ml": {
        "skip": {".ipynb_checkpoints", "mlruns", "wandb", "lightning_logs"},
        "exempt": {"data", "raw", "processed", "interim", "external", "models", "notebooks",
                   "figures", "reports"},
        "binary": DATA | IMAGE | ARCHIVE,
        "ui": [],
    },
}

UI_PATTERNS = {name: [(exts, re.compile(rx, re.M)) for exts, rx in p["ui"]] for name, p in PROFILES.items()}


def names() -> list[str]:
    return sorted(PROFILES)


def union(profile_names: set[str], key: str) -> set[str]:
    out: set[str] = set()
    for n in profile_names:
        out |= PROFILES.get(n, {}).get(key, set())
    return out
