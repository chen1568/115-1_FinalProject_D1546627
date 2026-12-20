from datetime import datetime
from mqtt_saver import get_esp32_data, save_to_csv

DATA_FILE = "sensor_history.csv"

def get_valid_number(prompt: str) -> float:
    while True:
        try:
            return float(input(prompt).strip())
        except ValueError:
            print("[提示] 請輸入有效的數字！")

def check_status(
    temperature,humidity,temp_limit,hum_limit):

    if temperature > temp_limit and humidity > hum_limit:
        return "高溫且高濕警告"
    elif temperature > temp_limit:
        return "高溫警告"
    elif humidity > hum_limit:
        return "高濕警告"
    return "正常"

def main() -> None:
    print("=== ESP32 溫濕度監測工具 ===")
    temp_limit = get_valid_number("請設定溫度告警門檻 (°C，例如 30): ")
    hum_limit = get_valid_number("請設定濕度告警門檻 (%，例如 65): ")
    count = int(get_valid_number("請問要連續抓取幾筆資料 (例如 5): "))

    history: list[dict] = [] 

    print("\n開始等待 ESP32 傳送資料...")
    for i in range(1, count + 1):
        result = get_esp32_data()
        if result is None:
            print(f"第 {i} 筆抓取失敗，略過。")
            continue

        temperature, humidity = result
        status = check_status(temperature, humidity, temp_limit, hum_limit)
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        record = {
            "timestamp": now_str,
            "temperature": temperature,
            "humidity": humidity,
        }
        history.append(record)
        save_to_csv(DATA_FILE, record)

        print(
            f"[{i}/{count}] {now_str} | "
            f"溫度: {temperature:.1f}°C | 濕度: {humidity:.1f}% | 狀態: {status}"
        )

    if history:
        avg_temp = sum(item["temperature"] for item in history) / len(history)
        avg_hum = sum(item["humidity"] for item in history) / len(history)
        print("\n--- 本次抓取統計 ---")
        print(f"成功筆數：{len(history)} 筆")
        print(f"平均溫度：{avg_temp:.2f}°C")
        print(f"平均濕度：{avg_hum:.2f}%")
    else:
        print("\n本次沒有成功抓取到任何資料。")

if __name__ == "__main__":
    main()