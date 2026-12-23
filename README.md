#宿舍溫濕度監測與即時告警系統

一套結合 ESP32、MQTT、Node-RED 與電腦端的環境監測系統，可即時監控宿舍溫濕度、以三色 LED 燈號就地示警，並自動將歷史數據寫入 CSV 紀錄與視覺化呈現。

作者：陳睿澤（學號：D1546627）
課程：115-1 基礎程式設計（一）期末專題

1. 解決的情境（使用者故事）

> 身為〔宿舍住宿生〕，我希望〔房間溫度過高或濕度超過門檻時，桌上的燈號能立即提醒我，同時電腦能自動記錄長期數據並繪製趨勢圖〕，因為〔室內過於潮濕容易導致衣物、書本與電子設備受潮發霉，單靠體感難以察覺溫濕度的累積變化〕。


2. 專案目錄結構

115-1_FinalProject_D1546627_陳睿澤/
├── README.md                    ← 專題說明文件
├── .gitignore                   ← 排除敏感帳密與虛擬環境
├── slides/
│   ├── final_project.pdf        ← 簡報 PDF 版
│   └── final_project.pptx       ← 簡報原始檔
├── video/
│   └── demo.mp4                 ← 實機展示與導讀影片
├── src/                         ← 板子端程式
│   ├── main.py                  ← 主程式
│   ├── mqtt_saver.py            ← MQTT 訂閱抓取 與 CSV 存檔
│   ├── mqtt_config.py           ← MQTT 設定檔範本
│   ├── pyproject.toml
│   └── uv.lock
├── esp32/                       ← 板子端程式
│   ├── main.py                  ← 主程式
│   ├── wifi_connect.py          ← DHT11 感測、RGB LED 控制與 MQTT 發布
│   └── wifi_config.py           ← Wi-Fi 與 MQTT設定檔
├── node-red/
│   └── flow.json                ← Node-RED 匯出之流程與 Dashboard 設定
└── docs/
    ├── exploded_view.png        ← 裝置設備爆炸圖
    ├── architecture.png         ← 系統與網路架構圖
    └── topics.md                ← MQTT Topic 與失效處理規劃表

3. 硬體清單與接線表

硬體清單 :
    元件名稱    | 型號 / 規格 |  數量 |  用途
微控制器開發板  |  ESP32      |  1   |  感測資料讀取、LED 控制與 Wi-Fi/MQTT 通訊
溫濕度感測器    |  DHT11      |  1   |  量測室內即時溫度與相對濕度
三色狀態指示燈  | RGB LED     |  1   |  依據溫濕度門檻顯示正常／閃爍／恆亮告警
麵包板與跳線    |麵包板、杜邦線|1/若干 |  電路連接與固定
供電線材        |USB 5V 傳輸線|  1   |  開發板供電與燒錄

接線對照表:
    元件     |元件腳位 |  腳位	  | 工作電壓  | 備註
DHT11	    |  DATA	 |  GPIO 4	 |   3.3V	|    溫濕度訊號輸入
RGB LED（紅）|	R	  | GPIO 16	 |   3.3V	|   >25°C 閃爍、>30°C 恆亮
RGB LED（綠）|	G	  | GPIO 17	 |   3.3V	|    溫濕度皆正常時恆亮
RGB LED（藍）|  B     | GPIO 18  |   3.3V   |    >50% 閃爍、>65% 恆亮

4. 系統架構圖、裝置爆炸圖
    ![裝置爆炸圖](docs/exploded_view.png)
    ![系統架構圖](docs/architecture.png)

5. MQTT Topic 規劃表
    Broker：mqtt.clearsky.idv.tw（ESP32 與電腦端使用 Port 8883 、 SSL/TLS 加密；Node-RED 使用 Port 1883）
    Topic :D1546627/aita/esp32/dht11 
    方向 : ESP32 → Broker → Node-RED / 電腦端 Python Payload 
    範例 :{"temp": 26, "hum": 60}
    QoS : 發布：0 / 訂閱：2
    Retain : 否 (`False`)
    說明 : 每 0.5 秒上報即時溫度 (°C) 與相對濕度 (%)

6. 安裝與執行步驟

步驟一：設定並執行 ESP32 板子端
    1.將 esp32/wifi_config.py 填入實際的 Wi-Fi 與 MQTT 帳密。

    2.使用 Thonny IDE 將 wifi_config.py 與 esp32/main.py 上傳至 ESP32 並執行。

    3.確認終端機顯示 Wi-Fi IP 與 MQTT 已連線，且持續印出 Publish 訊息。

步驟二：執行電腦端 Python CLI（使用 uv）

    1.將 src/mqtt_config.example.py 複製並重新命名為 src/mqtt_config.py，填入實際的 MQTT 帳密。

    2.開啟終端機進入 src/ 目錄，同步環境並啟動程式：
        cd src
        uv sync
        uv run main.py

    3.依畫面提示輸入溫度門檻、濕度門檻與抓取筆數，程式會自動訂閱資料、即時顯示告警狀態、寫入 sensor_history.csv，最後印出平均溫濕度統計。

步驟三：匯入並開啟 Node-RED Dashboard
    1.啟動本地端 Node-RED，點擊右上角選單 → Import，匯入 node-red/flow.json。

    2.確認 MQTT Broker 節點設定無誤後點擊 Deploy。

    3.開啟瀏覽器前往 http://localhost:1880/，即可檢視即時溫濕度儀表（Gauge）與歷史趨勢折線圖（Chart）。

7. 已知問題與未來工作
    已知問題：
        1.DHT11 解析度為整數（1°C / 1%）且採樣反應速度較慢。

        2.目前為單向感測與告警，尚未實作從網頁遠端關閉警示燈的功能。
    未來工作：
        1.升級為 DHT22 感測器。
        2.增加其他能監測空氣品質的感測器。
        3.增加螢幕使其能直接顯示當前環境狀態。

8. 參考資料與 AI 使用聲明
    參考資料：
        老師的簡報
        MicroPython 官方硬體與網路文件
    AI 工具使用聲明 : 
        使用工具  : Gemini
        使用部分  : src的模組規劃、MQTT資料抓取、uv 除錯、README及topic範例、爆炸圖演示、程式及github除錯
        修正部分  : 將生成內容修改成自己想要的樣子
