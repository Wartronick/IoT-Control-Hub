#!/usr/bin/env python3
import os
import socket
import time
import paho.mqtt.client as mqtt

LOOPTIME = 5.0

try:
    from paho.mqtt.enums import CallbackAPIVersion
    mqtt_client = mqtt.Client(CallbackAPIVersion.VERSION2)
except (ImportError, AttributeError):
    mqtt_client = mqtt.Client()


def get_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def _read_cpu_times():
    """Return (idle_ticks, total_ticks) from /proc/stat aggregate cpu line."""
    with open("/proc/stat", "r") as f:
        parts = f.readline().split()
    # user, nice, system, idle, iowait, irq, softirq, steal (excludes guest/guest_nice already counted in user/nice)
    vals = [int(x) for x in parts[1:9]]
    idle = vals[3] + (vals[4] if len(vals) > 4 else 0)
    return idle, sum(vals)


def get_cpu_usage(prev_times):
    """Compute CPU usage percentage string from /proc/stat delta and return (pct_str, current_times)."""
    try:
        curr_idle, curr_total = _read_cpu_times()
        if prev_times is None:
            return "0.0", (curr_idle, curr_total)
        prev_idle, prev_total = prev_times
        total_diff = curr_total - prev_total
        idle_diff = curr_idle - prev_idle
        if total_diff <= 0:
            return "0.0", (curr_idle, curr_total)
        cpu_pct = max(0.0, min(100.0, ((total_diff - idle_diff) / total_diff) * 100.0))
        return f"{cpu_pct:.1f}", (curr_idle, curr_total)
    except Exception:
        return "0.0", prev_times


def get_mem_usage():
    try:
        mem_total = 0
        mem_avail = 0
        with open("/proc/meminfo", "r") as f:
            for line in f:
                if line.startswith("MemTotal:"):
                    mem_total = int(line.split()[1])
                elif line.startswith("MemAvailable:"):
                    mem_avail = int(line.split()[1])
                if mem_total and mem_avail:
                    break
        if mem_total > 0:
            used_pct = ((mem_total - mem_avail) / mem_total) * 100
            return f"{used_pct:.1f}%"
        return "0.0%"
    except Exception:
        return "0.0%"


def get_disk_usage():
    try:
        st = os.statvfs("/")
        total = st.f_blocks * st.f_frsize
        avail = st.f_bavail * st.f_frsize
        used = total - avail
        pct = (used / total) * 100 if total > 0 else 0
        return f"{int(round(pct))}%"
    except Exception:
        return "0%"


def get_uptime():
    try:
        with open("/proc/uptime", "r") as f:
            uptime_seconds = float(f.readline().split()[0])
            return str(round(uptime_seconds / 3600, 1))
    except Exception:
        return "0.0"


def main():
    connected = False
    while not connected:
        try:
            mqtt_client.connect("localhost", 1883, 60)
            connected = True
            print("Connected to local Oracle MQTT broker!")
        except Exception:
            time.sleep(5)

    mqtt_client.loop_start()

    _, prev_cpu_times = get_cpu_usage(None)
    time.sleep(0.5)

    try:
        while True:
            try:
                ip = get_ip()
                cpu, prev_cpu_times = get_cpu_usage(prev_cpu_times)
                mem = get_mem_usage()
                disk = get_disk_usage()
                uptime = get_uptime()

                mqtt_client.publish("oracle/status/ip", ip)
                mqtt_client.publish("oracle/status/cpu", cpu)
                mqtt_client.publish("oracle/status/mem", mem)
                mqtt_client.publish("oracle/status/disk", disk)
                mqtt_client.publish("oracle/status/uptime", uptime)
            except Exception:
                pass

            time.sleep(LOOPTIME)
    finally:
        mqtt_client.loop_stop()
        mqtt_client.disconnect()


if __name__ == "__main__":
    main()
