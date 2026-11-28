#!/usr/bin/env python3
"""Pre-commit hook: log new/changed lately.md items to lately-archive.md.

Each run writes one section headed `## YYYY-MM-DD HH:MM` (Asia/Kolkata time), which the
RSS feed uses as the items' publish time. Older sections have a date only.
"""

import subprocess
import sys
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LATELY = ROOT / 'content/play/lately.md'
ARCHIVE = ROOT / 'content/play/lately-archive.md'
NOW = datetime.now(ZoneInfo('Asia/Kolkata'))
TODAY = NOW.strftime('%Y-%m-%d')
STAMP = NOW.strftime('%Y-%m-%d %H:%M')
REL_LATELY = 'content/play/lately.md'


def parse_items(text):
    items = {}
    for line in text.strip().split('\n'):
        s = line.strip()
        if s.startswith('- '):
            key, _, val = s[2:].partition(':')
            val = val.strip()
            if val:
                items[key.strip()] = val
    return items


def git(*args):
    return subprocess.check_output(['git', '-C', str(ROOT)] + list(args),
                                   stderr=subprocess.DEVNULL).decode()


def is_staged():
    result = subprocess.run(['git', '-C', str(ROOT), 'diff', '--cached', '--name-only'],
                            capture_output=True, text=True)
    return REL_LATELY in result.stdout.split('\n')


def main():
    if not is_staged():
        return 0

    try:
        staged = parse_items(git('show', f':{REL_LATELY}'))
    except subprocess.CalledProcessError:
        return 0

    try:
        head = parse_items(git('show', f'HEAD:{REL_LATELY}'))
    except subprocess.CalledProcessError:
        head = {}

    changed = {k: v for k, v in staged.items() if head.get(k) != v}
    if not changed:
        return 0

    archive_text = ARCHIVE.read_text() if ARCHIVE.exists() else ''
    new_lines = [f'- {k}: {v}' for k, v in changed.items()]

    # Skip items already logged today (any time), so re-runs don't duplicate them.
    logged_today = set()
    in_today = False
    for line in archive_text.split('\n'):
        if line.startswith('## '):
            in_today = line[3:].strip().startswith(TODAY)
        elif in_today and line.strip():
            logged_today.add(line.strip())
    new_lines = [l for l in new_lines if l not in logged_today]
    if not new_lines:
        return 0

    header = f'## {STAMP}'
    if header in archive_text:
        # Same minute: add to the existing section
        archive_text = archive_text.replace(header + '\n', header + '\n' + '\n'.join(new_lines) + '\n', 1)
    else:
        new_section = header + '\n' + '\n'.join(new_lines) + '\n'
        archive_text = new_section + '\n' + archive_text if archive_text else new_section

    ARCHIVE.write_text(archive_text)
    subprocess.run(['git', '-C', str(ROOT), 'add', str(ARCHIVE)])
    print(f'[archive_lately] logged {len(new_lines)} item(s) → lately-archive.md ({STAMP})')
    return 0


if __name__ == '__main__':
    sys.exit(main())
