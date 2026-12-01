import os

from flask import Flask, render_template, request
import kerykeion as ky
import datetime as dt
import pandas as pd
from astral import moon

app = Flask(__name__)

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


def get_chart_data(subject, date, house_mode=None, natal_cusps=None):
    """Per-planet sign + description data.

    house_mode:
      None          -> no house field (plain "today's sky" view, no personal ascendant to place it in)
      'own'         -> each planet's house within its own chart (natal chart display)
      'natal_cusps' -> each planet's house against `natal_cusps` from a DIFFERENT chart (transits-in-your-houses)
    """
    planets = []
    for name in PLANET_NAMES:
        planet     = getattr(subject, name)
        sign       = planet.sign
        zodiac_row = zodiacs[zodiacs['zodiac'].str.startswith(sign[:3])]
        full_sign   = zodiac_row['zodiac'].iloc[0] if len(zodiac_row) else sign
        zodiac_desc = zodiac_row.iloc[0, 1] if len(zodiac_row) else sign
        planet_desc = PLANET_DESC.get(name, '')
        phase_name, phase_emoji = moon_phase(date) if name == 'moon' else ('', '')
        entry = {
            'key':         name,
            'label':       name.capitalize(),
            'sign':        full_sign,
            'zodiac_desc': zodiac_desc,
            'planet_desc': planet_desc,
            'color':       PLANET_COLORS[name],
            'phase':       phase_name,
            'phase_emoji': phase_emoji,
        }
        if house_mode == 'own':
            entry['house'] = HOUSE_NAME_TO_ORDINAL.get(planet.house, '')
        elif house_mode == 'natal_cusps' and natal_cusps:
            entry['house'] = HOUSE_ORDINALS[house_index_for_degree(planet.abs_pos, natal_cusps)]
        planets.append(entry)
    return planets


@app.route('/', methods=['GET', 'POST'])
def index():
    now    = dt.datetime.today()
    today  = ky.AstrologicalSubject('Now', now.year, now.month, now.day,
                                    now.hour, now.minute, 'Miami', 'US')
    sky_planets        = get_chart_data(today, now)
    phase, phase_emoji = moon_phase(now)

    birth_chart = None
    form_values = {}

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

        birthdate = dt.datetime(year, month, day, hour, minute)
        subject   = ky.AstrologicalSubject(name or 'Subject', year, month, day, hour, minute, city, country)

        natal_planets = get_chart_data(subject, birthdate, house_mode='own')
        cusps = house_cusps(subject)
        transit_planets = get_chart_data(today, now, house_mode='natal_cusps', natal_cusps=cusps)

        birth_chart = {
            'possessive_name': f"{name}'s" if name else 'Your',
            'birthdate': birthdate.strftime('%B %d, %Y'),
            'natal_planets': natal_planets,
            'transit_planets': transit_planets,
        }

    return render_template('index.html',
                           planets=sky_planets,
                           date=now.strftime('%A, %B %d %Y'),
                           phase=phase,
                           phase_emoji=phase_emoji,
                           birth_chart=birth_chart,
                           form_values=form_values,
                           active='chart')


@app.route('/planets')
def planets_reference():
    rows = (
        zodiacs[['planet', 'planetInfo']]
        .drop_duplicates(subset='planet')
        .set_index('planet')['planetInfo']
        .to_dict()
    )
    ordered = [{'label': name.capitalize(), 'desc': rows.get(name.capitalize(), '')} for name in PLANET_NAMES]
    return render_template('planets.html', items=ordered, active='planets')


@app.route('/signs')
def signs_reference():
    rows = zodiacs[['zodiac', 'zodiacInfo']].drop_duplicates(subset='zodiac').to_dict('records')
    items = [{'label': r['zodiac'], 'desc': r['zodiacInfo']} for r in rows]
    return render_template('signs.html', items=items, active='signs')


@app.route('/houses')
def houses_reference():
    rows = zodiacs[['houseNo', 'houseInfo']].drop_duplicates(subset='houseNo').sort_values('houseNo').to_dict('records')
    items = [{'label': f"{HOUSE_ORDINALS[int(r['houseNo']) - 1]} House", 'desc': r['houseInfo']} for r in rows]
    return render_template('houses.html', items=items, active='houses')


if __name__ == '__main__':
    app.run(debug=True)
