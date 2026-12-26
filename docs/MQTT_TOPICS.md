# MQTT Topic Dictionary / Dicionário de Tópicos MQTT

Complete MQTT topic map shared across the **Edge Master (`raspberry-pi-4`)** and **Cloud Hub (`oracle-iot`)** via the bidirectional Mosquitto bridge (`topic # both 0`).

---

## 1. Host & Server Telemetry

| Topic | Producer | Payload Example | Notes |
| :--- | :--- | :--- | :--- |
| `rpi4/status/ip` | RPi 4 monitor | `"<RPI4_LAN_IP>"` | Active LAN IP |
| `rpi4/status/cpu` | RPi 4 monitor | `"19.9"` | CPU utilization (%) |
| `rpi4/status/temp` | RPi 4 monitor | `"48.7"` | SoC temperature (°C) |
| `rpi4/status/mem` | RPi 4 monitor | `"38.3%"` | RAM usage |
| `rpi4/status/disk` | RPi 4 monitor | `"12%"` | Root partition usage |
| `rpi3/status/{ip,cpu,temp,mem,disk}` | RPi 3 slave | Same schema as `rpi4` | Secondary lab node |
| `oracle/status/{ip,cpu,mem,disk,uptime}` | `oracle_status.py` | `cpu: "0.7"`, `uptime: "241.7"` | Differential `/proc/stat` CPU & total hours |

## 2. Workshop Lighting, Relays & Sensors (`tuya2mqtt` + `ESP32 RainMaker`)

| Topic | Direction | Payload / Schema | Notes |
| :--- | :---: | :--- | :--- |
| `tuya2mqtt/extra/device/active` | Edge → Dashboards | JSON `{ name, dps, ... }` | Real-time Tuya DP state updates (DP 20 lamps, DP 1 relays, Smart Meter, climate, PIR) |
| `tuya2mqtt/extra/device/passive` | Edge → Dashboards | JSON | Low-power / deep-sleep Tuya battery sensor packets |
| `tuya2mqtt/extra/daemon/snapshot` | Edge → Dashboards | JSON | Initial snapshot on reconnect (`STANDBY` / `DEEP SLEEP`) |
| `tuya2mqtt/intro/device/set` | Dashboards → Tuya | JSON `{ id/name, dps }` | Command channel for lighting, relays, and `ALL LIGHTS OFF` |
| `home_lab/ch{1..8}/set` | Dashboards → ESP32 | `"ON"` / `"OFF"` | ESP RainMaker 8-channel mezzanine relay command |
| `home_lab/ch{1..8}/status` | ESP32 → HA / Dash | `"ON"` / `"OFF"` | State confirmation topic |
| `home_lab/sensor/{temperature,humidity,pressure,light}` | ESP32 → Dashboards | Numeric strings | BMP280 + DHT11 + LDR environmental telemetry |
| `home_lab/smart_meter` | Node-RED Edge → HA | `{"voltage": 124.9, "current": 1.56, "power": 146.6}` | Decoded AC mains power metrics for Home Assistant & CYD |

## 3. Cameras & Hybrid PTZ Control

| Topic | Direction | Payload | Safety Rule |
| :--- | :---: | :--- | :--- |
| `home_lab/cam/wd1/ptz` | Oracle → RPi 4 | `"left"`, `"right"`, `"up"`, `"down"`, `"stop"` | `retain: false`; RPi 4 ignores retained messages |
| `home_lab/cam/wd2/ptz` | Oracle → RPi 4 | `"left"`, `"right"`, `"up"`, `"down"`, `"stop"` | `retain: false`; WS-UsernameToken ONVIF `RelativeMove` |
| `home_lab/cam/wd3/ptz` | Oracle → RPi 4 | `"0"`, `"1"`, `"2"`, `"4"`, `"6"` | `retain: false`; strict string allowlist before CGI call |
| `home_lab/cam/xiao_s3/status` | XIAO ESP32-S3 → Oracle | JSON status | Camera link & telemetry state |
| `home_lab/cam/xiao_s3/cmd` | Oracle → XIAO ESP32-S3 | JSON / string command | Remote capture / stream commands |

## 4. CYD 2.8" Console & Mini Mobile Robot (AGV)

| Topic | Scope | Notes |
| :--- | :--- | :--- |
| `home_lab/cyd/light/+`, `home_lab/cyd/cmd/light/+` | CYD ↔ Node-RED | Translated Tuya lighting state and touch commands |
| `home_lab/cyd/printer/#`, `home_lab/cyd/sensor/#`, `home_lab/cyd/wifi_rssi`, `home_lab/cyd/status` | CYD ↔ Node-RED | OctoPrint progress, sensors, and display health |
| `agv/control/{move,speed,mode,led}` | Dashboard → AGV | Teleoperation and mode selection |
| `agv/sensor/{ultrasonic,ir_left,ir_right}`, `agv/status/battery` | AGV → Dashboard | Obstacle avoidance & battery telemetry |
| `agv/pid/{kp,kd,ki,balance}` | Dashboard ↔ AGV | Live closed-loop PID tuning |
