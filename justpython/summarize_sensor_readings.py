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

def summarize_sensor_readings(readings):
    total_temperature = sum(reading["temperature"] for reading in readings)
    total_humidity = sum(reading["humidity"] for reading in readings)
    count = len(readings)
    
    average_temperature = total_temperature / count
    average_humidity = total_humidity / count
    
    return {
        "average_temperature": average_temperature,
        "average_humidity": average_humidity,
        "total_readings": count
    }

summary = summarize_sensor_readings(sensor_readings)
logger.info(
    "Summary: Average Temperature: %.2f°C, Average Humidity: %.2f%%, "
    "Total Readings: %s",
    summary["average_temperature"],
    summary["average_humidity"],
    summary["total_readings"],
)