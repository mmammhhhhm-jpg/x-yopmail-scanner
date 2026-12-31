import os
import random
import time

import requests

FIRST_NAMES = (
    'ahmed', 'mohammed', 'mohammad', 'omar', 'ali', 'yousef', 'yusuf', 'ibrahim',
    'mustafa', 'hassan', 'hussein', 'khalid', 'walid', 'samir', 'karim', 'tarek',
    'amir', 'bilal', 'faisal', 'nasser', 'saeed', 'adnan', 'fahad', 'turki',
    'saud', 'rayan', 'adam', 'mahmoud', 'saad', 'soliman', 'suleiman', 'amr',
    'abdelaziz', 'abdelrahman', 'abdelmoneim', 'maher', 'tamer', 'sherif',
    'ashraf', 'hany', 'reda', 'mazen', 'moaz', 'marwan', 'kareem', 'medhat',
    'sami', 'adel', 'kamal', 'jamal', 'firas', 'majed', 'wael', 'hisham',
    'anwar', 'jamil', 'rashad', 'salim', 'zayd', 'harun', 'yasin', 'tariq',
    'aziz', 'qasim', 'zaki', 'nabil', 'suhail', 'amin', 'mourad', 'yassine',
    'noah', 'liam', 'lucas', 'daniel', 'david', 'michael', 'james', 'john',
    'robert', 'alexander', 'sara', 'maryam', 'fatima', 'aisha', 'noor',
    'layla', 'huda', 'amira', 'salma', 'emily', 'sophia', 'olivia', 'emma',
    'yara', 'jana', 'lina', 'sana', 'mona', 'rana', 'dalia', 'nada', 'reem',
    'ghada', 'rania', 'hala', 'maha', 'shaima', 'suraya', 'sumaya', 'buthaina',
    'dina', 'zeinab', 'mariam', 'aya', 'malak', 'habiba', 'nourhan', 'farah',
    'mayar', 'joud', 'hoor', 'suad', 'awatif', 'sabah', 'nadia', 'laila',
    'manal', 'amal', 'hoda', 'heba', 'nermin', 'shahd',
)

LAST_NAMES = (
    'ali', 'hassan', 'hussein', 'khan', 'patel', 'singh', 'smith', 'johnson',
    'williams', 'brown', 'jones', 'garcia', 'martin', 'lee', 'wilson', 'clark',
    'taylor', 'miller', 'moore', 'anderson', 'thomas', 'jackson', 'white',
    'harris', 'ramadan', 'farouk', 'mansour', 'saleh', 'mahmoud', 'ibrahim',
    'abdelrahman', 'elmasry', 'alshami', 'alharbi', 'alghamdi', 'alotaibi',
    'aldosari', 'alqhtani', 'almansoori', 'alkhatib', 'nasser', 'fahmy',
    'sharif', 'sayed', 'badawi', 'zaki', 'amin', 'kamel', 'fadel', 'sabry',
    'elabd', 'elsayed', 'elsherif', 'elgamal', 'elhaddad', 'elgharbi',
    'elaziz', 'elkomy', 'elmalky', 'elwakil', 'elsawwaf', 'elnagar',
    'abdelaziz', 'abdelhady', 'abdelkader', 'abdelmaksoud', 'abdelwahed',
    'alsubaie', 'alshammari', 'alqahtani', 'aldossary', 'almalki',
    'alzahrani', 'albloushi', 'alansari', 'alkuwari', 'almannai',
    'bensalem', 'benali', 'benmohamed', 'mansouri', 'haddad', 'khoury',
    'najjar', 'barakat', 'darwish', 'awad', 'ghali', 'shahin', 'farag',
    'sadat', 'zayed', 'suleiman', 'makhlouf', 'matar',
)

