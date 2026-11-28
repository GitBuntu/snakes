import logging
import json
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

data_file = Path(__file__).with_name("sensor_readings.json")

try:
    with data_file.open(encoding="utf-8") as file:
        sensor_readings = json.load(file)
except FileNotFoundError:
    logger.error("Could not find the data file: %s", data_file.name)
except json.JSONDecodeError as error:
    logger.error("The data file is not valid JSON: %s", error)
else:
    if not sensor_readings:
        logger.warning("The data file contains no sensor readings.")
    else:
        average_temperature = sum(
            reading["temperature"] for reading in sensor_readings
        ) / len(sensor_readings)
        logger.info("Loaded %s readings.", len(sensor_readings))
        logger.info("Average temperature: %.1f C", average_temperature)
