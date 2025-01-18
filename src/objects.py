import pandas as pd
from astral import moon
import kerykeion as ky

transits = pd.read_excel('src/data/futureTransits.xlsx')
zodiacs = pd.read_excel('src/data/zodiacsInfo.xlsx')

class Planets:
        def __init__(self, sun, moon, mercury, venus, mars, jupiter, saturn, uranus, neptune, pluto):
                self.sun = "Sun"
                self.moon = "Moon"
                self.mercury = "Mercury"
                self.venus = "Venus"
                self.mars = "Mars"
                self.jupiter = "Jupiter"
                self.saturn = "Saturn"
                self.uranus = "Uranus"
                self.neptune = "Neptune"
                self.pluto = "Pluto"

class Zodiacs:
        def __init__(self, aries, taurus, gemini, cancer, leo, virgo, libra, scorpio, sagittarius, capricorn, aquarius, pisces):
                self.aries = aries
                self.taurus = taurus
                self.gemini = gemini
                self.cancer = cancer
                self.leo = leo
                self.virgo = virgo
                self.libra = libra
                self.scorpio = scorpio
                self.sagittarius = sagittarius
                self.capricorn = capricorn
                self.aquarius = aquarius
                self.pisces = pisces

class Elements:
        def __init__(self, fire, earth, air, water):
                self.fire = fire
                self.earth = earth
                self.air = air
                self.water = water

class Houses:
        def __init__(self, first, second, third, fourth, fifth, sixth, seventh, eighth, ninth, tenth, eleventh, twelfth):
                self.first = first
                self.second = second
                self.third = third
                self.fourth = fourth
                self.fifth = fifth
                self.sixth = sixth
                self.seventh = seventh
                self.eighth = eighth
                self.ninth = ninth
                self.tenth = tenth
                self.eleventh = eleventh
                self.twelfth = twelfth

class Chakras:
        def __init__(self, root, sacral, solar, heart, throat, third_eye, crown):
                self.root = root
                self.sacral = sacral
                self.solar = solar
                self.heart = heart
                self.throat = throat
                self.third_eye = third_eye
                self.crown = crown

class Time:
        def __init__(self, year, month, day, hour, minute, city, country):
                self.year = year
                self.month = month
                self.day = day
                self.hour = hour
                self.minute = minute
                self.city = city
                self.country = country

class Chart:
        def __init__(self, time, sun, moon, mercury, venus, mars, jupiter, saturn, uranus, neptune, pluto):
                self.time = time
                self.sun = sun
                self.moon = moon
                self.mercury = mercury
                self.venus = venus
                self.mars =  mars
                self.jupiter = jupiter
                self.saturn = saturn
                self.uranus = uranus
                self.neptune = neptune
                self.pluto = pluto

class User:
        def __init__(self, name, birthdate, birthchart):
                self.name = name
                self.birthdate = birthdate
                self.birthchart = birthchart

def moon_phase(date):
        phase = moon.phase(date)
        if phase<=7:
                return "New Moon"
        elif phase<=14:
                return "First Quarter Moon"
        elif phase<=21:
                return "Full Moon"
        else:
                return "Last Quarter Moon"

