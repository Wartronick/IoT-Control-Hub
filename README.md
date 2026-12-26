<div align="center">

# IoT Control Hub

**Hybrid Edge + Cloud Industrial IoT Automation, Telemetry & Control Platform (Node-RED · Mosquitto MQTT · Go2RTC · Home Assistant · Tailscale)**

[![Platform: Raspberry Pi 4 + Oracle Cloud](https://img.shields.io/badge/Architecture-RPi%204%20Edge%20%2B%20Oracle%20Cloud-c51a4a.svg)](#architecture--data-flow)
[![Engine: Node-RED](https://img.shields.io/badge/Orchestration-Node--RED%20(177%20%2B%2096%20nodes)-8f0000.svg)](#flow-architecture--node-inventory)
[![Broker: Mosquitto MQTT](https://img.shields.io/badge/Messaging-Mosquitto%20MQTT%20Bridge-3c5280.svg)](docs/MQTT_TOPICS.md)
[![Video: Go2RTC WebRTC](https://img.shields.io/badge/Streaming-Go2RTC%20WebRTC%20%2F%20MJPEG-0e7490.svg)](#camera-streaming--hybrid-ptz-control)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**English** | [**Português (BR)**](README.pt-BR.md)

</div>

---

<p align="center">
  <img src="docs/images/dashboard_overview.png" alt="IoT Control Hub — Full HD Node-RED Dashboard Overview (Server Metrics & Workshop Equipment Status)" width="100%" />
</p>

## Overview

**IoT Control Hub** is the central IIoT orchestration, telemetry, and remote-control backbone of **Wartronick Lab**, engineered around a **hybrid Edge-First + Cloud Mirror architecture** linking a local **Raspberry Pi 4 Model B** master node and a 24/7 **Oracle Cloud** instance through a bidirectional **Mosquitto MQTT bridge** over **Tailscale VPN**.

The system unifies heterogeneous workshop protocols — **Tuya Local (`tuya2mqtt`)**, **ESP32 RainMaker + Local MQTT** ([W-LAB Smart Controller](https://github.com/Wartronick/W-LAB-Smart-Controller)), **Home Assistant**, **OctoPrint** (Creality Ender-3 A & B), **ONVIF / HTTP CGI PTZ IP cameras** (`Go2RTC`), **OpenWeatherMap**, an embedded **ESP32 CYD 2.8" touch console**, a **XIAO ESP32-S3 camera node**, and a **Mini Mobile Robot (AGV)** — into a locked 24-column Full HD (`1920×1080`) dark-theme web control interface.

---

## Dashboard & System Gallery

| Full HD Control Dashboard — Weather, 3D Printers & PTZ | CYD 2.8" ESP32 Live Simulator (`3×2` Grid — All 6 Pages) |
| :---: | :---: |
| <img src="docs/images/dashboard_weather_printers_ptz.png" alt="Curitiba Weather, Ender-3 A/B OctoPrint Telemetry, and Watch-Dog PTZ Bar" width="100%" /> | <img src="docs/images/dashboard_cyd_simulator.png" alt="CYD 2.8-inch ESP32 Live Simulator All 6 Display Pages" width="100%" /> |
| *Curitiba live weather + 4-day forecast, OctoPrint Ender-3 A/B status, and Watch-Dog 1–3 with deterministic STEP PTZ controls.* | *Simultaneous 6-page live web mirror of the ESP32-2432S028 CYD touch console (Clock, Lights, Mezzanine Relays, Sensors, Printers, Server Status).* |

| Node-RED Flow Editor — `Workshop Panel` Pipeline | Node-RED Flow Editor — `Server Metrics` & Heartbeat |
| :---: | :---: |
| <img src="docs/images/nodered_flow_workshop_panel.png" alt="Node-RED Flow Editor Workshop Panel Pipeline" width="100%" /> | <img src="docs/images/nodered_flow_server_metrics.png" alt="Node-RED Flow Editor Server Metrics and Heartbeat Watchdog" width="100%" /> |
| *Tuya Active/Passive/Snapshot + RainMaker MQTT ingestion, regex Device Router, protocol decoders, grid builder, and command publisher.* | *RPi 3, RPi 4, and Oracle Cloud MQTT ingestion with 15 s heartbeat watchdog (`ONLINE`/`STALE`/`OFFLINE`) and global dark-theme CSS.* |

| Home Assistant Companion Dashboard | Live Mosquitto MQTT Topic Tree & Edge Master Hardware |
| :---: | :---: |
| <img src="docs/images/home_assistant_companion.png" alt="Home Assistant Wartronick Lab Synchronized View" width="100%" /> | <img src="docs/images/mqtt_explorer_broker.png" alt="MQTT Explorer Topic Hierarchy" width="100%" /> |
| *Companion Home Assistant UI synchronized via Mosquitto MQTT (`home_lab/smart_meter`, lighting, RainMaker CH1–CH8, and Ender-3 feeds).* | *Real-time broker inspection showing `tuya2mqtt/#`, `home_lab/sensor/#`, `home_lab/ch1..8`, and `rpi4/status/#`.* |

<p align="center">
  <img src="docs/images/rpi4_edge_hardware.jpg" alt="Raspberry Pi 4 Edge Master in Custom 3D-Printed OLED Enclosure" width="38%" />
  <br />
  <em>Raspberry Pi 4 Model B Edge Master inside its custom 3D-printed OLED telemetry enclosure running the full Docker stack.</em>
</p>

---

## Architecture & Data Flow

The platform follows an **Edge-First + Cloud Mirror** design principle:
- **Zero Internet Dependency on LAN:** All lighting, power relays, smart-meter decoding, OctoPrint polling, local PTZ actuation, CYD console translation, and AGV control run locally on the **Raspberry Pi 4 Edge Master**.
- **24/7 Cloud Accessibility:** The **Oracle Cloud Hub** (`VM.Standard.E2.1.Micro`) mirrors telemetry in real time via a bidirectional Mosquitto bridge over Tailscale and dispatches validated remote commands (relays, lights, and camera PTZ steps) back to the Edge Master.

```mermaid
flowchart LR
    subgraph LAN["Workshop LAN (192.168.x.0/24)"]
        TUYA["Tuya Devices (Wi-Fi)"]
        RM["ESP32 RainMaker Hub (CH1-CH8 + Sensors)"]
        PRN["Ender-3 A & B (OctoPrint)"]
        CAM1["Watch-Dog 1 (YooSee ONVIF)"]
        CAM2["Watch-Dog 2 (Tapo C200 ONVIF)"]
        CAM3["Watch-Dog 3 (HTTP CGI)"]
        CYD["CYD 2.8 ESP32 Touch Display"]
        AGV["Mini Mobile Robot (AGV)"]
    end

    subgraph RPI4["Edge Master — Raspberry Pi 4"]
        T2M["tuya2mqtt (:8373)"]
        MOSQ_RPI["Mosquitto Edge (:1883)"]
        HA["Home Assistant (:8123)"]
        GO2RTC["Go2RTC (:1984 WebRTC/MJPEG)"]
        NR_RPI["Node-RED Edge (:1880/ui · 177 nodes)"]
    end

    subgraph ORACLE["Cloud Hub — Oracle Cloud VM"]
        OST["oracle_status.py (/proc/stat)"]
        MOSQ_ORA["Mosquitto Cloud (:1883/:9001)"]
        NR_ORA["Node-RED Cloud (:1880/ui · 96 nodes)"]
    end

    TUYA <--> T2M <--> MOSQ_RPI
    RM <--> MOSQ_RPI
    CYD <--> MOSQ_RPI
    AGV <--> MOSQ_RPI
    PRN <--> NR_RPI
    CAM1 & CAM2 & CAM3 --> GO2RTC
    NR_RPI -->|"Deterministic STEP PTZ (ONVIF / CGI)"| CAM1 & CAM2 & CAM3
    MOSQ_RPI <-->|"home_lab/smart_meter + states"| HA
    NR_RPI <--> MOSQ_RPI

    MOSQ_RPI <-->|"Bidirectional MQTT Bridge (Tailscale VPN)"| MOSQ_ORA
    OST --> MOSQ_ORA
    NR_ORA <--> MOSQ_ORA
    NR_ORA -.->|"WebRTC / MJPEG Streams"| GO2RTC
```

---

## Service Stack Inventory

### Edge Master (`raspberry-pi-4` · Debian 13 aarch64 · 4 GB RAM)
| Service / Container | Image / Port | Role |
| :--- | :--- | :--- |
| `nodered` | `nodered/node-red:latest` (`:1880`) | Primary automation flows (`177` nodes), Dashboard v1 (`3.6.6`), Tuya/RainMaker/Smart Meter decoders, local PTZ drivers, CYD 6-page simulator, AGV control |
| `mosquitto` | `eclipse-mosquitto` (`:1883`) | Local MQTT broker with persistent `bridge-to-oracle` (`topic # both 0`) |
| `go2rtc` | `alexxit/go2rtc` (`:1984`) | Low-latency WebRTC (H.264/RTSP) & MJPEG proxy for Watch-Dog IP cameras and OctoPrint webcams |
| `homeassistant` | `ghcr.io/home-assistant/home-assistant:stable` (`:8123`) | Smart home state engine & companion dashboard consuming `home_lab/smart_meter` and MQTT relays |
| `tuya2mqtt` | `3735943886/tuya2mqtt:latest` (`:8373`) | Local LAN bridge translating Tuya DPs (`active`, `passive`, `snapshot`, `set`) to MQTT |
| `portainer` | `portainer/portainer-ce:latest` | Docker stack monitoring and container lifecycle management |

### Cloud Hub (`oracle-iot` · Ubuntu 24.04 x86_64 · 952 MB RAM)
| Service / Unit | Type / Port | Role |
| :--- | :--- | :--- |
| `nodered` | Docker (`:1880`) | Mirrored Full HD remote dashboard (`96` nodes) + validated Cloud→Edge PTZ publisher + XIAO ESP32-S3 camera UI |
| `mosquitto_broker` | Docker (`:1883`, `:9001` WS) | Cloud MQTT broker aggregating VM telemetry and bridging to the Edge Master |
| `oracle-status.service` | `systemd` (`scripts/oracle_status.py`) | Real host metrics (`oracle/status/{ip,cpu,mem,disk,uptime}` every `5.0 s`) |

---

## Flow Architecture & Node Inventory

### 1. Edge Master Flows ([`flows/rpi4_edge_flows.json`](flows/rpi4_edge_flows.json) — 177 Nodes, 7 Flow Tabs, 2 UI Tabs)
| Tab | Nodes | Responsibility |
| :--- | :---: | :--- |
| **Server Metrics** | 24 | Host heartbeat watchdog (`< 35 s` `ONLINE`, `35–90 s` `STALE`, `> 90 s` `OFFLINE`), RPi 3 / RPi 4 / Oracle Cloud cards, 24h daily uptime cycle (`America/Sao_Paulo`) |
| **Workshop Panel** | 18 | Unified 3-section `Equipment Status` grid (8 Tuya lamps/relays + `ALL LIGHTS OFF`, 8 ESP RainMaker channels, 11 Smart Meter / climate / PIR security cards) + dual-output `Energy Decoder` feeding Home Assistant |
| **Weather** | 7 | OpenWeatherMap REST poller (5-min interval + boot trigger) with current conditions, feels-like, wind, pressure, sunrise/sunset, and 4-day forecast |
| **3D Printers** | 16 | OctoPrint `/api/job` & `/api/printer` polling (`5 s`, `4000 ms` timeout, dedicated `catch` guards) for Ender-3 A & B with automatic LAN ↔ Tailscale webcam URL routing |
| **Lab Cameras** | 15 | Watch-Dog 1–3 Go2RTC WebRTC/MJPEG embed cards + local deterministic STEP PTZ drivers (ONVIF + CGI) + Cloud MQTT PTZ listeners (`retain: false`) |
| **CYD Workshop Panel** | 25 | Complete backend bridge for the ESP32-2432S028 CYD 2.8" touch console + simultaneous `3×2` 6-page live web simulator on the main dashboard |
| **AGV Dashboard Pro** | 43 | Dedicated `MINI MOBILE ROBOT` UI tab (6 groups: `SENSORS`, `MANUAL CONTROL`, `JOYSTICK`, `MODES`, `CONTROLS`, `FPV`) with scoped CSS isolation |

### 2. Cloud Hub Flows ([`flows/oracle_cloud_flows.json`](flows/oracle_cloud_flows.json) — 96 Nodes, 6 Flow Tabs, 2 UI Tabs)
Mirrors **Server Metrics**, **Workshop Panel**, **Weather**, **3D Printers**, and **Lab Cameras** (with `PTZ MQTT Guard` forwarding validated commands over MQTT to RPi 4), plus a dedicated **XIAO ESP32S3** tab (`home_lab/cam/xiao_s3/{status,cmd}`).

---

## Dashboard Grid Layout (Full HD `1920×1080`)

Both Node-RED instances use a locked **24-column symmetric layout** (`sx=66`, `sy=44`, `gx=8`, `gy=8`, `.masonry-container { max-width: 1790px }`) with responsive fallback below `1789px`:

| Row | Columns (`24`) | Height | Widgets |
| :--- | :---: | :---: | :--- |
| **Row 1** | `8 + 8 + 8` | `6` | `RPi 3`, `RPi 4`, `Oracle Cloud` (total uptime + 24h cycle progress) |
| **Row 2** | `24` | `10` | `Workshop Equipment Status` (Tuya + RainMaker + Smart Meter/Sensors + `ALL LIGHTS OFF`) |
| **Row 3** | `8 + 8 + 8` | `10` | `Curitiba Weather`, `Ender-3 A`, `Ender-3 B` |
| **Row 4** | `8 + 8 + 8` | `8` | `Watch-Dog 1`, `Watch-Dog 2`, `Watch-Dog 3` (16:9 stream + slim `28 px` PTZ bar) |
| **Row 5** *(Edge only)* | `24` | `11` | `CYD 2.8" Display` — all 6 console screens rendered simultaneously in a `3×2` grid |

---

## Camera Streaming & Hybrid PTZ Control

### Low-Latency Stream Migration (`MSE → WebRTC / MJPEG`)
Replacing Go2RTC MSE (`&mode=mse`) with native WebRTC (`&mode=webrtc` for H.264 RTSP Watch-Dog 1 & 2) and direct MJPEG (`&mode=mjpeg` for Watch-Dog 3) eliminated multi-second browser buffering and reduced CPU spikes on the RPi 4.

### Deterministic Short-Pulse (`STEP`) PTZ Drivers
All cameras enforce timed short-step pulses + explicit **Stop (`■`)** to prevent mechanical end-stop collisions:

| Camera | Protocol / Hardware | Strategy |
| :--- | :--- | :--- |
| **Watch-Dog 1** | YooSee / gSOAP ONVIF (`:5000/onvif/ptz_service`) | `<tptz:ContinuousMove>` (`±0.6` on `IPCProfilesToken0`) followed by zero-velocity `(0, 0)` stop after `300 ms` (hardware closes socket on `Stop`) |
| **Watch-Dog 2** | TP-Link Tapo C200 (`:2020/onvif/service`) | Pure-JS **WS-UsernameToken PasswordDigest** (`SHA-1(Nonce + Created + Password)`) inside Node-RED + atomic `<tptz:RelativeMove>` (`±0.05`, inverted X-axis compensated) & `<tptz:Stop>` |
| **Watch-Dog 3** | Foscam-compatible HTTP CGI (`:81/decoder_control.cgi`) | HTTP GET directional command (`0`/`2`/`4`/`6`) followed automatically by `command=1` (stop) after `250 ms` |

**Cloud → Edge PTZ Safety:** Oracle publishes to `home_lab/cam/wd{1,2,3}/ptz` with `retain: false` and allowlist validation; RPi 4 listeners drop any retained messages (`if (msg.retain) return null;`) and validate command strings strictly to prevent accidental motor runs on broker reconnect.

---

## Key Engineering Fixes & Lessons Learned

1. **Node.js v24 Docker Bridge `ETIMEDOUT` (`Happy Eyeballs` Fix):**
   - *Symptom:* `Fetch OpenWeatherMap` timed out on boot (`ETIMEDOUT` IPv4 + `ENETUNREACH` IPv6) inside the Node-RED container while `curl` returned `HTTP 200`.
   - *Root Cause:* Node.js v24 defaults `autoSelectFamily = true` with a `250 ms` attempt timeout; when TCP RTT over the workshop link exceeded `250 ms` and the Docker bridge had no IPv6 route, Node aborted the handshake prematurely.
   - *Permanent Fix ([`config/nodered/settings.js`](config/nodered/settings.js)):*
     ```javascript
     const _net = require("net");
     if (typeof _net.setDefaultAutoSelectFamily === "function") {
         _net.setDefaultAutoSelectFamily(false);
     }
     require("dns").setDefaultResultOrder("ipv4first");
     ```
2. **True Host CPU Telemetry on Oracle Cloud ([`scripts/oracle_status.py`](scripts/oracle_status.py)):**
   - Replaced `os.getloadavg()` approximation with differential `/proc/stat` tick deltas (`idle + iowait` vs. total over `5.0 s`) and `MemAvailable` from `/proc/meminfo` for accurate `0.0%–100.0%` CPU and memory reporting.
3. **Scoped CSS Isolation for Multi-Tab Dashboards:**
   - Global transparent card rules use `.nr-dashboard-cardpanel:not(:has(> .nr-dashboard-cardtitle))` so the custom dark theme on `Wartronick Control` does not strip native card frames from the `MINI MOBILE ROBOT` AGV tab.

---

## Repository Structure

```text
IoT-Control-Hub/
├── README.md                                  # English documentation (this file)
├── README.pt-BR.md                            # Portuguese (PT-BR) documentation
├── LICENSE                                    # MIT License
├── docs/
│   ├── MQTT_TOPICS.md                         # Complete MQTT topic dictionary & schemas
│   └── images/                                # Real dashboard, HA, MQTT & hardware visuals
├── flows/
│   ├── rpi4_edge_flows.json                   # Sanitized RPi 4 Edge Master flows (177 nodes)
│   └── oracle_cloud_flows.json                # Sanitized Oracle Cloud Hub flows (96 nodes)
├── config/
│   ├── nodered/
│   │   ├── settings.js                        # Node-RED config + Node v24 IPv4 fix
│   │   └── package.json                       # Palette dependencies
│   ├── mosquitto/
│   │   ├── mosquitto_rpi4_bridge.conf         # Edge Mosquitto + Tailscale bridge
│   │   ├── mosquitto_oracle.conf              # Cloud Mosquitto (TCP 1883 + WS 9001)
│   │   └── docker-compose.yml                 # Cloud Mosquitto Compose stack
│   └── go2rtc/
│       └── go2rtc.yaml                        # Sanitized WebRTC/MJPEG stream map
└── scripts/
    └── oracle_status.py                       # Linux host telemetry MQTT publisher
```

---

## Quick Start & Configuration

All API keys, camera passwords, and private Tailscale IPs have been replaced with explicit placeholders prior to publication. Before importing into your own environment, replace the placeholders below:

| Placeholder | Where Used | Description |
| :--- | :--- | :--- |
| `<OWM_API_KEY>`, `<LAT>`, `<LON>` | `flows/*.json` | OpenWeatherMap API key and city coordinates |
| `<OCTOPRINT_A_API_KEY>`, `<OCTOPRINT_B_API_KEY>` | `flows/*.json` | OctoPrint REST API keys |
| `<CAM_USER>`, `<CAM_PASSWORD>` | `flows/rpi4_edge_flows.json`, `config/go2rtc/go2rtc.yaml` | ONVIF / RTSP / HTTP CGI camera credentials |
| `<RPI4_LAN_IP>`, `<ENDER_A_LAN_IP>`, `<ENDER_B_LAN_IP>`, `<CAM_WD*_IP>`, `<XIAO_CAM_IP>` | `flows/*.json`, `config/go2rtc/go2rtc.yaml` | Local LAN device addresses |
| `<RPI4_TAILSCALE_IP>`, `<ORACLE_TAILSCALE_IP>`, `<RPI3_TAILSCALE_IP>`, `<ENDER_A_TAILSCALE_IP>`, `<ENDER_B_TAILSCALE_IP>` | `flows/*.json`, `config/mosquitto/mosquitto_rpi4_bridge.conf` | Tailscale mesh VPN node addresses |

1. Install palette dependencies from [`config/nodered/package.json`](config/nodered/package.json) inside your Node-RED `/data` directory (`npm install`).
2. Copy [`config/nodered/settings.js`](config/nodered/settings.js) to `/data/settings.js` (and enable `adminAuth` for exposed instances).
3. Configure Mosquitto using [`config/mosquitto/mosquitto_rpi4_bridge.conf`](config/mosquitto/mosquitto_rpi4_bridge.conf) (Edge) and [`config/mosquitto/mosquitto_oracle.conf`](config/mosquitto/mosquitto_oracle.conf) (Cloud).
4. Import `flows/rpi4_edge_flows.json` (Edge) and/or `flows/oracle_cloud_flows.json` (Cloud) via the Node-RED menu (`Import → Select a file`).
5. Optionally install [`scripts/oracle_status.py`](scripts/oracle_status.py) as a `systemd` unit (`pip install paho-mqtt`) on the Cloud VM.

---

## Related Ecosystem Projects

- [**W-LAB Smart Controller**](https://github.com/Wartronick/W-LAB-Smart-Controller) — 8-channel ESP32 RainMaker + Local MQTT hardware controller integrated directly into this hub.
- [**GPS Speedometer**](https://github.com/Wartronick/GPS-speedometer) — Edge-to-Cloud telemetry platform sharing the same Oracle Cloud VM infrastructure.
- [**Portfolio Website**](https://wartronick.duckdns.org) — Full bilingual engineering portfolio and project gallery.

---

## Author

**MSc. Alexandre Domingues (`Wartronick`)**
Ph.D. Candidate in Electrical Engineering & Industrial Informatics (CPGEI/UTFPR) · R&D Engineer (SENAI ISI Eletroquímica)
- Portfolio: [wartronick.duckdns.org](https://wartronick.duckdns.org)
- GitHub: [@Wartronick](https://github.com/Wartronick)
- Email: `alexandre.mecatronica@hotmail.com`
