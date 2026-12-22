"""Interactive Mini console. Opening a port never arms the robot."""
import argparse
import queue
import socket
import threading
import time

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("port", help="COM4 or wifi")
    parser.add_argument("log", help="new CSV file")
    args = parser.parse_args()
    wifi = args.port == "wifi"
    if wifi:
        link = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        link.bind(("",4211))
        link.settimeout(0.1)
        def read():
            try:
                data, peer = link.recvfrom(128)
                return data if peer == ("192.168.4.1",4210) else b""
            except socket.timeout:
                return b""
        def send(data):
            link.sendto(data, ("192.168.4.1",4210))
    else:
        import serial
        link = serial.Serial(args.port,115200,timeout=0.1,write_timeout=0.1)
        read = link.readline
        def send(data):
            link.write(data+b"\n")

    commands = queue.Queue()
    def keyboard():
        try:
            while True:
                commands.put((time.monotonic(),input().strip()))
        except EOFError:
            commands.put((time.monotonic(),"quit"))

    with link, open(args.log,"x",encoding="utf-8") as log:
        log.write("host_s,ms,state,challenge,roll,pitch,axes,oe,pack_mV,tilt_ok,command\n")
        threading.Thread(target=keyboard,daemon=True).start()
        print("arm / neutral / jog 0 + / jog 0 - / stand / sit / lie / stop / quit")
        last_token = previous = ""
        pending = None
        armed = False
        last_rx = time.monotonic()
        try:
            while True:
                data = read().decode("ascii","ignore").strip()
                now = time.monotonic()
                while not commands.empty():
                    pending = commands.get_nowait()
                    if pending[1] in ("stop","quit"):
                        send(b"stop")
                        armed = False
                        if pending[1]=="quit":
                            return
                        pending = None
                if now-last_rx>0.18:
                    pending = None
                    if armed:
                        send(b"stop")
                        armed = False
                fields = data.split(",")
                if len(fields)!=9:
                    if data.startswith("AP password:") and not wifi:
                        print(data)
                    continue
                last_rx = now
                state,token = fields[1:3]
                if previous != state:
                    print(data)
                    previous = state
                if state!="ACTIVE":
                    armed = False
                cmd = ""
                if token!="00000000" and token!=last_token:
                    last_token=token
                    if pending:
                        stamp,requested=pending
                        pending=None
                        if now-stamp<0.18 and ((requested=="arm" and state=="SAFE") or
                                              (armed and requested!="arm")):
                            cmd=requested
                    if not cmd and armed:
                        cmd="hold"
                    if cmd:
                        send((token+" "+cmd).encode("ascii"))
                        armed=True
                log.write(f"{now:.3f},{data},{cmd.replace(',', '_')}\n")
                log.flush()
        finally:
            send(b"stop")

if __name__=="__main__":
    main()
