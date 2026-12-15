"""Приём телеметрии стенда. Пример: python log.py COM4 run001.csv"""
import argparse
import csv
import time
import serial

parser = argparse.ArgumentParser()
parser.add_argument("port")
parser.add_argument("output")
args = parser.parse_args()
with open(args.output, "x", newline="", encoding="utf-8") as file, serial.Serial(args.port, 115200, timeout=1) as port:
    writer = csv.writer(file)
    writer.writerow(["host_monotonic_s","motion_ms","oe_active","fsr_mV","ntc_mV"])
    try:
        while True:
            fields = port.readline().strip().split(b",")
            if len(fields) == 4 and all(v.isdigit() for v in fields):
                writer.writerow([time.monotonic(), *map(int, fields)])
                file.flush()
    except KeyboardInterrupt:
        pass
