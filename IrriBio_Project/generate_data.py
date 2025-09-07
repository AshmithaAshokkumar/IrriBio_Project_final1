import pandas as pd
import random
import time

file = "sensor_data.csv"

# create initial CSV with headers
df = pd.DataFrame(columns=["Soil_Moisture", "Microbial_CO2", "Temperature"])
df.to_csv(file, index=False)

while True:
    new_row = {
        "Soil_Moisture": random.randint(20, 80),
        "Microbial_CO2": random.randint(200, 800),
        "Temperature": random.randint(15, 40),
    }
    df = pd.DataFrame([new_row])
    df.to_csv(file, mode="a", header=False, index=False)
    print("New data added:", new_row)
    time.sleep(5)  # adds new data every 5 sec
