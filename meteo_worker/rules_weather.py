# This file contains the rules for the weather , for every weather this file gave us the rules as well as an estimation of the most probable time of delay (expected value : l’esperance) 

def expected_delay(min_delay, max_delay, probability):
    # average expected delay : expected value
    return ((min_delay + max_delay) / 2) * probability

def triggered_rules(weather):
    #list of rules that are apply, each one with a format of (name, minutes)
    rules =[]

    # --- Heat ---
    if weather["temperature"] > 30 :
        rules.append(("Heat > 30 °C", expected_delay(3, 5, 1.0)))
    if weather["heatwave"] :
        rules.append(("Heatwave", expected_delay(8, 15, 0.3)))
    if weather["temperature"] > 30 and weather["drought"] :
        rules.append(("Heat and drought", expected_delay(10, 30, 0.05)))

    # --- Cold ---
    if weather["temperature"] < 0 :
        rules.append(("Frost", expected_delay(5, 10, 1.0)))
    if weather["temperature"] < 0 and weather["humidity"] > 80 :
        rules.append(("Frost and humidity", expected_delay(8, 12, 1.0)))
    if weather["snow"] :
        rules.append(("Snow", expected_delay(15, 30, 1.0)))

    # --- Rain (mm/h) ---
    if weather["rain"] > 0 and weather["rain"] <= 2.5 :
        rules.append(("Light rain", expected_delay(2, 2, 1.0)))
    if weather["rain"] > 2.5 and weather["rain"] <= 10 :
        rules.append(("Heavy rain", expected_delay(6, 8, 1.0)))
    if weather["rain"] > 10 :
        rules.append(("Very heavy rain", expected_delay(20, 40, 1.0)))

    #--- Wind (km/h) ---
    if weather["wind_gusts"] > 60 and weather["wind_gusts"] <= 90 :
        rules.append(("Wind gusts 60-90 km/h", expected_delay(5, 5, 1.0)))
    if weather["wind_gusts"] > 90 :
        rules.append(("Wind gusts > 90 km/h", expected_delay(20, 40, 1.0)))

    # --- Other (i didn't have a categorie) ---
    if weather["fog"] :
        rules.append(("Fog", expected_delay(6, 6, 1.0)))
    if weather["thunderstorm"] :
        rules.append(("Thunderstorm", expected_delay(10, 10, 1.0)))
    if weather["rain"] > 0 and weather["autumn"]:
        rules.append(("Autumn and rain", expected_delay(4, 4, 1.0)))
    # This is because low sun can disturbe de driver
    if weather["low_sun"] :
        rules.append(("Low sun", expected_delay(1, 2, 1.0)))

    return rules

