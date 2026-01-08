import time
import random
import json
import paho.mqtt.client as mqtt
import threading

BROKER = "test.mosquitto.org"

client = mqtt.Client()
client.connect(BROKER, 1883)

class Generator(threading.Thread):

    # fornisco al th topic, il tipo di dato, l'unità di misura, il delay ed il range
    def __init__(self, topic, type, unit, delay, range):
        super().__init__()
        self.topic = topic
        self.type = type
        self.unit = unit
        self.delay = delay
        self.range = range

    def run(self):
        while True:

            payload = {
                "sensor": self.type,
                "unit": self.unit,
                "value": random.randint(self.range[0], self.range[1])
            }

            client.publish(self.topic, json.dumps(payload))
            print("Pubblicato:", payload)
            time.sleep(self.delay)

threads = []
temp_generator = Generator("sensor/temperature", "temperature", "°C", 1, [-15,55])
press_generator = Generator("sensor/pressure", "pressure", "Pa", 5, [97000,105000])
hum_generator = Generator("sensor/relative_humidity", "rel_humidity", "RH%", 3, [0,100])
temp_generator.start()
threads.append(temp_generator)
press_generator.start()
threads.append(press_generator)
hum_generator.start()
threads.append(hum_generator)

for th in threads:
    th.join()