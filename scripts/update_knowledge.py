#!/usr/bin/env python3
import argparse
import json
import pathlib
import re
import shutil
from typing import Optional, Tuple

ROOT = pathlib.Path(__file__).resolve().parent.parent
CHATBOT_DIR = ROOT / "cncf_chatbot"
APP_FILE = CHATBOT_DIR / "app.py"
DATA_PATTERN = re.compile(r"cncf_knowledge_(\d{4})_(\d{2})\.json$")
REQUIRED_KEYS = {
    "version",
    "general_overview",
    "repository_overview",
    "key_events",
    "internships_and_mentorships",
    "ways_to_connect",
    "labs",
    "recommended_projects",
    "contribution_guides",
    "good_first_issue_strategy",
    "faqs",
}


def parse_version(name: str) -> Optional[Tuple[int, int]]:
    match = DATA_PATTERN.search(name)
    if not match:
        return None
    return int(match.group(1)), int(match.group(2))


def find_latest_file() -> pathlib.Path:
    candidates = []
    for path in CHATBOT_DIR.glob("cncf_knowledge_*.json"):
        version = parse_version(path.name)
        if version:
            candidates.append((version, path))
    if not candidates:
        raise FileNotFoundError("No cncf_knowledge_YYYY_MM.json files found.")
    candidates.sort(key=lambda item: item[0])
    return candidates[-1][1]


def validate_schema(data: dict) -> None:
    missing = REQUIRED_KEYS - set(data.keys())
    if missing:
        raise ValueError(f"Knowledge file missing keys: {sorted(missing)}")


def update_app_path(new_file: pathlib.Path) -> None:
    content = APP_FILE.read_text(encoding="utf-8")
    updated = re.sub(
        r'KNOWLEDGE_FILE = BASE_DIR / "cncf_chatbot" / "cncf_knowledge_\d{4}_\d{2}\.json"',
        f'KNOWLEDGE_FILE = BASE_DIR / "cncf_chatbot" / "{new_file.name}"',
        content,
    )
    if content == updated:
        raise ValueError("Failed to update KNOWLEDGE_FILE in cncf_chatbot/app.py.")
    APP_FILE.write_text(updated, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare a new CNCF knowledge file for monthly updates.")
    parser.add_argument("version", help="Target version in YYYY_MM format.")
    parser.add_argument("--source", help="Source JSON file to copy from.")
    parser.add_argument("--no-update-app", action="store_true", help="Do not update cncf_chatbot/app.py.")
    parser.add_argument("--no-update-version", action="store_true", help="Do not update the JSON version field.")
    args = parser.parse_args()

    if not re.fullmatch(r"\d{4}_\d{2}", args.version):
        raise ValueError("Version must be in YYYY_MM format.")

    source = pathlib.Path(args.source) if args.source else find_latest_file()
    target = CHATBOT_DIR / f"cncf_knowledge_{args.version}.json"

    data = json.loads(source.read_text(encoding="utf-8"))
    validate_schema(data)

    if not args.no_update_version:
        data["version"] = args.version

    target.write_text(json.dumps(data, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")

    if not args.no_update_app:
        update_app_path(target)

    print(f"Created {target}")
    if not args.no_update_app:
        print(f"Updated {APP_FILE}")


if __name__ == "__main__":
    main()
