import os

from flask import Flask, render_template, request
import kerykeion as ky
import datetime as dt
import pandas as pd
from astral import moon

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
zodiacs  = pd.read_excel(os.path.join(BASE_DIR, 'src/data/zodiacsInfo.xlsx'))
transits = pd.read_excel(os.path.join(BASE_DIR, 'src/data/futureTransits.xlsx'))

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

def moon_phase(date):
    phase = moon.phase(date)
    if phase <= 7:  return 'New Moon',     '🌑'
    if phase <= 14: return 'First Quarter', '🌓'
    if phase <= 21: return 'Full Moon',     '🌕'
    return               'Last Quarter',    '🌗'

def get_chart_data(subject, date):
    planets = []
    for name in PLANET_NAMES:
        planet     = getattr(subject, name)
        sign       = planet.sign
        zodiac_row = zodiacs[zodiacs['zodiac'].str.startswith(sign[:3])]
        planet_row = zodiacs[zodiacs['planet'] == name.capitalize()]
        full_sign   = zodiac_row['zodiac'].iloc[0] if len(zodiac_row) else sign
        zodiac_desc = zodiac_row.iloc[0, 1] if len(zodiac_row) else sign
        planet_desc = PLANET_DESC.get(name, '')
        phase_name, phase_emoji = moon_phase(date) if name == 'moon' else ('', '')
        planets.append({
            'key':         name,
            'label':       name.capitalize(),
            'emoji':       planet.emoji,
            'sign':        full_sign,
            'zodiac_desc': zodiac_desc,
            'planet_desc': planet_desc,
            'color':       PLANET_COLORS[name],
            'phase':       phase_name,
            'phase_emoji': phase_emoji,
        })
    return planets

@app.route('/')
def index():
    now   = dt.datetime.today()
    today = ky.AstrologicalSubject('Now', now.year, now.month, now.day,
                                   now.hour, now.minute, 'Miami', 'US')
    planets            = get_chart_data(today, now)
    phase, phase_emoji = moon_phase(now)
    return render_template('index.html',
                           planets=planets,
                           date=now.strftime('%A, %B %d %Y'),
                           phase=phase,
                           phase_emoji=phase_emoji)

@app.route('/chart', methods=['POST'])
def chart():
    name    = request.form['name']
    year    = int(request.form['year'])
    month   = int(request.form['month'])
    day     = int(request.form['day'])
    hour    = int(request.form.get('hour', 12))
    minute  = int(request.form.get('minute', 0))
    city    = request.form['city']
    country = request.form['country']

    birthdate = dt.datetime(year, month, day, hour, minute)
    subject   = ky.AstrologicalSubject(name, year, month, day, hour, minute, city, country)
    planets   = get_chart_data(subject, birthdate)

    return render_template('chart.html',
                           name=name,
                           birthdate=birthdate.strftime('%B %d, %Y'),
                           planets=planets)

if __name__ == '__main__':
    app.run(debug=True)
