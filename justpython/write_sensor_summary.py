import logging
import json
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

data_file = Path(__file__).with_name("sensor_readings.json")
summary_file = Path(__file__).with_name("sensor_summary.json")

with data_file.open(encoding="utf-8") as file:
    sensor_readings = json.load(file)

if not sensor_readings:
    raise ValueError("The sensor readings file must contain at least one reading.")

total_temperature = 0
total_humidity = 0

for reading in sensor_readings:
    total_temperature += reading["temperature"]
    total_humidity += reading["humidity"]

summary = {
    "total_readings": len(sensor_readings),
    "average_temperature": total_temperature / len(sensor_readings),
    "average_humidity": total_humidity / len(sensor_readings),
}

with summary_file.open("w", encoding="utf-8") as file:
    json.dump(summary, file, indent=2)
    file.write("\n")

logger.info("Wrote summary to %s.", summary_file.name)
