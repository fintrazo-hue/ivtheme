#!/usr/bin/env python3
"""
Fix asset paths in all .html files so they correctly point to the project's `assets/` folder.
Usage: python tools\fix_asset_paths.py
"""
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
ASSETS_DIR = os.path.join(ROOT, 'assets')

if not os.path.isdir(ASSETS_DIR):
    print('Error: assets/ directory not found at expected location:', ASSETS_DIR)
    raise SystemExit(1)

html_files = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    # skip the assets folder itself
    if os.path.abspath(dirpath).startswith(os.path.abspath(ASSETS_DIR)):
        continue
    for f in filenames:
        if f.lower().endswith('.html'):
            html_files.append(os.path.join(dirpath, f))

pattern = re.compile(r'(?P<quote>["\'])(?P<path>(?:\.\./)*assets/)', flags=re.IGNORECASE)
# additional pattern for CSS url(...) without quotes: url(../../assets/...)
pattern_url = re.compile(r'url\(\s*(?P<quote>["\']?)(?P<path>(?:\.\./)*assets/)', flags=re.IGNORECASE)

changed_files = []
for html in html_files:
    with open(html, 'r', encoding='utf-8') as fh:
        text = fh.read()

    dirname = os.path.dirname(html)
    rel = os.path.relpath(ASSETS_DIR, start=dirname)
    # Normalize to forward slashes for HTML
    rel = rel.replace('\\', '/')
    if rel == '.':
        rel = ''
    else:
        # Ensure trailing slash
        if not rel.endswith('/'):
            rel = rel + '/'

    new_text, n = pattern.subn(lambda m: m.group('quote') + rel, text)
    # handle url(...) occurrences
    new_text, n2 = pattern_url.subn(lambda m: 'url(' + (m.group('quote') or '') + rel, new_text)
    n = n + n2
    if n > 0:
        with open(html, 'w', encoding='utf-8') as fh:
            fh.write(new_text)
        changed_files.append((html, n))

print('Processed %d HTML files, updated %d files.' % (len(html_files), len(changed_files)))
for p, n in changed_files:
    print('Updated', p, '(', n, 'replacements)')

# Quick check for remaining obvious wrong patterns
remaining = []
check_pattern = re.compile(r'(?:\.\./)+assets/', flags=re.IGNORECASE)
for html in html_files:
    with open(html, 'r', encoding='utf-8') as fh:
        if check_pattern.search(fh.read()):
            remaining.append(html)

if remaining:
    print('\nWarning: found remaining references to parent-folder asset paths in:')
    for p in remaining:
        print(' -', p)
else:
    print('\nNo remaining parent-folder asset patterns found.')
