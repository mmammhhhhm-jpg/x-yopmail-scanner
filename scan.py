import json
import os
import random
import re
import time
from pathlib import Path

import requests

HEADERS = {
    'accept': '*/*',
    'origin': 'https://x.com',
    'referer': 'https://x.com/',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
}
URL = 'https://api.x.com/i/users/email_available.json'


def gen_email():
    chars = 'qwertyuiopasdfghjklzxcvbnm0123456789'
    return ''.join(random.choice(chars) for _ in range(random.choice([3, 4]))) + '@yopmail.com' 


def load_config():
    cfg = {'channel': '', 'mode': 'private'}
    try:
        loaded = json.loads(Path(__file__).with_name('config.json').read_text(encoding='utf-8'))
        if isinstance(loaded, dict):
            cfg['channel'] = str(loaded.get('channel', '')).strip()
            if loaded.get('mode') in ('private', 'channel', 'both'):
                cfg['mode'] = loaded['mode']
    except (OSError, ValueError):
        pass
    return cfg


def inbox_summary(email):
    login = email.split('@')[0]
    try:
        r = requests.get(f'https://r.jina.ai/https://yopmail.com/en/?{login}', headers={'x-no-cache': 'true'}, timeout=10)
        if r.status_code != 200:
            return []
        text = r.text
        if 'Markdown Content:' in text:
            text = text.split('Markdown Content:', 1)[1]
        if 'New message Refresh' in text:
            text = text.split('New message Refresh', 1)[1]
        if 'Previous page' in text:
            text = text.split('Previous page', 1)[0]
        counts = {}
        for line in text.splitlines():
            m = re.match(r'^\s*\d{1,2}:\d{2}\s+(.+)$', line)
            if m:
                name = m.group(1).replace('**', '').strip()
                counts[name] = counts.get(name, 0) + 1
        return list(counts.items())
    except requests.RequestException:
        return []


def send_tg(email, token, chat_id, cfg=None):
    cfg = cfg or load_config()
    text = f"New X account hint\nEmail : `{email}`\n\nCopy: `{email}`"
    summary = inbox_summary(email)
    if summary:
        text += '\n' + '\n'.join(f'{name} — {count}' for name, count in summary)
    keyboard = {'inline_keyboard': [[
        {'text': '➕ إضافة قناة', 'url': 'https://t.me/HintsXBot', 'style': 'success'},
    ]]}
    targets = []
    if cfg['mode'] in ('private', 'both'):
        targets.append(str(chat_id))
    if cfg['mode'] in ('channel', 'both') and cfg['channel']:
        targets.append(cfg['channel'])
    owner = str(chat_id)
    for target in dict.fromkeys(targets):
        payload = {'chat_id': target, 'text': text, 'parse_mode': 'Markdown'}
        if str(target) == owner:
            payload['reply_markup'] = keyboard
        try:
            requests.post(
                f'https://api.telegram.org/bot{token}/sendMessage',
                json=payload,
                timeout=5,
            )
        except requests.RequestException:
            pass


def seen_url():
    repo = os.environ.get('GITHUB_REPOSITORY', '')
    return f"https://api.github.com/repos/{repo}/contents/seen.txt"


def gh_headers():
    return {
        'Authorization': f"Bearer {os.environ.get('GITHUB_TOKEN', '')}",
        'Accept': 'application/vnd.github+json',
    }


def fetch_seen():
    try:
        r = requests.get(seen_url(), headers=gh_headers(), timeout=8)
        if r.status_code == 200:
            import base64
            data = r.json()
            text = base64.b64decode(data['content']).decode('utf-8', 'ignore')
            return set(line.strip() for line in text.splitlines() if line.strip()), data['sha']
    except (requests.RequestException, KeyError, ValueError):
        pass
    return set(), None


def record_seen(email, known):
    import base64
    for attempt in range(5):
        try:
            current, sha = fetch_seen()
            if email in current:
                return True
            lines = sorted(current | {email})
            payload = {
                'message': f"seen: {email}",
                'content': base64.b64encode(('\n'.join(lines) + '\n').encode()).decode(),
            }
            if sha:
                payload['sha'] = sha
            r = requests.put(seen_url(), headers=gh_headers(), json=payload, timeout=10)
            if r.status_code in (200, 201):
                known.add(email)
                return True
        except (requests.RequestException, KeyError, ValueError):
            pass
        time.sleep(0.4 * (attempt + 1))
    return False


def main():
    token = os.environ.get('TG_TOKEN', '')
    chat_id = os.environ.get('TG_CHAT_ID', '601287447')
    cfg = load_config()
    job = os.environ.get('JOB_ID', '?')
    deadline = time.time() + int(os.environ.get('SCAN_SECONDS', '270'))
    checked = set()
    seen_hits, _ = fetch_seen()
    hits = 0
    blocked = False
    while time.time() < deadline and not blocked:
        for _ in range(8):
            email = gen_email()
            if email in checked or email in seen_hits:
                continue
            checked.add(email)
            try:
                r = requests.get(URL, params={'email': email}, headers=HEADERS, timeout=6)
            except requests.RequestException:
                continue
            if r.status_code == 429:
                blocked = True
                break
            if r.status_code == 200 and '"taken":true' in r.text:
                if record_seen(email, seen_hits):
                    hits += 1
                    if token:
                        send_tg(email, token, chat_id, cfg)
            time.sleep(0.4)


if __name__ == '__main__':
    main()
