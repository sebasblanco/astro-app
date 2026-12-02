import os
from datetime import timedelta

from flask import Flask, render_template, request, redirect, url_for, session
import kerykeion as ky
import datetime as dt
import pandas as pd
from astral import moon

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-only-insecure-key-change-in-production')
# Remembering a birth chart is the whole point of the "remembered chart" card,
# so the session needs to actually outlive a browser-close, not just a visit.
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=365)
app.config['SESSION_COOKIE_SECURE'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
zodiacs = pd.read_excel(os.path.join(BASE_DIR, 'src/data/zodiacsInfo.xlsx'))
zodiacs['zodiac'] = zodiacs['zodiac'].replace('Sagitarrius', 'Sagittarius')  # fix a data typo now that this is user-facing

PLANET_NAMES = ['sun', 'moon', 'mercury', 'venus', 'mars',
                'jupiter', 'saturn', 'uranus', 'neptune', 'pluto']

PLANET_DESC = {
    'sun':     'Identity',
    'moon':    'Emotions',
    'mercury': 'Communication',
    'venus':   'Love',
    'mars':    'Drive',
    'jupiter': 'Expansion',
    'saturn':  'Discipline',
    'uranus':  'Rebellion',
    'neptune': 'Dreams',
    'pluto':   'Transformation',
}

PLANET_COLORS = {
    'sun':     '#f59e0b',
    'moon':    '#94a3b8',
    'mercury': '#38bdf8',
    'venus':   '#f472b6',
    'mars':    '#ef4444',
    'jupiter': '#a78bfa',
    'saturn':  '#d97706',
    'uranus':  '#2dd4bf',
    'neptune': '#818cf8',
    'pluto':   '#f87171',
}

# kerykeion's own house-cusp attribute names, in order, and how to label them.
HOUSE_ATTRS = ['first_house', 'second_house', 'third_house', 'fourth_house',
               'fifth_house', 'sixth_house', 'seventh_house', 'eighth_house',
               'ninth_house', 'tenth_house', 'eleventh_house', 'twelfth_house']
HOUSE_ORDINALS = ['1st', '2nd', '3rd', '4th', '5th', '6th',
                   '7th', '8th', '9th', '10th', '11th', '12th']
HOUSE_NAME_TO_ORDINAL = dict(zip(
    ['First_House', 'Second_House', 'Third_House', 'Fourth_House', 'Fifth_House', 'Sixth_House',
     'Seventh_House', 'Eighth_House', 'Ninth_House', 'Tenth_House', 'Eleventh_House', 'Twelfth_House'],
    HOUSE_ORDINALS,
))

# Elements aren't a column in the spreadsheet (it's organized by house/sign/planet
# rows), so this one mapping is the only bit of new reference content added here —
# standard, fixed astrological groupings, not derived data.
SIGN_ELEMENTS = {
    'Aries': 'Fire', 'Leo': 'Fire', 'Sagittarius': 'Fire',
    'Taurus': 'Earth', 'Virgo': 'Earth', 'Capricorn': 'Earth',
    'Gemini': 'Air', 'Libra': 'Air', 'Aquarius': 'Air',
    'Cancer': 'Water', 'Scorpio': 'Water', 'Pisces': 'Water',
}
ELEMENT_DESC = {
    'Fire':  'Passionate, Active',
    'Earth': 'Practical, Grounded',
    'Air':   'Intellectual, Social',
    'Water': 'Emotional, Intuitive',
}
ELEMENT_ORDER = ['Fire', 'Earth', 'Air', 'Water']

GUIDE_INTRO = (
    "Astrology builds from four elements — Fire, Earth, Air, Water — each representing "
    "a core kind of energy. Every sign belongs to one element, and every sign has a ruling "
    "planet that colors how that energy shows up, plus a house that marks where in life it "
    "tends to play out."
)

REMEMBERED_FIELDS = ['name', 'year', 'month', 'day', 'hour', 'minute', 'city', 'country']

# The 5 "major" aspects kerykeion returns between the 10 tracked planets by
# default (no minor aspects like quincunx leak through at its default
# settings) — standard astrological meanings, not derived from the spreadsheet.
ASPECT_DESC = {
    'conjunction': 'Blended, intensified',
    'opposition':  'Tension, needs balance',
    'square':      'Friction, growth through challenge',
    'trine':       'Easy, natural flow',
    'sextile':     'Supportive opportunity',
}


def moon_phase(date):
    phase = moon.phase(date)
    if phase <= 7:  return 'New Moon',     '🌑'
    if phase <= 14: return 'First Quarter', '🌓'
    if phase <= 21: return 'Full Moon',     '🌕'
    return               'Last Quarter',    '🌗'


def house_cusps(subject):
    """This subject's 12 house-cusp degrees (0-360), in house 1->12 order."""
    return [getattr(subject, attr).abs_pos for attr in HOUSE_ATTRS]


def house_index_for_degree(abs_pos, cusps):
    """Which of the given house cusps (ascending, wrapping past 360) a degree falls into. Returns 0-11."""
    n = len(cusps)
    for i in range(n):
        start = cusps[i]
        end = cusps[(i + 1) % n]
        if end <= start:  # this house's range wraps past 360/0
            if abs_pos >= start or abs_pos < end:
                return i
        elif start <= abs_pos < end:
            return i
    return n - 1


def full_sign_name(abbr):
    """kerykeion gives 3-letter sign abbreviations (e.g. 'Ari') — expand to the full name."""
    zodiac_row = zodiacs[zodiacs['zodiac'].str.startswith(abbr[:3])]
    return zodiac_row['zodiac'].iloc[0] if len(zodiac_row) else abbr


def get_chart_data(subject, date, house_mode=None, natal_cusps=None):
    """Per-planet sign + description data.

    house_mode:
      None          -> no house field (plain "today's sky" view, no personal ascendant to place it in)
      'own'         -> each planet's house within its own chart (natal chart display)
      'natal_cusps' -> each planet's house against `natal_cusps` from a DIFFERENT chart (transits-in-your-houses)
    """
    planets = []
    for name in PLANET_NAMES:
        planet      = getattr(subject, name)
        full_sign   = full_sign_name(planet.sign)
        planet_desc = PLANET_DESC.get(name, '')
        phase_name, phase_emoji = moon_phase(date) if name == 'moon' else ('', '')
        entry = {
            'key':         name,
            'label':       name.capitalize(),
            'sign':        full_sign,
            'planet_desc': planet_desc,
            'color':       PLANET_COLORS[name],
            'phase':       phase_name,
            'phase_emoji': phase_emoji,
            'retrograde':  bool(planet.retrograde),
            'abs_pos':     planet.abs_pos,
        }
        if house_mode == 'own':
            entry['house'] = HOUSE_NAME_TO_ORDINAL.get(planet.house, '')
        elif house_mode == 'natal_cusps' and natal_cusps:
            entry['house'] = HOUSE_ORDINALS[house_index_for_degree(planet.abs_pos, natal_cusps)]
        planets.append(entry)
    return planets


def get_natal_aspects(subject):
    """Major aspects (conjunction/opposition/square/trine/sextile) between the
    10 tracked planets only — excludes houses/angles/lunar nodes/Chiron, which
    kerykeion's NatalAspects also computes but aren't part of this app's chart."""
    tracked = {name.capitalize() for name in PLANET_NAMES}
    natal_aspects = ky.NatalAspects(subject)
    aspects = []
    for a in natal_aspects.relevant_aspects:
        if a.p1_name not in tracked or a.p2_name not in tracked:
            continue
        aspects.append({
            'p1':    a.p1_name,
            'p2':    a.p2_name,
            'type':  a.aspect.capitalize(),
            'desc':  ASPECT_DESC.get(a.aspect, ''),
            'orbit': round(a.orbit, 1),
        })
    aspects.sort(key=lambda a: a['orbit'])
    return aspects


# Fixed 3-letter abbreviations in zodiac order, used only for the wheel's
# outer ring labels (the full names are already used everywhere else).
ZODIAC_ORDER = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
                'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces']

