import customtkinter as ctk
import subprocess
import json
import os
import argparse
import sys
from datetime import datetime, timedelta

parser = argparse.ArgumentParser()
parser.add_argument("--pid", type=int, default=None, help="PID of the intercepted application")
parser.add_argument("--name", type=str, default=None, help="Name of the intercepted application")
args = parser.parse_known_args()[0]

ctk.set_appearance_mode("Light") 
ctk.set_default_color_theme("blue")

class TakeABreathApp(ctk.CTk):
    def __init__(self, target_pid=None, target_name=None):
        super().__init__()
        
        self.target_pid = target_pid
        self.target_name = target_name
        self.exit_code = 1 

        try:
            subprocess.run(["kill.bat"], shell=True)
        except Exception as e:
            print(f"Could not execute kill.bat: {e}")

        self.data_file = "data.json"
        self.init_data_file()

        with open(self.data_file, "r") as f:
            self.settings = json.load(f).get("settings", {"allow_bypass": True})

        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        self.geometry(f"{screen_width}x{screen_height}+0+0")
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        
        self.start_bg = (128, 0, 128)      
        self.end_bg = (255, 255, 255)      
        self.start_text = (255, 255, 255)  
        self.end_text = (51, 51, 51)       

        self.configure(fg_color="#800080")
        
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.pack(expand=True, fill="both")

        display_text = "Take a breath..."
        if self.target_name:
            display_text += f"\nAttempting to access {self.target_name}"

        self.label = ctk.CTkLabel(
            self.main_frame, text=display_text, font=("Helvetica", 50, "bold"), text_color="#FFFFFF"
        )
        self.label.pack(expand=True)
        
        self.duration_ms = 5000
        self.steps = 300  
        self.step_delay = self.duration_ms // self.steps
        self.current_step = 0
        
        self.bind("<FocusOut>", self.force_focus)
        self.after(self.step_delay, self.fade_background)

    def init_data_file(self):
        default_data = {
            "proceed_count": 0, "exit_count": 0, "logs": [],
            "current_streak": 0, "last_win_date": "",
            "settings": {"allow_bypass": True, "blacklist": ["discord.exe", "spotify.exe", "steam.exe"]}
        }
        if not os.path.exists(self.data_file):
            with open(self.data_file, "w") as f:
                json.dump(default_data, f, indent=4)
        else:
            with open(self.data_file, "r") as f:
                data = json.load(f)
            needs_update = False
            for key in default_data:
                if key not in data:
                    data[key] = default_data[key]
                    needs_update = True
            if needs_update:
                with open(self.data_file, "w") as f:
                    json.dump(data, f, indent=4)

    def force_focus(self, event=None):
        if self.current_step < self.steps:
            self.lift()
            self.focus_force()

    def interpolate_color(self, start_rgb, end_rgb, progress):
        r = int(start_rgb[0] + (end_rgb[0] - start_rgb[0]) * progress)
        g = int(start_rgb[1] + (end_rgb[1] - start_rgb[1]) * progress)
        b = int(start_rgb[2] + (end_rgb[2] - start_rgb[2]) * progress)
        return f"#{r:02x}{g:02x}{b:02x}"

    def fade_background(self):
        self.current_step += 1
        progress = self.current_step / self.steps
        
        current_bg = self.interpolate_color(self.start_bg, self.end_bg, progress)
        current_text = self.interpolate_color(self.start_text, self.end_text, progress)
        
        self.configure(fg_color=current_bg)
        self.label.configure(text_color=current_text)
        
        if self.current_step < self.steps:
            self.after(self.step_delay, self.fade_background)
        else:
            self.show_initial_choices()

    def show_initial_choices(self):
        self.unbind("<FocusOut>")
        self.button_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.button_frame.pack(pady=(0, 150))

        if self.settings.get("allow_bypass", True):
            self.label.configure(text="Timer complete.")
            self.proceed_btn = ctk.CTkButton(
                self.button_frame, text="Proceed to app", font=("Helvetica", 20, "bold"),
                height=60, width=250, corner_radius=15, fg_color="#2196F3", hover_color="#1976D2",
                command=self.prompt_reason
            )
            self.proceed_btn.grid(row=0, column=0, padx=20)

            self.exit_btn = ctk.CTkButton(
                self.button_frame, text="No, exit app", font=("Helvetica", 20, "bold"),
                height=60, width=250, corner_radius=15, fg_color="#F44336", hover_color="#D32F2F",
                command=self.exit_without_logging
            )
            self.exit_btn.grid(row=0, column=1, padx=20)
        else:
            self.label.configure(text="HARDLOCK ACTIVE\nBypassing is disabled.")
            self.exit_btn = ctk.CTkButton(
                self.button_frame, text="Close Blocked App", font=("Helvetica", 24, "bold"),
                height=80, width=350, corner_radius=15, fg_color="#F44336", hover_color="#D32F2F",
                command=self.exit_without_logging
            )
            self.exit_btn.pack(pady=20)

    def prompt_reason(self):
        self.button_frame.destroy()
        self.label.configure(text="Why do you need to use the computer?", font=("Helvetica", 35, "bold"))
        self.reason_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.reason_frame.pack(pady=(0, 100))

        reasons = ["Deep Work / Study", "Important Communication", "Administrative Task", "Quick Research"]

        for i, reason in enumerate(reasons):
            btn = ctk.CTkButton(
                self.reason_frame, text=reason, font=("Helvetica", 16), height=50, width=300, corner_radius=10,
                fg_color="#E0E0E0", text_color="#000000", hover_color="#BDBDBD",
                command=lambda r=reason: self.log_and_exit(r)
            )
            btn.grid(row=i//2, column=i%2, padx=10, pady=10)

        self.other_frame = ctk.CTkFrame(self.reason_frame, fg_color="transparent")
        self.other_frame.grid(row=2, column=0, columnspan=2, pady=20)

        self.other_entry = ctk.CTkEntry(
            self.other_frame, placeholder_text="Other reason...", width=300, height=50, font=("Helvetica", 16), corner_radius=10
        )
        self.other_entry.pack(side="left", padx=(0, 10))

        self.submit_other_btn = ctk.CTkButton(
            self.other_frame, text="Submit", font=("Helvetica", 16, "bold"), height=50, width=100, corner_radius=10,
            command=lambda: self.log_and_exit(self.other_entry.get() or "Unspecified Other")
        )
        self.submit_other_btn.pack(side="left")

    def log_and_exit(self, reason):
        if self.target_name:
            try:
                import psutil
                for p in psutil.process_iter(['name']):
                    if p.info['name'].lower() == self.target_name.lower():
                        try: p.resume()
                        except: pass
            except Exception as e:
                pass

        try:
            with open(self.data_file, "r") as f: data = json.load(f)
            data["proceed_count"] += 1
            data["logs"].append({
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "reason": reason,
                "app_triggered": self.target_name if self.target_name else "Manual Launch"
            })
            with open(self.data_file, "w") as f: json.dump(data, f, indent=4)
        except Exception as e:
            pass

        self.exit_code = 0
        self.restore_system()

    def exit_without_logging(self):
        if self.target_name:
            try:
                import psutil
                for p in psutil.process_iter(['name']):
                    if p.info['name'].lower() == self.target_name.lower():
                        try: p.kill()
                        except: pass
            except Exception as e:
                pass

        try:
            with open(self.data_file, "r") as f: data = json.load(f)
            data["exit_count"] += 1
            
            # --- GAMIFIED STREAK LOGIC ---
            today_str = datetime.now().strftime("%Y-%m-%d")
            last_win = data.get("last_win_date", "")
            current_streak = data.get("current_streak", 0)

            if last_win != today_str:
                if last_win:
                    last_win_date = datetime.strptime(last_win, "%Y-%m-%d").date()
                    today_date = datetime.now().date()
                    if today_date - last_win_date == timedelta(days=1):
                        current_streak += 1 # Kept the streak alive!
                    else:
                        current_streak = 1 # Streak broken, back to day 1
                else:
                    current_streak = 1 # First win ever!

                data["current_streak"] = current_streak
                data["last_win_date"] = today_str
            # -----------------------------

            with open(self.data_file, "w") as f: json.dump(data, f, indent=4)
        except Exception as e:
            pass

        self.exit_code = 1
        self.restore_system()

    def restore_system(self):
        try:
            subprocess.Popen(["explorer.exe"])
        except Exception as e:
            pass
        self.destroy()

if __name__ == "__main__":
    app = TakeABreathApp(target_pid=args.pid, target_name=args.name)
    app.mainloop()
    sys.exit(getattr(app, 'exit_code', 1))