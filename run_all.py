import os, sys, subprocess, time
PY = sys.executable
PROCESSES=[
    ("Data Manager",[PY,"data_manager/manager.py"]),
    ("Relay Controller",[PY,"emulators/relays/relay_controller.py"]),
    ("DHT Emulator",[PY,"emulators/sensors/dht_emulator.py"]),
    ("Light Emulator",[PY,"emulators/sensors/light_emulator.py"]),
    ("Flask GUI",[PY,"gui/app.py"]),
]
def main():
    procs=[]
    try:
        for name,cmd in PROCESSES:
            print(f"[RUN] {name}: {' '.join(cmd)}")
            p=subprocess.Popen(cmd); procs.append((name,p)); time.sleep(0.5)
        print("\nAll processes started. Ctrl+C to stop.\n")
        while True: time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping...")
        for name,p in procs:
            try: p.terminate()
            except: pass
        for name,p in procs:
            try: p.wait(timeout=5)
            except: 
                try: p.kill()
                except: pass
        print("Done.")
if __name__=="__main__": main()