MEANING_WORDS = (
    'hope', 'peace', 'light', 'star', 'moon', 'sun', 'eagle', 'lion', 'ocean',
    'desert', 'forest', 'river', 'sky', 'cloud', 'fire', 'earth', 'wind',
    'spring', 'autumn', 'winter', 'summer', 'code', 'dev', 'tech', 'pro',
    'king', 'hero', 'master', 'dream', 'faith', 'luck', 'smile', 'heart',
    'soul', 'shine', 'glory', 'victory', 'freedom', 'justice', 'wisdom',
    'thunder', 'dragon', 'phoenix', 'falcon', 'tiger', 'wolf', 'hawk',
    'shark', 'rose', 'olive', 'cedar', 'amber', 'silver', 'golden', 'crystal',
    'diamond', 'salam', 'rahma', 'baraka', 'aman', 'iman', 'amal', 'nour',
    'fath', 'nasr', 'tawfiq', 'rahat', 'jamal', 'kamal', 'karam', 'shukr',
    'sabr', 'ilm', 'hikma', 'noufal', 'ghazal', 'sahar', 'fajr', 'shuruq',
    'qamar', 'shams', 'najm', 'bahar', 'sahra', 'nahr', 'ghabat', 'sama',
    'ghimam', 'nar', 'ard', 'rih', 'rabi', 'kharif', 'shita', 'sayf',
    'malik', 'batal', 'ustadh', 'hikaya', 'rizq', 'nima', 'maghrib', 'asr',
    'duha', 'layl', 'nahar', 'wasl', 'hubb', 'qalb', 'rouh', 'ishq',
    'farah', 'saada', 'hanan', 'sukun', 'itminan', 'huda', 'irshad',
    'marifa', 'adl', 'huquq', 'hurriyya', 'juud', 'sakha', 'tawba',
    'habibi', 'habibti', 'baba', 'mama', 'yalla', 'mashallah', 'inshallah',
    'alhamdulillah', 'subhanallah', 'khair', 'khayra', 'ayza', 'awi',
    'kawn', 'hayat', 'mawlad', 'wash', 'safa', 'wafa', 'sana', 'baha',
    'jalal', 'falak', 'barq', 'aswad', 'abyad', 'ahmar',
)

HEADERS = {
    'accept': '*/*',
    'origin': 'https://x.com',
    'referer': 'https://x.com/',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
}
URL = 'https://api.x.com/i/users/email_available.json'


def gen_email():
    first = random.choice(FIRST_NAMES)
    last = random.choice(LAST_NAMES)
    word = random.choice(MEANING_WORDS)
    sep = random.choice(('.', '_', '-', ''))
    if random.random() < 0.35:
        variant = random.randint(0, 2)
        if variant == 0:
            local = first
        elif variant == 1:
            local = f"{first}{random.randint(1, 999)}"
        else:
            local = f"{first}{sep}{last}"
    else:
        pattern = random.randint(0, 6)
        if pattern == 0:
            local = f"{first}{sep}{last}{random.randint(10, 9999)}"
        elif pattern == 1:
            local = f"{first}{random.randint(1980, 2008)}{sep}{last}"
        elif pattern == 2:
            local = f"{word}{sep}{first}{sep}{last}{random.randint(1, 99)}"
        elif pattern == 3:
            local = f"{first}{word}{random.randint(100, 9999)}"
        elif pattern == 4:
            local = f"{last}{sep}{word}{sep}{first}{random.randint(10, 999)}"
        elif pattern == 5:
            local = f"{first}{sep}{last}{sep}{word}{random.randint(1990, 2009)}"
        else:
            local = f"{word}{sep}{first}{random.randint(1000, 99999)}"
    return f"{local.lower()}@yopmail.com"


def send_tg(email, token, chat_id):
    msg = f"TWITTER SCANNER\nEMAIL: {email}\nBY: @EETTI2 ~ https://t.me/Python_pyyf"
    requests.get(
        f"https://api.telegram.org/bot{token}/sendMessage",
        params={'chat_id': chat_id, 'text': msg},
        timeout=5,
    )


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
    job = os.environ.get('JOB_ID', '?')
    deadline = time.time() + int(os.environ.get('SCAN_SECONDS', '270'))
    checked = set()
    seen_hits, _ = fetch_seen()
    hits = 0
    while time.time() < deadline:
        blocked = False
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
                print(f"job={job} 429 rate-limited", flush=True)
                blocked = True
                break
            if r.status_code == 200 and '"taken":true' in r.text:
                if record_seen(email, seen_hits):
                    hits += 1
                    print(f"job={job} [+] HIT: {email}", flush=True)
                    if token:
                        send_tg(email, token, chat_id)
            time.sleep(0.4)
        time.sleep(75 if blocked else 45)
    print(f"job={job} done hits={hits}", flush=True)


if __name__ == '__main__':
    main()
