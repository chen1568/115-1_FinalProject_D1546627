import dht,network,time,machine,json
from umqtt.simple import MQTTClient
import wifi_config as config
from machine import Pin

DHT_Pin = 4
r = Pin(16,Pin.OUT)
g = Pin(17,Pin.OUT)
b = Pin(18,Pin.OUT)
interval = 0.5

r.value(0)
g.value(0)
b.value(0)
sensor = dht.DHT11(Pin(DHT_Pin))



def wifi_connect():
    station = network.WLAN(network.STA_IF)
    station.active(True)
    if not station.isconnected():
        station.connect(config.WIFI_SSID,config.WIFI_PASS)
        for _ in range(20):
            if station.isconnected():
                break
            time.sleep(1)
    if not station.isconnected():
        raise RuntimeError("wifi connect failed")
    print("wifi IP:",station.ifconfig()[0])
    
def mqtt_connect():
    c = MQTTClient(config.STUDENT_ID.encode(),config.BROKER_ADDR,
                   port=config.BROKER_PORT,user=config.MQTT_USER,
                   password=config.MQTT_PASS,keepalive=60,
                   ssl=True,
                   ssl_params={"server_hostname": config.BROKER_ADDR})
    c.connect()
    print("MQTT connected:",config.BROKER_ADDR)
    return c

def light(temp,hum):
    no_r = 0
    no_b = 0
    if temp>25:
        if temp>30:
            r.value(1)
        else:
            r.value(1)
            time.sleep(1)
            r.value(0)
    else:
        no_r = 1
        r.value(0)
    if hum>50:
        if hum>65:
            b.value(1)
        else:
            b.value(1)
            time.sleep(1)
            b.value(0)
    else:
        no_b = 1
        b.value(0)
        
    if no_r and no_b:
        g.value(1)
    else:
        g.value(0)    
            
def main():
    wifi_connect()
    client = mqtt_connect()
    topic = config.TOPIC.encode()
    count = 0
    while True:
        try:
            sensor.measure()
            temp = sensor.temperature()
            hum = sensor.humidity()
        except OSError as error:
            print("DHT11 read error",error)
            time.sleep(2)
            continue
        payload = json.dumps({"temp": temp,"hum": hum})
        light(temp,hum)
        try:
            client.publish(topic,payload)
            if count%5==0:
                print("Publish:", payload)
            count += 1
        except OSError as error:
            print("MQTT error, reconnecting:",error)
            try:
                client.disconnect()
            except Exception:
                pass
            time.sleep(5)
            try:
                wifi_connect()
                client = mqtt_connect()
            except Exception as re_error:
                print("Reconnect failed",re_error)
        time.sleep(interval)

if __name__ == "__main__":
    main()
