import customtkinter as ctk
import json
import os
from collections import Counter
from datetime import datetime, timedelta

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class AnalyticsDashboard(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Take a Breath - Control Center")
        self.geometry("900x700")
        self.minsize(900, 700)
        
        self.data_file = "data.json"
        self.load_data()

        self.build_ui()

    def load_data(self):
        default_data = {
            "proceed_count": 0, "exit_count": 0, "logs": [],
            "current_streak": 0, "last_win_date": "",
            "settings": {"allow_bypass": True, "blacklist": ["discord.exe", "spotify.exe", "steam.exe"]}
        }
        
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r") as f:
                    file_data = json.load(f)
                    default_data.update(file_data)
                    if "settings" in file_data:
                        default_data["settings"].update(file_data["settings"])
            except Exception as e:
                pass
                
        self.stats = default_data

    def save_settings(self):
        raw_text = self.blacklist_textbox.get("0.0", "end")
        new_blacklist = [app.strip().lower() for app in raw_text.split("\n") if app.strip()]
        
        self.stats["settings"]["blacklist"] = new_blacklist
        self.stats["settings"]["allow_bypass"] = not self.hardlock_switch.get()

        try:
            with open(self.data_file, "w") as f:
                json.dump(self.stats, f, indent=4)
            self.save_btn.configure(text="Saved!", fg_color="#4CAF50")
            self.after(2000, lambda: self.save_btn.configure(text="Save Settings", fg_color="#2196F3"))
        except Exception as e:
            pass

    def build_ui(self):
        # HEADER with Gamified Streak
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(pady=(30, 20), fill="x", padx=40)

        title = ctk.CTkLabel(header_frame, text="Activity Dashboard", font=("Helvetica", 32, "bold"))
        title.pack(side="left")

        # Live Streak Validation Check
        streak_val = self.stats.get("current_streak", 0)
        last_win = self.stats.get("last_win_date", "")
        
        if last_win:
            last_win_date = datetime.strptime(last_win, "%Y-%m-%d").date()
            today_date = datetime.now().date()
            if today_date - last_win_date > timedelta(days=1):
                streak_val = 0 # Streak lost!

        streak_text = f"🔥 {streak_val} Day Streak" if streak_val > 0 else "🔥 No Streak Yet"
        streak_color = "#FF9800" if streak_val > 0 else "gray"
        
        self.streak_label = ctk.CTkLabel(header_frame, text=streak_text, font=("Helvetica", 24, "bold"), text_color=streak_color)
        self.streak_label.pack(side="right")

        # TAB VIEW
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=20)

        self.tabview.add("Analytics")
        self.tabview.add("Settings")

        self.build_analytics_tab()
        self.build_settings_tab()

    def build_analytics_tab(self):
        tab = self.tabview.tab("Analytics")

        # --- STAT CARDS ROW ---
        cards_frame = ctk.CTkFrame(tab, fg_color="transparent")
        cards_frame.pack(pady=10, fill="x")
        cards_frame.grid_columnconfigure((0, 1, 2), weight=1)

        proceeds = self.stats.get("proceed_count", 0)
        exits = self.stats.get("exit_count", 0)
        total_interactions = proceeds + exits
        win_rate = 0 if total_interactions == 0 else int((exits / total_interactions) * 100)

        self.create_stat_card(cards_frame, "Proceeded (Bypassed)", str(proceeds), "#F44336", 0)
        self.create_stat_card(cards_frame, "Walked Away (Wins)", str(exits), "#4CAF50", 1)
        self.create_stat_card(cards_frame, "Disconnect Rate", f"{win_rate}%", "#2196F3", 2)

        # --- SPLIT VIEW (Reasons & Apps) ---
        split_frame = ctk.CTkFrame(tab, fg_color="transparent")
        split_frame.pack(pady=20, fill="both", expand=True)
        split_frame.grid_columnconfigure(0, weight=1)
        split_frame.grid_columnconfigure(1, weight=1)

        # Left Column: Reasons
        reasons_frame = ctk.CTkFrame(split_frame)
        reasons_frame.grid(row=0, column=0, padx=10, sticky="nsew")
        ctk.CTkLabel(reasons_frame, text="Top Excuses Used", font=("Helvetica", 20, "bold")).pack(pady=10)

        reasons_list = [log.get("reason", "Unknown") for log in self.stats["logs"]]
        top_reasons = Counter(reasons_list).most_common(5)
        self.populate_list(reasons_frame, top_reasons)

        # Right Column: Apps
        apps_frame = ctk.CTkFrame(split_frame)
        apps_frame.grid(row=0, column=1, padx=10, sticky="nsew")
        ctk.CTkLabel(apps_frame, text="Most Attempted Apps", font=("Helvetica", 20, "bold")).pack(pady=10)

        apps_list = [log.get("app_triggered", "Unknown") for log in self.stats["logs"] if log.get("app_triggered") != "Manual Launch"]
        top_apps = Counter(apps_list).most_common(5)
        self.populate_list(apps_frame, top_apps)

    def populate_list(self, parent, data_tuples):
        if not data_tuples:
            ctk.CTkLabel(parent, text="No data yet.", text_color="gray").pack(pady=20)
        else:
            for rank, (item, count) in enumerate(data_tuples):
                row = ctk.CTkFrame(parent, fg_color="transparent")
                row.pack(fill="x", padx=15, pady=5)
                ctk.CTkLabel(row, text=f"{rank + 1}. {item}", font=("Helvetica", 14)).pack(side="left")
                ctk.CTkLabel(row, text=f"{count}x", font=("Helvetica", 12, "bold"), fg_color="#333", corner_radius=10, width=50).pack(side="right")

    def create_stat_card(self, parent, title, value, color, col):
        card = ctk.CTkFrame(parent, height=120, corner_radius=15)
        card.grid(row=0, column=col, padx=10, sticky="ew")
        card.pack_propagate(False)
        ctk.CTkLabel(card, text=value, font=("Helvetica", 40, "bold"), text_color=color).pack(pady=(25, 0))
        ctk.CTkLabel(card, text=title, font=("Helvetica", 14), text_color="gray").pack(pady=(0, 20))

    def build_settings_tab(self):
        tab = self.tabview.tab("Settings")

        # Hardlock Toggle
        hardlock_frame = ctk.CTkFrame(tab, corner_radius=15)
        hardlock_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(hardlock_frame, text="Lockdown Mode", font=("Helvetica", 20, "bold")).pack(anchor="w", padx=20, pady=(20,5))
        ctk.CTkLabel(hardlock_frame, text="When enabled, bypassing is disabled entirely. You cannot access restricted apps.", text_color="gray").pack(anchor="w", padx=20)
        
        is_hardlocked = not self.stats["settings"].get("allow_bypass", True)
        self.hardlock_switch = ctk.CTkSwitch(hardlock_frame, text="Enable Hardlock (No Bypassing)", font=("Helvetica", 16, "bold"))
        self.hardlock_switch.pack(anchor="w", padx=20, pady=20)
        if is_hardlocked:
            self.hardlock_switch.select()

        # Blacklist Editor
        blacklist_frame = ctk.CTkFrame(tab, corner_radius=15)
        blacklist_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        ctk.CTkLabel(blacklist_frame, text="Restricted Applications", font=("Helvetica", 20, "bold")).pack(anchor="w", padx=20, pady=(20,5))
        ctk.CTkLabel(blacklist_frame, text="Enter the exact .exe names of the apps to block (one per line).", text_color="gray").pack(anchor="w", padx=20)

        self.blacklist_textbox = ctk.CTkTextbox(blacklist_frame, font=("Helvetica", 14), height=200)
        self.blacklist_textbox.pack(fill="both", expand=True, padx=20, pady=10)
        
        current_list = "\n".join(self.stats["settings"].get("blacklist", []))
        self.blacklist_textbox.insert("0.0", current_list)

        self.save_btn = ctk.CTkButton(blacklist_frame, text="Save Settings", font=("Helvetica", 16, "bold"), height=50, command=self.save_settings)
        self.save_btn.pack(pady=20)

if __name__ == "__main__":
    app = AnalyticsDashboard()
    app.mainloop()