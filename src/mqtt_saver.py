import csv
import json
import os
import ssl
import time
import paho.mqtt.subscribe as subscribe

try:
    import mqtt_config as config
except ImportError:
    import mqtt_config as config


def get_esp32_data(attempt: int = 1, max_attempts: int = 3) -> tuple[float, float] | None:
    if attempt > max_attempts:
        print(f"[錯誤] 嘗試 {max_attempts} 次仍無法取得資料。")
        return None

    try:
        auth = {"username": config.MQTT_USER, "password": config.MQTT_PASS}
        tls = {"cert_reqs": ssl.CERT_REQUIRED} if getattr(config, "USE_SSL", False) else None

        msg = subscribe.simple(
            config.TOPIC,
            hostname=config.BROKER_ADDR,
            port=config.BROKER_PORT,
            auth=auth,
            tls=tls,
        )

        data = json.loads(msg.payload.decode("utf-8"))
        temperature = float(data["temp"])
        humidity = float(data["hum"])
        return temperature, humidity

    except Exception as error:
        print(f"[警告] 第 {attempt} 次抓取失敗（{error}），2 秒後重試...")
        time.sleep(2)
        return get_esp32_data(attempt + 1, max_attempts)


def save_to_csv(filepath: str, record: dict) -> bool:
    fieldnames = ["timestamp", "temperature", "humidity"]
    file_exists = os.path.isfile(filepath)
    try:
        with open(filepath, mode="a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            if not file_exists:
                writer.writeheader()
            writer.writerow(record)
        return True
    except OSError as error:
        print(f"[錯誤] 寫入 CSV 失敗：{error}")
        return False