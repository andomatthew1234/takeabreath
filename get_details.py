import customtkinter as ctk
import os
import subprocess
import sys

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class OnboardingWizard(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Take a Breath - Setup")
        self.geometry("700x500")
        self.resizable(False, False)
        
        # Center the window on the screen
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = int((screen_width / 2) - (700 / 2))
        y = int((screen_height / 2) - (500 / 2))
        self.geometry(f"700x500+{x}+{y}")

        self.current_step = 0
        self.build_ui()

    def build_ui(self):
        # Container for the dynamic frames
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(expand=True, fill="both", padx=40, pady=40)

        self.show_welcome_frame()

    def clear_container(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    def show_welcome_frame(self):
        self.clear_container()
        
        ctk.CTkLabel(self.container, text="Welcome to", font=("Helvetica", 24)).pack(pady=(50, 5))
        ctk.CTkLabel(self.container, text="Take a Breath", font=("Helvetica", 50, "bold"), text_color="#2196F3").pack(pady=0)
        
        ctk.CTkLabel(
            self.container, 
            text="The ultimate productivity ecosystem designed to force deep work\nand eliminate distracting applications.", 
            font=("Helvetica", 16), text_color="gray", justify="center"
        ).pack(pady=(20, 50))

        ctk.CTkButton(
            self.container, text="Let's Get Started", font=("Helvetica", 18, "bold"), 
            height=50, width=200, corner_radius=25, command=self.show_startup_frame
        ).pack()

    def show_startup_frame(self):
        self.clear_container()

        ctk.CTkLabel(self.container, text="Background Watchdog", font=("Helvetica", 36, "bold")).pack(pady=(40, 10))
        
        desc = ("To keep you focused, Take a Breath needs to intercept distracting apps the moment "
                "you try to open them. We can set the Watchdog to launch silently every time you turn on your PC.")
        ctk.CTkLabel(self.container, text=desc, font=("Helvetica", 16), text_color="gray", wraplength=500, justify="center").pack(pady=20)

        self.startup_switch = ctk.CTkSwitch(
            self.container, text="Run Watchdog automatically on PC startup", 
            font=("Helvetica", 16, "bold"), progress_color="#4CAF50"
        )
        self.startup_switch.pack(pady=30)
        self.startup_switch.select() # Default to True

        btn_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        btn_frame.pack(pady=30)

        ctk.CTkButton(
            btn_frame, text="Back", font=("Helvetica", 16), fg_color="transparent", 
            border_width=2, text_color=("black", "white"), height=50, width=120, command=self.show_welcome_frame
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            btn_frame, text="Complete Setup", font=("Helvetica", 18, "bold"), 
            height=50, width=200, command=self.finish_setup
        ).pack(side="left", padx=10)

    def finish_setup(self):
        # 1. Generate the local start_watchdog.bat file
        app_dir = os.getcwd()
        bat_content = f'@echo off\nstart pythonw "{os.path.join(app_dir, "watchdog.py")}"\nexit'
        
        local_bat_path = os.path.join(app_dir, "start_watchdog.bat")
        with open(local_bat_path, "w") as f:
            f.write(bat_content)

        # 2. Add to Windows Startup if selected
        if self.startup_switch.get():
            startup_folder = os.path.join(os.getenv('APPDATA'), 'Microsoft', 'Windows', 'Start Menu', 'Programs', 'Startup')
            startup_bat_path = os.path.join(startup_folder, "TakeABreath_Startup.bat")
            
            # The startup bat simply calls the local bat quietly
            startup_content = f'@echo off\ncall "{local_bat_path}"\nexit'
            with open(startup_bat_path, "w") as f:
                f.write(startup_content)

            # Start the watchdog right now for the first time
            try:
                subprocess.Popen(local_bat_path, shell=True)
            except:
                pass

        # 3. Transition to the Dashboard
        self.destroy()
        subprocess.Popen([sys.executable, "dashboard.py"])

if __name__ == "__main__":
    app = OnboardingWizard()
    app.mainloop()