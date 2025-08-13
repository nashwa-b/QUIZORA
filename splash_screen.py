import tkinter as tk
from tkinter import ttk
import time
from PIL import Image, ImageTk, ImageDraw, ImageFont
import os

class SplashScreen:
    def __init__(self, root, duration=2):
        self.root = root
        self.duration = duration
        
        # Hide the main window
        self.root.withdraw()
        
        # Create splash window
        self.splash = tk.Toplevel(self.root)
        self.splash.title("")
        self.splash.geometry("600x400")
        self.splash.resizable(False, False)
        
        # Center the splash screen
        screen_width = self.splash.winfo_screenwidth()
        screen_height = self.splash.winfo_screenheight()
        x = (screen_width - 600) // 2
        y = (screen_height - 400) // 2
        self.splash.geometry(f"600x400+{x}+{y}")
        
        # Remove window decorations
        self.splash.overrideredirect(True)
        
        # Create splash content
        self.create_splash_content()
        
        # Schedule the splash screen to close
        self.root.after(int(duration * 1000), self.close_splash)
        
    def create_splash_content(self):
        # Create a frame for the splash content
        splash_frame = ttk.Frame(self.splash)
        splash_frame.pack(expand=True, fill="both")
        
        # Create a canvas for the logo
        canvas = tk.Canvas(splash_frame, width=600, height=300, bg="#f0f0f0", highlightthickness=0)
        canvas.pack(pady=20)
        
        # Draw the logo text
        canvas.create_text(
            300, 100,
            text="Quizora",
            font=("Helvetica", 48, "bold"),
            fill="#4a86e8"
        )
        
        canvas.create_text(
            300, 160,
            text="Engineering Quiz App",
            font=("Helvetica", 24),
            fill="#333333"
        )
        
        # Create a progress bar
        progress_frame = ttk.Frame(splash_frame)
        progress_frame.pack(fill="x", padx=50, pady=20)
        
        self.progress = ttk.Progressbar(
            progress_frame,
            orient="horizontal",
            length=500,
            mode="determinate"
        )
        self.progress.pack(fill="x")
        
        # Animate the progress bar
        self.animate_progress()
        
        # Create a loading text
        self.loading_label = ttk.Label(
            splash_frame,
            text="Loading...",
            font=("Helvetica", 10)
        )
        self.loading_label.pack(pady=10)
        
    def animate_progress(self):
        # Animate the progress bar
        for i in range(101):
            self.progress["value"] = i
            self.root.update_idletasks()
            time.sleep(self.duration / 100)
            
    def close_splash(self):
        # Destroy the splash screen and show the main window
        self.splash.destroy()
        self.root.deiconify() 