import logging
import json
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

data_file = Path(__file__).with_name("sensor_readings.json")

with data_file.open(encoding="utf-8") as file:
    sensor_readings = json.load(file)

average_temperature = sum(
    reading["temperature"] for reading in sensor_readings
) / len(sensor_readings)
average_humidity = sum(
    reading["humidity"] for reading in sensor_readings
) / len(sensor_readings)

logger.info("Loaded %s sensor readings.", len(sensor_readings))
logger.info("Average temperature: %.1f C", average_temperature)
logger.info("Average humidity: %.1f%%", average_humidity)