WHEEL_CENTER = 200
WHEEL_PLANET_RADIUS = 115
WHEEL_RING_INNER = 150
WHEEL_RING_OUTER = 180
WHEEL_LABEL_RADIUS = 165


def polar_xy(angle_deg, radius, center=WHEEL_CENTER):
    """0 deg = Aries at 12 o'clock, increasing clockwise (how a clock face reads) —
    there's no natal ascendant for the sky-only wheel, so this picks the most
    legible convention rather than the natal-chart one (ascendant on the left)."""
    import math
    theta = math.radians(angle_deg - 90)
    return center + radius * math.cos(theta), center + radius * math.sin(theta)


def build_wheel(planets):
    """Adds wheel (x, y) screen coordinates to each planet, plus the 12 fixed
    sign-ring label positions. Takes a get_chart_data() list (each entry
    already has abs_pos)."""
    wheel_planets = []
    for p in planets:
        x, y = polar_xy(p['abs_pos'], WHEEL_PLANET_RADIUS)
        wheel_planets.append({**p, 'x': round(x, 1), 'y': round(y, 1)})

    signs = []
    for i, name in enumerate(ZODIAC_ORDER):
        mid_angle = i * 30 + 15
        x, y = polar_xy(mid_angle, WHEEL_LABEL_RADIUS)
        signs.append({'label': name[:3].upper(), 'x': round(x, 1), 'y': round(y, 1)})

    dividers = []
    for i in range(12):
        angle = i * 30
        x1, y1 = polar_xy(angle, WHEEL_RING_INNER)
        x2, y2 = polar_xy(angle, WHEEL_RING_OUTER)
        dividers.append({'x1': round(x1, 1), 'y1': round(y1, 1), 'x2': round(x2, 1), 'y2': round(y2, 1)})

    return {
        'planets': wheel_planets,
        'signs': signs,
        'dividers': dividers,
        'cx': WHEEL_CENTER, 'cy': WHEEL_CENTER,
        'r_outer': WHEEL_RING_OUTER, 'r_inner': WHEEL_RING_INNER,
    }


