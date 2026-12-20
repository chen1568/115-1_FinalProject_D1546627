# MQTT Topic 規劃與通訊設計

1. Broker 連線規格
Broker 位址：`mqtt.clearsky.idv.tw`
ESP32 / 電腦端 Python (`src/`)：Port `8883`（啟用 SSL/TLS 加密與帳密驗證）
Node-RED：Port `1883`（訂閱接收）
發送頻率：約每 0.5 秒發布一次（依感測器讀取與 LED 閃爍延遲微調）

2. MQTT Topic 規劃表

Topic :`D1546627/aita/esp32/dht11` 
方向 : ESP32 → Broker → Node-RED / 電腦端 Python Payload 
範例 :`{"temp": 26, "hum": 60}`
QoS : 發布：0<br>訂閱：2
Retain : 否 (`False`)
說明 : 持續上報學號、即時溫度 (°C) 與相對濕度 (%)

3. 參數選擇理由

為什麼選擇 QoS 0（發布端）？
  本系統屬於高頻率（每 0.5 秒）的即時環境監測，單筆封包偶爾遺失不影響整體趨勢判斷；使用 QoS 0（最多一次）能大幅降低 ESP32 網路負擔與延遲，避免主迴圈卡頓。Node-RED 訂閱端設為 QoS 2，實際傳輸品質會依 MQTT 規範取發布與訂閱兩者的較小值（即 QoS 0）。
為什麼不啟用 Retain（`False`）？
  環境溫濕度屬於「即時動態數據」。若啟用 Retain，當 ESP32 離線時，新開啟的 Dashboard 仍會收到最後一筆過期的舊數據，容易造成使用者誤判為當前環境數值。
斷線時會發生什麼事？
  ESP32 停止上報後，Node-RED 的折線圖（Chart）會停止更新，電腦端 Python 工具則會在嘗試抓取逾時後觸發重試機制，不會顯示錯誤的假數據。

4. 失效處理（Fault Tolerance）設計

異常情境1 : Wi-Fi 斷線
程式端處理方式 : ESP32 的 `connect_wifi()` 設有 20 秒連線逾時檢查；主迴圈發送失敗進入例外處理後，會等待 5 秒並重新呼叫 `connect_wifi()` 嘗試恢復連線。

異常情境2 : MQTT Broker 連不上 / 斷線
程式端處理方式 : ESP32端=>以 `try/except OSError` 捕捉斷線例外，安全呼叫 `disconnect()` 後延遲 5 秒重連，避免板子當機。
                電腦端 => 透過遞迴函式 `get_esp32_data()` 進行最多 3 次重試（每次間隔 2 秒），若仍失敗則回傳 `None` 並略過該筆，程式不崩潰。    

異常情境3 : 感測器讀取失敗（OSError / None）
程式端處理方式 : ESP32 讀取 DHT11 時以 `try/except OSError` 包覆，若感測器接觸不良或拔除，會印出「DHT11 讀取失敗」、暫停 2 秒後直接進入下一輪 `continue`，不會中斷主程式或發送無效的 `None` 封包。
