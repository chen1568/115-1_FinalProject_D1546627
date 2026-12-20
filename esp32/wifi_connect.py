import dht,network,time,machine,ubinascii,json
from machine import Pin,time_pulse_us
from umqtt.simple import MQTTClient

student_id = "D1546627"
wifi_SSID = "OVOb"
wifi_PASS = "966750381"
broker_addr = "mqtt.clearsky.idv.tw"
broker_port = 8883
mqtt_user = 'aita'
mqtt_pw = 'AITAb109'
client_id = student_id.encode()
topic = (student_id + "/aita/esp32/dht11").encode()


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
        station.connect(wifi_SSID,wifi_PASS)
        for _ in range(20):
            if station.isconnected():
                break
            time.sleep(1)
    if not station.isconnected():
        raise RuntimeError("wifi connect failed")
    print("wifi IP:",station.ifconfig()[0])
    
def mqtt_connect():
    c = MQTTClient(client_id, broker_addr, port=broker_port,
                   user=mqtt_user, password=mqtt_pw, keepalive=60,
                   ssl=True, ssl_params={"server_hostname": broker_addr})
    c.connect()
    print("MQTT connected:",broker_addr)
    return c

def light(t,h):
    no_r = 0
    no_b = 0
    if t>25:
        if t>30:
            r.value(1)
        else:
            r.value(1)
            time.sleep(1)
            r.value(0)
    else:
        no_r = 1
        r.value(0)
    if h>50:
        if h>65:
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
    count = 0
    while True:
        try:
            sensor.measure()
            t = sensor.temperature()
            h = sensor.humidity()
        except OSError as e:
            print("DHT11 read error",e)
            time.sleep(2)
            continue
        payload = json.dumps({"sid": student_id,"temp": t,"hum": h})
        light(t,h)
        try:
            client.publish(topic,payload)
            if count%5==0:
                print("Publish:",payload)
            count += 1
        except OSError as e:
            print("MQTT error, reconnecting:",e)
            try:
                client.disconnect()
            except Exception:
                pass
            time.sleep(5)
            try:
                wifi_connect()
                client = mqtt_connect()
            except Exception as e2:
                print("Reconnect failed",e2)
        time.sleep(interval)

if __name__ == "__main__":
    main()
