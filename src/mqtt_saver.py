"""負責向 MQTT Broker 抓取 ESP32 資料與存取 CSV 的工具模組。"""

import csv
import json
import os
import ssl
import time
import paho.mqtt.subscribe as subscribe

try:
    import mqtt_config as config
except ImportError:
    import mqtt_config.example as config


def get_esp32_data(attempt: int = 1, max_attempts: int = 3) -> tuple[float, float] | None:
    """從 MQTT Broker 抓取一筆 ESP32 的溫度與濕度（含遞迴重試）。

    終止條件：成功抓到資料，或重試次數超過 max_attempts。

    Args:
        attempt: 目前嘗試次數。
        max_attempts: 最大重試次數。

    Returns:
        tuple[float, float] | None: 成功回傳 (溫度, 濕度)，失敗回傳 None。
    """
    if attempt > max_attempts:
        print(f"[錯誤] 嘗試 {max_attempts} 次仍無法取得資料。")
        return None

    try:
        # 直接向 Broker 訂閱並等待「一筆」ESP32 發過來的訊息
        auth = {"username": config.MQTT_USER, "password": config.MQTT_PASS}
        tls = {"cert_reqs": ssl.CERT_REQUIRED} if getattr(config, "USE_SSL", False) else None

        msg = subscribe.simple(
            config.TOPIC,
            hostname=config.BROKER_ADDR,
            port=config.BROKER_PORT,
            auth=auth,
            tls=tls,
        )

        # 把收到的 JSON 文字轉成 Python 字典，取出 temp 和 hum
        data = json.loads(msg.payload.decode("utf-8"))
        temperature = float(data["temp"])
        humidity = float(data["hum"])
        return temperature, humidity

    except Exception as error:
        print(f"[警告] 第 {attempt} 次抓取失敗（{error}），2 秒後重試...")
        time.sleep(2)
        # 遞迴呼叫自己，嘗試次數 + 1
        return get_esp32_data(attempt + 1, max_attempts)


def save_to_csv(filepath: str, record: dict) -> bool:
    """將單筆溫濕度紀錄（dict）寫入 CSV 檔案。

    Args:
        filepath: CSV 檔案路徑。
        record: 包含 timestamp, temperature, humidity 的字典。

    Returns:
        bool: 寫入成功回傳 True，失敗回傳 False。
    """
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