def display_chart(chart, date):
        sun_zodiac = chart.sun.sign
        sun_zodiac_info = zodiacs[zodiacs['zodiac'].str.startswith(sun_zodiac[:3])].values
        sun_planet_info = zodiacs[zodiacs['planet']=='Sun'].values
        print(f"{chart.sun.emoji} Sun: {sun_planet_info[0][5]} in {sun_zodiac_info[0][1]}")
        moon_zodiac = chart.moon.sign
        moon_zodiac_info = zodiacs[zodiacs['zodiac'].str.startswith(moon_zodiac[:3])].values
        moon_planet_info = zodiacs[zodiacs['planet']=='Moon'].values
        print(f"{chart.moon.emoji} {moon_phase(date)}: {moon_planet_info[0][5]} in {moon_zodiac_info[0][1]}")
        mercury_zodiac = chart.mercury.sign
        mercury_zodiac_info = zodiacs[zodiacs['zodiac'].str.startswith(mercury_zodiac[:3])].values
        mercury_planet_info = zodiacs[zodiacs['planet']=='Mercury'].values
        print(f"{chart.mercury.emoji} Mercury: {mercury_planet_info[0][5]} in {mercury_zodiac_info[0][1]}")
        venus_zodiac = chart.venus.sign
        venus_zodiac_info = zodiacs[zodiacs['zodiac'].str.startswith(venus_zodiac[:3])].values
        venus_planet_info = zodiacs[zodiacs['planet']=='Venus'].values
        print(f"{chart.venus.emoji} Venus: {venus_planet_info[0][5]} in {venus_zodiac_info[0][1]}")
        mars_zodiac = chart.mars.sign
        mars_zodiac_info = zodiacs[zodiacs['zodiac'].str.startswith(mars_zodiac[:3])].values
        mars_planet_info = zodiacs[zodiacs['planet']=='Mars'].values
        print(f"{chart.mars.emoji} Mars: {mars_planet_info[0][5]} in {mars_zodiac_info[0][1]}")
        jupiter_zodiac = chart.jupiter.sign
        jupiter_zodiac_info = zodiacs[zodiacs['zodiac'].str.startswith(jupiter_zodiac[:3])].values
        jupiter_planet_info = zodiacs[zodiacs['planet']=='Jupiter'].values
        print(f"{chart.jupiter.emoji} Jupiter: {jupiter_planet_info[0][5]} in {jupiter_zodiac_info[0][1]}")
        saturn_zodiac = chart.saturn.sign
        saturn_zodiac_info = zodiacs[zodiacs['zodiac'].str.startswith(saturn_zodiac[:3])].values
        saturn_planet_info = zodiacs[zodiacs['planet']=='Saturn'].values
        print(f"{chart.saturn.emoji} Saturn: {saturn_planet_info[0][5]} in {saturn_zodiac_info[0][1]}")
        uranus_zodiac = chart.uranus.sign
        uranus_zodiac_info = zodiacs[zodiacs['zodiac'].str.startswith(uranus_zodiac[:3])].values
        uranus_planet_info = zodiacs[zodiacs['planet']=='Uranus'].values
        print(f"{chart.uranus.emoji} Uranus: {uranus_planet_info[0][5]} in {uranus_zodiac_info[0][1]}")
        neptune_zodiac = chart.neptune.sign
        neptune_zodiac_info = zodiacs[zodiacs['zodiac'].str.startswith(neptune_zodiac[:3])].values
        neptune_planet_info = zodiacs[zodiacs['planet']=='Neptune'].values
        print(f"{chart.neptune.emoji} Neptune: {neptune_planet_info[0][5]} in {neptune_zodiac_info[0][1]}")
        pluto_zodiac = chart.pluto.sign
        pluto_zodiac_info = zodiacs[zodiacs['zodiac'].str.startswith(pluto_zodiac[:3])].values
        pluto_planet_info = zodiacs[zodiacs['planet']=='Pluto'].values
        print(f"{chart.pluto.emoji} Pluto: {pluto_planet_info[0][5]} in {pluto_zodiac_info[0][1]}")

def transits_of_year(year):
        # get planets' zodiacs of the year
        now = transits.loc[transits['date']==year].values
        today_pluto_zodiac = now[0][1]
        today_neptune_zodiac = now[0][2]
        today_uranus_zodiac = now[0][3]
        today_saturn_zodiac = now[0][4]
        today_jupiter_zodiac = now[0][5]

        # find zodiacs' info
        pluto_zodiac = zodiacs.loc[zodiacs['zodiac']==today_pluto_zodiac].values
        neptune_zodiac = zodiacs.loc[zodiacs['zodiac']==today_neptune_zodiac].values
        uranus_zodiac = zodiacs.loc[zodiacs['zodiac']==today_uranus_zodiac].values
        saturn_zodiac = zodiacs.loc[zodiacs['zodiac']==today_saturn_zodiac].values
        jupiter_zodiac = zodiacs.loc[zodiacs['zodiac']==today_jupiter_zodiac].values

        # get planets' info
        pluto = zodiacs.loc[zodiacs['planet']=='Pluto'].values
        neptune = zodiacs.loc[zodiacs['planet']=='Neptune'].values
        uranus = zodiacs.loc[zodiacs['planet']=='Uranus'].values
        saturn = zodiacs.loc[zodiacs['planet']=='Saturn'].values
        jupiter = zodiacs.loc[zodiacs['planet']=='Jupiter'].values

        print(year)
        print("\nPluto: ", today_pluto_zodiac)
        print(pluto[0][5], "in", pluto_zodiac[0][1])
        print("\nNeptune: ", today_neptune_zodiac)
        print(neptune[0][5],"in", neptune_zodiac[0][1])
        print("\nUranus: ", today_uranus_zodiac)
        print(uranus[0][5], "in", uranus_zodiac[0][1])
        print("\nSaturn: ", today_saturn_zodiac)
        print(saturn[0][5], "in", saturn_zodiac[0][1])
        print("\nJupiter: ", today_jupiter_zodiac)
        print(jupiter[0][5], "in", jupiter_zodiac[0][1])

def list_future_transits(year, planet):
        list = []

        while year > 1900:
                time = ky.AstrologicalSubject("Now", year, 1, 1, 0, 0, "Miami", "US")

                zodiac = {
                        "year": year,
                        f"planet": time.planet.sign
                }

                list.append(zodiac)
                year -=1

        for entry in list:
                print(entry['year'],
                f"planet: ", entry[planet]
                )