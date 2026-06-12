import psutil
import subprocess
import time
import sys
import json
import os

DATA_FILE = "data.json"
authorized_apps = set()

def get_blacklist():
    # Safely load the blacklist dynamically from the JSON file
    try:
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
                return data.get("settings", {}).get("blacklist", [])
    except Exception:
        pass
    return [] # Fail safe if file is being written to

def monitor_system():
    print("🚀 Dynamic Focus Watchdog Active. Monitoring system activity...")
    while True:
        try:
            # 1. Grab the live blacklist from settings
            blacklist = get_blacklist()

            # 2. Sweep the system to see what is currently running
            running_names = set()
            for p in psutil.process_iter(['name']):
                try:
                    running_names.add(p.info['name'].lower())
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            # 3. Auto-Lock feature
            apps_to_remove = [app for app in authorized_apps if app not in running_names]
            for app in apps_to_remove:
                authorized_apps.remove(app)
                print(f"🔒 Session ended for {app}. Re-locked.")

            # 4. Intercept Blacklisted Apps
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    proc_name = proc.info['name'].lower()
                    
                    if proc_name in blacklist and proc_name not in authorized_apps:
                        pid = proc.info['pid']
                        process = psutil.Process(pid)
                        
                        if process.status() in [psutil.STATUS_RUNNING, psutil.STATUS_SLEEPING]:
                            print(f"⚠️ Intercepted: {proc_name}")
                            
                            for p in psutil.process_iter(['name']):
                                if p.info['name'].lower() == proc_name:
                                    try: p.suspend()
                                    except: pass
                            
                            result = subprocess.run([
                                sys.executable, 
                                "take_a_breath.py", 
                                "--pid", str(pid), 
                                "--name", proc_name
                            ])
                            
                            if result.returncode == 0:
                                print(f"✅ Access granted. {proc_name} authorized for this session.")
                                authorized_apps.add(proc_name)
                            else:
                                print(f"❌ Access denied for {proc_name}.")
                            
                            break
                            
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue
                    
        except Exception as e:
            print(f"Watchdog loop error: {e}")

        time.sleep(1)

if __name__ == "__main__":
    monitor_system()