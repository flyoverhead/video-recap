import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OLD = re.compile(r'video-summary|video_summary|VIDEO_SUMMARY', re.I)
COMPAT = {
    'tests/conftest.py',
    'tests/test_common.py',
    'tests/test_naming.py',
}
COMPAT_LINES = {'video-recap/scripts/common.py': ("os.environ.get(f'VIDEO_SUMMARY_{name}')", 'pre-0.3.0 VIDEO_SUMMARY_')}
MIGRATION = re.compile(r'^## Migrating from video-summary$.*?(?=^## |\Z)', re.M | re.S)


def tracked():
    out = subprocess.run(['git', 'ls-files', '-z', '--cached', '--others', '--exclude-standard'],
                         cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return [path for path in out.split('\0') if path and (ROOT / path).is_file()]


def scanned_text(path):
    text = (ROOT / path).read_text(encoding='utf-8', errors='ignore')
    if path == 'README.md':
        return MIGRATION.sub('', text)
    if path == '.claude-plugin/marketplace.json':
        data = json.loads(text)
        data.pop('renames', None)
        return json.dumps(data)
    return text


def test_old_name_only_in_history_and_compatibility_code():
    leftovers = []
    for path in tracked():
        if path.startswith('docs/changes/') or path.endswith('CHANGELOG.md') or path in COMPAT:
            continue
        allowed = COMPAT_LINES.get(path, ())
        for number, line in enumerate(scanned_text(path).splitlines(), 1):
            if OLD.search(line) and not any(marker in line for marker in allowed):
                leftovers.append(f'{path}:{number}: {line.strip()[:100]}')
    assert leftovers == []


def test_readme_documents_the_migration():
    assert MIGRATION.search((ROOT / 'README.md').read_text())