def build_birth_chart(today, now, name, year, month, day, hour, minute, city, country):
    birthdate = dt.datetime(year, month, day, hour, minute)
    subject   = ky.AstrologicalSubject(name or 'Subject', year, month, day, hour, minute, city, country)

    natal_planets = get_chart_data(subject, birthdate, house_mode='own')
    cusps = house_cusps(subject)
    transit_planets = get_chart_data(today, now, house_mode='natal_cusps', natal_cusps=cusps)
    rising_sign = full_sign_name(subject.first_house.sign)
    aspects = get_natal_aspects(subject)

    return {
        'possessive_name': f"{name}'s" if name else 'Your',
        'birthdate': birthdate.strftime('%B %d, %Y'),
        'natal_planets': natal_planets,
        'transit_planets': transit_planets,
        'rising_sign': rising_sign,
        'aspects': aspects,
    }


@app.route('/', methods=['GET', 'POST'])
def index():
    now    = dt.datetime.today()
    today  = ky.AstrologicalSubject('Now', now.year, now.month, now.day,
                                    now.hour, now.minute, 'Miami', 'US')
    sky_planets        = get_chart_data(today, now)
    phase, phase_emoji = moon_phase(now)
    wheel              = build_wheel(sky_planets)

    birth_chart = None
    form_values = {}
    remembered = None

    if request.method == 'POST':
        form_values = request.form.to_dict()
        name    = request.form.get('name', '').strip()
        year    = int(request.form['year'])
        month   = int(request.form['month'])
        day     = int(request.form['day'])
        hour    = int(request.form.get('hour') or 12)
        minute  = int(request.form.get('minute') or 0)
        city    = request.form['city']
        country = request.form['country']

        birth_chart = build_birth_chart(today, now, name, year, month, day, hour, minute, city, country)

        session.permanent = True
        session['remembered_chart'] = {
            'name': name, 'year': year, 'month': month, 'day': day,
            'hour': hour, 'minute': minute, 'city': city, 'country': country,
        }
    else:
        saved = session.get('remembered_chart')
        if saved:
            label_name = f"{saved['name']}'s" if saved.get('name') else 'Your'
            label_date = dt.datetime(saved['year'], saved['month'], saved['day']).strftime('%B %d, %Y')
            remembered = {'label': f"{label_name} chart ({label_date})", **saved}

    return render_template('index.html',
                           planets=sky_planets,
                           wheel=wheel,
                           date=now.strftime('%A, %B %d %Y'),
                           phase=phase,
                           phase_emoji=phase_emoji,
                           birth_chart=birth_chart,
                           form_values=form_values,
                           remembered=remembered,
                           active='chart')


@app.route('/forget-chart', methods=['POST'])
def forget_chart():
    session.pop('remembered_chart', None)
    return redirect(url_for('index'))


@app.route('/guide')
def guide():
    rows = zodiacs.to_dict('records')
    by_element = {e: [] for e in ELEMENT_ORDER}
    seen_planets = set()
    for r in rows:
        element = SIGN_ELEMENTS.get(r['zodiac'])
        if not element:
            continue
        # Mercury and Venus each rule two signs, so each shows up in two rows —
        # only the first occurrence gets the #planet-x anchor (an id can't repeat).
        is_first_for_planet = r['planet'] not in seen_planets
        seen_planets.add(r['planet'])
        by_element[element].append({
            'planet':      r['planet'],
            'planet_desc': r['planetInfo'],
            'sign':        r['zodiac'],
            'sign_desc':   r['zodiacInfo'],
            'house':       HOUSE_ORDINALS[int(r['houseNo']) - 1],
            'house_desc':  r['houseInfo'],
            'is_first_for_planet': is_first_for_planet,
        })
    groups = [{'element': e, 'desc': ELEMENT_DESC[e], 'rulers': by_element[e]} for e in ELEMENT_ORDER]
    return render_template('guide.html', intro=GUIDE_INTRO, groups=groups, active='guide')


if __name__ == '__main__':
    app.run(debug=True)
