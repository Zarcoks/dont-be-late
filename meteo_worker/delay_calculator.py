# Calculatet delay in fonction of the worst weather

from meteo_worker.rules_weather import triggered_rules

# worst rules (in fonction of the time of delay)
def worst_rule(w_list):
    w = w_list[0]
    for i in range(len(w_list)): 
        a = w_list[i]
        if w[1] < a[1]:
            w = a
    return w
            

def compute_delay(weather):
    rules = triggered_rules(weather)
    if len(rules) == 0:
        return 0, ""
    worst = worst_rule(rules)
    # minutes of the worst rule, name of the worst rule
    return worst[1], worst[0]
