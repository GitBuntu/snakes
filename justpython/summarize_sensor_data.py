import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

sensor_readings = [
    {"sensor_id": 1, "temperature": 22.5, "humidity": 45.0},
    {"sensor_id": 2, "temperature": 23.0, "humidity": 50.0},
    {"sensor_id": 3, "temperature": 21.5, "humidity": 55.0},
    {"sensor_id": 4, "temperature": 24.0, "humidity": 40.0},
    {"sensor_id": 5, "temperature": 22.0, "humidity": 60.0},
]


def average(values):
    return sum(values) / len(values)


temperatures = [reading["temperature"] for reading in sensor_readings]
humidities = [reading["humidity"] for reading in sensor_readings]

logger.info("Average temperature: %.1f C", average(temperatures))
logger.info("Average humidity: %.1f%%", average(humidities))
