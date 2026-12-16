"""Select the seasonal banner in Beijing time. Keep the treasure in sync with the calendar."""
from datetime import date, datetime, timezone, timedelta
from hashlib import sha256
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
BEIJING = timezone(timedelta(hours=8))
SEASONS = ('winter', 'spring', 'summer', 'autumn')
# Title, message and accent in the seasonal treasure illustration.
TREASURES = {
    'spring': ('樱花信笺', '花瓣背面，是黑猫按下的一枚爪印。', 'ffb9ce'),
    'summer': ('萤火小灯', '瓶子里藏着夏夜的第一缕微光。', 'a7ed9f'),
    'autumn': ('枫叶书签', '黑猫把秋天夹进了你的飞行日志。', 'ffba6c'),
    'winter': ('初雪结晶', '第一片落在红围巾上的雪，留给你了。', '9ae5ff'),
}
FOX_PERCENT = 15
METEOR_PERCENT = 5
# First day of the first lunar month, from the Hong Kong Observatory tables.
# https://www.hko.gov.hk/en/gts/time/conversion.htm
NEW_YEAR = {
    2026: (2, 17), 2027: (2, 6), 2028: (1, 26), 2029: (2, 13),
    2030: (2, 3), 2031: (1, 23), 2032: (2, 11), 2033: (1, 31),
    2034: (2, 19), 2035: (2, 8), 2036: (1, 28), 2037: (2, 15),
    2038: (2, 4), 2039: (1, 24), 2040: (2, 12), 2041: (2, 1),
    2042: (1, 22), 2043: (2, 10), 2044: (1, 30), 2045: (2, 17),
    2046: (2, 6), 2047: (1, 26), 2048: (2, 14), 2049: (2, 2),
    2050: (1, 23),
}

SCENES = {
    'dawn': '黑猫在晨光中眺望小路',
    'wake': '黑猫在晨光中伸懒腰',
    'day': '黑猫坐在石头上，望着林间小路',
    'nap': '黑猫趴在石头上晒太阳、打盹',
    'guest': '小狐狸悄悄来到午睡的黑猫身旁',
    'dusk': '黑猫坐在晚霞下的灯笼旁',
    'play': '黑猫伸爪去扑晚霞中的蓝蝴蝶',
    'night': '黑猫在灯笼旁赏月',
    'meteor': '流星划过月夜，黑猫守在灯笼旁',
    'sleep': '黑猫蜷在灯笼旁睡着了',
    'rain': '下雨了，黑猫躲在一片大叶子下',
    'fest': '红灯笼高挂，黑猫在雪地里看春节烟花',
    'feed': '黑猫抱着小鱼干，头顶冒出爱心',
}


def lucky(day, event, percent):
    # A stable, independent daily draw for each event, including on workflow retries.
    key = f'{day.isoformat()}/{event}'.encode('ascii')
    return int.from_bytes(sha256(key).digest()[:8], 'big') % 100 < percent


def routine(local):
    minute = 60 * local.hour + local.minute
    day = local.date()
    if minute < 330 or minute >= 1380:  # 23:00–05:30
        return 'sleep'
    if minute < 570:  # until 09:30
        return 'wake'
    if 720 <= minute < 870:  # 12:00–14:30
        return 'guest' if lucky(day, 'fox', FOX_PERCENT) else 'nap'
    if minute < 1050:  # until 17:30
        return 'day'
    if minute < 1170:  # until 19:30
        return 'play'
    new_year = NEW_YEAR.get(day.year)
    if new_year and -1 <= (day - date(day.year, *new_year)).days <= 2:
        return 'fest'
    return 'meteor' if lucky(day, 'meteor', METEOR_PERCENT) else 'night'


def season_at(now):
    return SEASONS[(now.astimezone(BEIJING).month % 12) // 3]


def select(now, season='auto', phase='auto'):
    local = now.astimezone(BEIJING)
    if season == 'auto':
        season = season_at(local)
    if phase == 'auto':
        phase = routine(local)
    if season not in SEASONS or phase not in SCENES:
        raise ValueError('Unknown season or scene')
    if phase == 'rain':
        return 'rain'
    if phase == 'fest':
        return 'winter-fest'
    return season + '-' + phase


def describe(name):
    if name == 'rain':
        return SCENES[name] + '。'
    season, phase = name.split('-')
    label = dict(zip(SEASONS, '冬春夏秋'))[season]
    action = SCENES[phase]
    if season == 'winter' and phase == 'play':
        action = '黑猫伸爪去接晚霞中的雪花'
    return f'{label}日森林里，{action}。'


def switch(season='auto', phase='auto'):
    now = datetime.now(BEIJING)
    season = season_at(now) if season == 'auto' else season
    name = select(now, season, phase)
    if not (ROOT / 'assets' / (name + '.gif')).is_file():
        raise FileNotFoundError(name)
    path = ROOT / 'README.md'
    text = path.read_bytes()
    pattern = rb'(<!-- forest -->\r?\n<img src="assets/)[a-z-]+(\.gif" width="100%" alt=")[^"]*(">)'
    updated, count = re.subn(
        pattern, lambda m: m[1] + name.encode('ascii') + m[2] + describe(name).encode() + m[3], text
    )
    if count != 1:
        raise RuntimeError('Expected one marked banner in README.md')
    # The rain and festival scenes may override the banner, not the calendar.
    for suffix in ('.svg', '-sm.svg'):
        if not (ROOT / 'assets' / 'treasure' / (season + suffix)).is_file():
            raise FileNotFoundError(season + suffix)
    prize, message, _ = TREASURES[season]
    card = (
        '<!-- treasure -->\n<picture>\n'
        f'  <source media="(max-width: 767px)" srcset="assets/treasure/{season}-sm.svg">\n'
        f'  <img width="100%" src="assets/treasure/{season}.svg" alt="{prize}。{message}">\n'
        '</picture>\n<!-- /treasure -->'
    )
    updated, count = re.subn(rb'<!-- treasure -->.*?<!-- /treasure -->',
                             lambda _: card.encode(), updated, flags=re.S)
    if count != 1:
        raise RuntimeError('Expected one seasonal treasure in README.md')
    if updated != text:
        path.write_bytes(updated)
    print(name, 'changed' if updated != text else 'unchanged')


if __name__ == '__main__':
    switch(*sys.argv[1:])
