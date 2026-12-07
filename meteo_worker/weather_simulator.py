# in the case of the API falling this file create a realistic weather
import random

# January -> 1 ... December -> 12
average_temperature = {
    1: 4, 2: 5, 3: 9, 4: 12, 5: 16, 6: 20,
    7: 24, 8: 24, 9: 19, 10: 14, 11: 8, 12: 5,
}


# realistic weather sheet
def simulate_weather(postal_code, month):
    # Same postal code + same month -> always the same weather
    # random generator that depends on postal_code and month
    rng = random.Random(postal_code + "-" + str(month))
    temperature = round(rng.gauss(average_temperature[month], 6),1)
    rain =  round(max(0.0,rng.gauss(1,4)),1)

    # true or false for the dictionary weather
    snow = False
    if temperature < 2 and rng.random() < 0.3 :
        snow = True
    fog = False
    if rng.random() < 0.1 :
        fog = True
    thunderstorm = False
    if rng.random() < 0.08 :
        thunderstorm = True
    drought = False
    if rng.random() < 0.2 :
        drought = True
    low_sun = False
    if rng.random() < 0.3 :
        low_sun = True
    heatwave = False
    if temperature > 35 :
        heatwave = True
    autumn = False
    if 11 >= month >= 9 :
        autumn = True
    
    weather = {
        "temperature" : temperature,
        "humidity" : rng.randint(30,100), # whole number between 30 and 100 (%)
        "rain" : rain,
        "wind_gusts" : rng.randint(5,110), # whole number between 5 and 110 (km/h)
        "snow" : snow,
        "fog" : fog,
        "thunderstorm" : thunderstorm,
        "drought" : drought,
        "low_sun" : low_sun,
        "heatwave" : heatwave,
        "autumn" : autumn,
        "month" : month,
    }

    return weather

