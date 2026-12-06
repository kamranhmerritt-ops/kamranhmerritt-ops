"""Refresh public GitHub profile counts, without reading private repositories."""
from datetime import datetime, timezone
from html import escape
import json
from pathlib import Path
from urllib.request import Request, urlopen
import os

ROOT = Path(__file__).resolve().parents[1]
USER = 'kamranhmerritt-ops'


def render(values, stamp):
    labels = ['PUBLIC REPOSITORIES', 'FOLLOWERS', 'FOLLOWING']
    blocks = []
    for i, (label, value) in enumerate(zip(labels, values)):
        x = 36 + i*326
        blocks.append(f'<text x="{x}" y="48" class="label">{label}</text><text x="{x}" y="92" class="value">{escape(str(value))}</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 135" width="1000" height="135" role="img" aria-label="Public GitHub activity">
<rect x="1" y="1" width="998" height="133" rx="14" fill="#141b24" stroke="#46515e"/>
<style>text{{font-family:ui-monospace,Consolas,monospace}}.label{{font-size:12px;letter-spacing:1.8px;fill:#a7afba}}.value{{font-size:36px;font-weight:700;fill:#f2a166}}.footer{{font-size:11px;fill:#a7afba}}</style>
<path d="M331 27V102M657 27V102" stroke="#34404b"/>
{''.join(blocks)}
<text x="964" y="120" text-anchor="end" class="footer">{escape(stamp)}</text>
</svg>'''


def main():
    headers = {'Accept':'application/vnd.github+json','User-Agent':'kamran-profile-activity'}
    token = os.environ.get('GITHUB_TOKEN')
    if token:
        headers['Authorization'] = f'Bearer {token}'
    with urlopen(Request(f'https://api.github.com/users/{USER}', headers=headers), timeout=15) as response:
        data = json.load(response)
    values = [data[key] for key in ('public_repos', 'followers', 'following')]
    if not all(type(value) is int and value >= 0 for value in values):
        raise ValueError('Invalid public counts')
    stamp = datetime.now(timezone.utc).strftime('REFRESHED %Y-%m-%d UTC')
    (ROOT/'assets/activity.svg').write_text(render(values, stamp), encoding='utf-8')

if __name__ == '__main__':
    main()
