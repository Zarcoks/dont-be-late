FOG_CODES = {45, 48}
STORM_CODES = {95, 96, 99}
HEAVY_RAIN_MM = 2.5
VERY_HEAVY_RAIN_MM = 10.0
STRONG_WIND_KMH = 60
STORM_WIND_KMH = 90
HEATWAVE_TEMP_C = 35

DELAY_BY_SEVERITY = {
    "LOW": 10,      
    "MEDIUM": 20,  
    "HIGH": 30,    
}

def expected_delay(min_delay, max_delay, probability):
    # average expected delay : expected value
    return ((min_delay + max_delay) / 2) * probability

#Return label + delay
def triggered_rules(weather):
    rules = []

    if weather.precipitation > VERY_HEAVY_RAIN_MM:
        rules.append(("Very heavy rain", DELAY_BY_SEVERITY["HIGH"]))
    elif weather.precipitation > HEAVY_RAIN_MM:
        rules.append(("Heavy rain", DELAY_BY_SEVERITY["LOW"]))

    if weather.wind_gusts > STORM_WIND_KMH:
        rules.append(("Storm gusts", DELAY_BY_SEVERITY["HIGH"]))
    elif weather.wind_gusts > STRONG_WIND_KMH:
        rules.append(("Strong wind", DELAY_BY_SEVERITY["LOW"]))

    if weather.snowfall > 0:
        rules.append(("Snow", DELAY_BY_SEVERITY["HIGH"]))

    if weather.weather_code in FOG_CODES:
        rules.append(("Fog", DELAY_BY_SEVERITY["LOW"]))

    if weather.weather_code in STORM_CODES:
        rules.append(("Thunderstorm", DELAY_BY_SEVERITY["MEDIUM"]))

    if weather.temperature > HEATWAVE_TEMP_C:
        rules.append(("Heatwave", DELAY_BY_SEVERITY["MEDIUM"]))

    return rules
