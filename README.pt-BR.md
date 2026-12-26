<div align="center">

# IoT Control Hub

**Plataforma Híbrida Edge + Cloud de Automação, Telemetria e Controle IIoT (Node-RED · Mosquitto MQTT · Go2RTC · Home Assistant · Tailscale)**

[![Arquitetura: Raspberry Pi 4 + Oracle Cloud](https://img.shields.io/badge/Arquitetura-RPi%204%20Edge%20%2B%20Oracle%20Cloud-c51a4a.svg)](#arquitetura-e-fluxo-de-dados)
[![Orquestração: Node-RED](https://img.shields.io/badge/Orquestra%C3%A7%C3%A3o-Node--RED%20(177%20%2B%2096%20n%C3%B3s)-8f0000.svg)](#arquitetura-dos-fluxos-e-invent%C3%A1rio-de-n%C3%B3s)
[![Mensageria: Mosquitto MQTT](https://img.shields.io/badge/Mensageria-Mosquitto%20MQTT%20Bridge-3c5280.svg)](docs/MQTT_TOPICS.md)
[![Vídeo: Go2RTC WebRTC](https://img.shields.io/badge/Streaming-Go2RTC%20WebRTC%20%2F%20MJPEG-0e7490.svg)](#streaming-de-c%C3%A2meras-e-controle-ptz-h%C3%ADbrido)
[![Licença: MIT](https://img.shields.io/badge/Licen%C3%A7a-MIT-green.svg)](LICENSE)

[**English**](README.md) | **Português (BR)**

</div>

---

<p align="center">
  <img src="docs/images/dashboard_overview.png" alt="IoT Control Hub — Dashboard Node-RED Full HD (Métricas de Servidores e Status dos Equipamentos)" width="100%" />
</p>

## Visão Geral

O **IoT Control Hub** é a espinha dorsal de automação, telemetria IIoT e controle remoto do **Wartronick Lab**, projetado em modelo **híbrido Edge-First + Cloud Mirror** que interliga um nó mestre local (**Raspberry Pi 4 Model B**) a uma instância **Oracle Cloud** 24/7 através de uma **ponte bidirecional Mosquitto MQTT** sobre **VPN Tailscale**.

O sistema unifica protocolos heterogêneos da oficina e laboratório — **Tuya Local (`tuya2mqtt`)**, **ESP32 RainMaker + MQTT Local** ([W-LAB Smart Controller](https://github.com/Wartronick/W-LAB-Smart-Controller)), **Home Assistant**, **OctoPrint** (Creality Ender-3 A e B), **câmeras IP PTZ ONVIF / HTTP CGI** (`Go2RTC`), **OpenWeatherMap**, um console embarcado **ESP32 CYD 2.8" touch**, uma câmera **XIAO ESP32-S3** e um **Mini Mobile Robot (AGV)** — em uma interface web dark-theme simétrica de 24 colunas em Full HD (`1920×1080`).

---

## Galeria do Dashboard e Ecossistema

| Dashboard Full HD — Clima, Impressoras 3D e PTZ | Simulador Ao Vivo CYD 2.8" (`3×2` — Todas as 6 Telas) |
| :---: | :---: |
| <img src="docs/images/dashboard_weather_printers_ptz.png" alt="Clima Curitiba, Telemetria OctoPrint Ender-3 A/B e Barra PTZ Watch-Dog" width="100%" /> | <img src="docs/images/dashboard_cyd_simulator.png" alt="Simulador Ao Vivo CYD 2.8 ESP32 Todas as 6 Páginas" width="100%" /> |
| *Clima ao vivo em Curitiba + previsão de 4 dias, telemetria OctoPrint das Ender-3 A/B e Watch-Dog 1–3 com controles PTZ determinísticos em pulso curto.* | *Espelho web simultâneo das 6 telas do console touch ESP32-2432S028 (Relógio, Luzes, Relés Mezanino, Sensores, Impressoras, Servidores).* |

| Editor de Fluxos Node-RED — `Workshop Panel` | Editor de Fluxos Node-RED — `Server Metrics` & Heartbeat |
| :---: | :---: |
| <img src="docs/images/nodered_flow_workshop_panel.png" alt="Editor Node-RED Fluxo Workshop Panel" width="100%" /> | <img src="docs/images/nodered_flow_server_metrics.png" alt="Editor Node-RED Fluxo Server Metrics e Heartbeat" width="100%" /> |
| *Ingestão Tuya Active/Passive/Snapshot + RainMaker MQTT, Device Router por regex, decodificadores por protocolo, construtor da grade e saída de comandos.* | *Ingestão MQTT de RPi 3, RPi 4 e Oracle Cloud com watchdog de heartbeat a cada 15 s (`ONLINE`/`STALE`/`OFFLINE`) e tema dark global.* |

| Painel Companheiro no Home Assistant | Árvore de Tópicos MQTT em Tempo Real |
| :---: | :---: |
| <img src="docs/images/home_assistant_companion.png" alt="Home Assistant Wartronick Lab Sincronizado via MQTT" width="100%" /> | <img src="docs/images/mqtt_explorer_broker.png" alt="Hierarquia de Tópicos no MQTT Explorer" width="100%" /> |
| *Interface Home Assistant sincronizada em tempo real via Mosquitto MQTT (`home_lab/smart_meter`, iluminação, canais RainMaker CH1–CH8 e webcams das impressoras).* | *Inspeção ao vivo do broker evidenciando `tuya2mqtt/#`, `home_lab/sensor/#`, `home_lab/ch1..8` e `rpi4/status/#`.* |

<p align="center">
  <img src="docs/images/rpi4_edge_hardware.jpg" alt="Raspberry Pi 4 Edge Master em Case Impresso em 3D com Display OLED" width="38%" />
  <br />
  <em>Raspberry Pi 4 Model B Edge Master em case impresso em 3D com display OLED executando toda a pilha Docker.</em>
</p>

---

## Arquitetura e Fluxo de Dados

A infraestrutura adota o princípio **Edge-First + Cloud Mirror**:
- **Autonomia Total na Rede Local (LAN):** Iluminação, relés de bancada, decodificação do medidor de energia (Smart Meter), polling do OctoPrint, atuação PTZ local, tradução do display CYD e controle do AGV operam localmente no **Raspberry Pi 4 Edge Master**, sem depender de internet.
- **Espelhamento Remoto 24/7 na Nuvem:** O **Cloud Hub (`oracle-iot`)** recebe toda a telemetria espelhada em tempo real via ponte bidirecional Mosquitto sobre Tailscale e envia comandos validados (relés, lâmpadas e passos PTZ das câmeras) de volta à RPi 4.

```mermaid
flowchart LR
    subgraph LAN["Oficina LAN (192.168.x.0/24)"]
        TUYA["Dispositivos Tuya (Wi-Fi)"]
        RM["ESP32 RainMaker (CH1-CH8 + Sensores)"]
        PRN["Ender-3 A e B (OctoPrint)"]
        CAM1["Watch-Dog 1 (YooSee ONVIF)"]
        CAM2["Watch-Dog 2 (Tapo C200 ONVIF)"]
        CAM3["Watch-Dog 3 (HTTP CGI)"]
        CYD["CYD 2.8 ESP32 Display Touch"]
        AGV["Mini Mobile Robot (AGV)"]
    end

    subgraph RPI4["Edge Master — Raspberry Pi 4"]
        T2M["tuya2mqtt (:8373)"]
        MOSQ_RPI["Mosquitto Edge (:1883)"]
        HA["Home Assistant (:8123)"]
        GO2RTC["Go2RTC (:1984 WebRTC/MJPEG)"]
        NR_RPI["Node-RED Edge (:1880/ui · 177 nós)"]
    end

    subgraph ORACLE["Cloud Hub — Oracle Cloud VM"]
        OST["oracle_status.py (/proc/stat)"]
        MOSQ_ORA["Mosquitto Cloud (:1883/:9001)"]
        NR_ORA["Node-RED Cloud (:1880/ui · 96 nós)"]
    end

    TUYA <--> T2M <--> MOSQ_RPI
    RM <--> MOSQ_RPI
    CYD <--> MOSQ_RPI
    AGV <--> MOSQ_RPI
    PRN <--> NR_RPI
    CAM1 & CAM2 & CAM3 --> GO2RTC
    NR_RPI -->|"PTZ STEP Curto (ONVIF / CGI)"| CAM1 & CAM2 & CAM3
    MOSQ_RPI <-->|"home_lab/smart_meter + estados"| HA
    NR_RPI <--> MOSQ_RPI

    MOSQ_RPI <-->|"Ponte MQTT Bidirecional (Tailscale VPN)"| MOSQ_ORA
    OST --> MOSQ_ORA
    NR_ORA <--> MOSQ_ORA
    NR_ORA -.->|"Streams WebRTC / MJPEG"| GO2RTC
```

---

## Inventário de Serviços

### Edge Master (`raspberry-pi-4` · Debian 13 aarch64 · 4 GB RAM)
| Serviço / Container | Imagem / Porta | Papel |
| :--- | :--- | :--- |
| `nodered` | `nodered/node-red:latest` (`:1880`) | Fluxos principais (`177` nós), Dashboard v1 (`3.6.6`), parsers Tuya/RainMaker/Smart Meter, drivers PTZ locais, simulador CYD 6 telas e painel AGV |
| `mosquitto` | `eclipse-mosquitto` (`:1883`) | Broker MQTT local com ponte persistente `bridge-to-oracle` (`topic # both 0`) |
| `go2rtc` | `alexxit/go2rtc` (`:1984`) | Proxy de baixa latência WebRTC (H.264/RTSP) e MJPEG para câmeras Watch-Dog e webcams das impressoras 3D |
| `homeassistant` | `ghcr.io/home-assistant/home-assistant:stable` (`:8123`) | Núcleo de automação e painel companheiro consumindo `home_lab/smart_meter` e tópicos MQTT |
| `tuya2mqtt` | `3735943886/tuya2mqtt:latest` (`:8373`) | Ponte local LAN traduzindo DPs Tuya (`active`, `passive`, `snapshot`, `set`) para MQTT |
| `portainer` | `portainer/portainer-ce:latest` | Gerenciamento e observabilidade da pilha Docker local |

### Cloud Hub (`oracle-iot` · Ubuntu 24.04 x86_64 · 952 MB RAM)
| Serviço / Unidade | Tipo / Porta | Papel |
| :--- | :--- | :--- |
| `nodered` | Docker (`:1880`) | Dashboard remoto espelhado em Full HD (`96` nós) + publicador PTZ validado Cloud→Edge + painel da câmera XIAO ESP32-S3 |
| `mosquitto_broker` | Docker (`:1883`, `:9001` WS) | Broker MQTT na nuvem centralizando telemetria da VM e ponte com a RPi 4 |
| `oracle-status.service` | `systemd` (`scripts/oracle_status.py`) | Coleta real de métricas do host (`oracle/status/{ip,cpu,mem,disk,uptime}` a cada `5,0 s`) |

---

## Arquitetura dos Fluxos e Inventário de Nós

### 1. Fluxos Edge Master ([`flows/rpi4_edge_flows.json`](flows/rpi4_edge_flows.json) — 177 Nós, 7 Abas de Fluxo, 2 Abas de UI)
| Aba | Nós | Responsabilidade |
| :--- | :---: | :--- |
| **Server Metrics** | 24 | Monitor de heartbeat dos hosts (`< 35 s` `ONLINE`, `35–90 s` `STALE`, `> 90 s` `OFFLINE`), cards RPi 3 / RPi 4 / Oracle Cloud e ciclo diário 24h (`America/Sao_Paulo`) |
| **Workshop Panel** | 18 | Grade unificada `Equipment Status` em 3 seções (8 lâmpadas/relés Tuya + `ALL LIGHTS OFF`, 8 canais ESP RainMaker, 11 cards de Smart Meter / clima / PIR) + `Energy Decoder` com saída dupla para o Home Assistant |
| **Weather** | 7 | Consulta OpenWeatherMap (a cada 5 min + boot) com condições atuais, sensação térmica, vento, pressão, nascer/pôr do sol e previsão de 4 dias |
| **3D Printers** | 16 | Polling OctoPrint (`/api/job` e `/api/printer` a cada `5 s`, timeout `4000 ms`, nós `catch` dedicados) para Ender-3 A e B com roteamento automático de webcam LAN ↔ Tailscale |
| **Lab Cameras** | 15 | Embeds WebRTC/MJPEG do Go2RTC (Watch-Dog 1–3) + drivers locais de PTZ em passo curto (ONVIF + CGI) + listeners MQTT remotos (`retain: false`) |
| **CYD Workshop Panel** | 25 | Backend completo de tradução para o display físico ESP32-2432S028 (2.8") + simulador web ao vivo das 6 telas em grade `3×2` no rodapé |
| **AGV Dashboard Pro** | 43 | Aba dedicada `MINI MOBILE ROBOT` (6 grupos: `SENSORS`, `MANUAL CONTROL`, `JOYSTICK`, `MODES`, `CONTROLS`, `FPV`) com isolamento de CSS |

### 2. Fluxos Cloud Hub ([`flows/oracle_cloud_flows.json`](flows/oracle_cloud_flows.json) — 96 Nós, 6 Abas de Fluxo, 2 Abas de UI)
Espelha **Server Metrics**, **Workshop Panel**, **Weather**, **3D Printers** e **Lab Cameras** (com `PTZ MQTT Guard` encaminhando comandos validados via MQTT para execução na RPi 4), além da aba dedicada **XIAO ESP32S3** (`home_lab/cam/xiao_s3/{status,cmd}`).

---

## Layout em Grade Full HD (`1920×1080`)

Ambas as instâncias utilizam **grade simétrica travada em 24 colunas** (`sx=66`, `sy=44`, `gx=8`, `gy=8`, `.masonry-container { max-width: 1790px }`) com fallback responsivo abaixo de `1789px`:

| Linha | Colunas (`24`) | Altura | Widgets |
| :--- | :---: | :---: | :--- |
| **Linha 1** | `8 + 8 + 8` | `6` | `RPi 3`, `RPi 4`, `Oracle Cloud` (uptime total + barra de ciclo diário 24h) |
| **Linha 2** | `24` | `10` | `Workshop Equipment Status` (Tuya + RainMaker + Smart Meter/Sensores + `ALL LIGHTS OFF`) |
| **Linha 3** | `8 + 8 + 8` | `10` | `Curitiba Weather`, `Ender-3 A`, `Ender-3 B` |
| **Linha 4** | `8 + 8 + 8` | `8` | `Watch-Dog 1`, `Watch-Dog 2`, `Watch-Dog 3` (vídeo 16:9 + barra PTZ compacta de `28 px`) |
| **Linha 5** *(apenas Edge)* | `24` | `11` | `CYD 2.8" Display` — todas as 6 páginas exibidas simultaneamente em grid `3×2` |

---

## Streaming de Câmeras e Controle PTZ Híbrido

### Migração para Baixa Latência (`MSE → WebRTC / MJPEG`)
A substituição do modo MSE (`&mode=mse`) do Go2RTC por **WebRTC** nativo (`&mode=webrtc` em H.264/RTSP nas Watch-Dog 1 e 2) e **MJPEG** direto (`&mode=mjpeg` na Watch-Dog 3) eliminou o acúmulo de buffer multi-segundo no navegador e reduziu picos de CPU na RPi 4.

### Drivers PTZ Determinísticos (`STEP` Curto)
Todos os drivers operam exclusivamente por pulso cronometrado + botão central **Stop (`■`)**, evitando batidas nos fins de curso mecânicos:

| Câmera | Protocolo / Hardware | Estratégia |
| :--- | :--- | :--- |
| **Watch-Dog 1** | YooSee / gSOAP ONVIF (`:5000/onvif/ptz_service`) | `<tptz:ContinuousMove>` (`±0.6` em `IPCProfilesToken0`) seguido por parada em velocidade `(0, 0)` após `300 ms` (o firmware fecha o socket em `Stop`) |
| **Watch-Dog 2** | TP-Link Tapo C200 (`:2020/onvif/service`) | **WS-UsernameToken PasswordDigest** (`SHA-1(Nonce + Created + Password)`) em JavaScript puro no Node-RED + `<tptz:RelativeMove>` atômico (`±0.05`, eixo X invertido compensado) e `<tptz:Stop>` |
| **Watch-Dog 3** | Câmera HTTP CGI estilo Foscam (`:81/decoder_control.cgi`) | HTTP GET direcional (`0`/`2`/`4`/`6`) seguido automaticamente por `command=1` (stop) após `250 ms` |

**Segurança no PTZ Remoto (Cloud → Edge):** A Oracle publica em `home_lab/cam/wd{1,2,3}/ptz` com `retain: false` e validação por allowlist; os listeners da RPi 4 descartam mensagens retidas (`if (msg.retain) return null;`) e validam estritamente os comandos antes de acionar os motores.

---

## Principais Correções de Engenharia

1. **Correção do `ETIMEDOUT` no Node.js v24 em Docker Bridge (*Happy Eyeballs*):**
   - *Sintoma:* O nó `Fetch OpenWeatherMap` falhava no boot (`ETIMEDOUT` IPv4 + `ENETUNREACH` IPv6) dentro do container Node-RED, enquanto `curl` respondia `HTTP 200`.
   - *Causa Raiz:* O Node.js v24 ativa `autoSelectFamily = true` com timeout padrão de `250 ms`; como o RTT TCP da oficina superava `250 ms` e a bridge Docker não possuía rota IPv6, o Node abortava a conexão antes do handshake.
   - *Solução Permanente ([`config/nodered/settings.js`](config/nodered/settings.js)):* desativar `setDefaultAutoSelectFamily(false)` e priorizar IPv4 via `dns.setDefaultResultOrder("ipv4first")`.
2. **Telemetria Real de CPU na Oracle Cloud ([`scripts/oracle_status.py`](scripts/oracle_status.py)):**
   - Substituição de `loadavg` pelo delta real de ticks de `/proc/stat` (`idle + iowait` vs. total a cada `5,0 s`) e cálculo de RAM via `MemAvailable` (`/proc/meminfo`).
3. **Isolamento de CSS entre Abas do Dashboard:**
   - Regras globais transparentes escopadas com `.nr-dashboard-cardpanel:not(:has(> .nr-dashboard-cardtitle))`, preservando integralmente os painéis nativos da aba `MINI MOBILE ROBOT`.

---

## Implantação Rápida e Sanitização

Todas as chaves de API, coordenadas GPS, senhas de câmeras, IPs de LAN e IPs privados de Tailscale foram substituídos por placeholders explícitos (`<OWM_API_KEY>`, `<LAT>`, `<LON>`, `<OCTOPRINT_A_API_KEY>`, `<OCTOPRINT_B_API_KEY>`, `<CAM_USER>`, `<CAM_PASSWORD>`, `<*_LAN_IP>`, `<*_TAILSCALE_IP>`).

1. Instale as paletas listadas em [`config/nodered/package.json`](config/nodered/package.json) dentro do diretório `/data` do Node-RED (`npm install`).
2. Copie [`config/nodered/settings.js`](config/nodered/settings.js) para `/data/settings.js` (e habilite `adminAuth` em instâncias expostas).
3. Configure o Mosquitto com [`config/mosquitto/mosquitto_rpi4_bridge.conf`](config/mosquitto/mosquitto_rpi4_bridge.conf) (Edge) e [`config/mosquitto/mosquitto_oracle.conf`](config/mosquitto/mosquitto_oracle.conf) (Cloud).
4. Importe `flows/rpi4_edge_flows.json` (Edge) e/ou `flows/oracle_cloud_flows.json` (Cloud) pelo menu do Node-RED (`Import`).
5. Opcionalmente, execute [`scripts/oracle_status.py`](scripts/oracle_status.py) como serviço `systemd` na VM Cloud.

Consulte o dicionário completo de tópicos em [**`docs/MQTT_TOPICS.md`**](docs/MQTT_TOPICS.md).

---

## Autor

**MSc. Alexandre Domingues (`Wartronick`)**
Doutorando em Engenharia Elétrica e Informática Industrial (CPGEI/UTFPR) · Engenheiro de P&D (SENAI ISI Eletroquímica)
- Portfólio: [wartronick.duckdns.org](https://wartronick.duckdns.org)
- GitHub: [@Wartronick](https://github.com/Wartronick)
- E-mail: `alexandre.mecatronica@hotmail.com`
