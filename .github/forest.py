"""Choose the local seasonal GIF using Beijing time and edit only its README path."""
from datetime import datetime, timezone, timedelta
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
BEIJING = timezone(timedelta(hours=8))
SEASONS = ('winter','spring','summer','autumn')
PHASES = ('dawn','day','dusk','night')

def select(now, season='auto', phase='auto'):
    local = now.astimezone(BEIJING)
    if season == 'auto':
        season = SEASONS[(local.month % 12)//3]
    if phase == 'auto':
        minutes = local.hour*60 + local.minute
        phase = ('dawn' if 330 <= minutes < 570 else
                 'day' if 570 <= minutes < 1050 else
                 'dusk' if 1050 <= minutes < 1170 else 'night')
    if phase == 'rain':
        return 'rain'
    if season not in SEASONS or phase not in PHASES:
        raise ValueError('Unknown season or phase')
    return season + '-' + phase

def switch(season='auto', phase='auto'):
    name = select(datetime.now(BEIJING),season,phase)
    if not (ROOT / 'assets' / (name + '.gif')).is_file():
        raise FileNotFoundError(name)
    path = ROOT / 'README.md'
    text = path.read_bytes()
    pattern = rb'(<!-- forest -->\r?\n<img src="assets/)[a-z-]+(?=\.gif")'
    updated, count = re.subn(pattern, lambda m:m[1]+name.encode('ascii'), text)
    if count != 1:
        raise RuntimeError('Expected one marked banner in README.md')
    if updated != text:
        path.write_bytes(updated)
    print(name, 'changed' if updated != text else 'unchanged')

if __name__ == '__main__':
    switch(*sys.argv[1:])
