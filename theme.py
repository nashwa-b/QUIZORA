import tkinter as tk
from tkinter import ttk
from ttkthemes import ThemedTk

def apply_custom_theme(root):
    """Apply custom theme and styling to the application"""
    
    # Configure the style
    style = ttk.Style()
    
    # Set the theme
    root.set_theme("arc")
    
    # Configure colors
    style.configure(".", 
                   background="#f0f0f0",
                   foreground="#333333",
                   font=("Helvetica", 10))
    
    # Configure frames
    style.configure("TFrame", background="#f0f0f0")
    style.configure("TLabelframe", background="#f0f0f0")
    style.configure("TLabelframe.Label", font=("Helvetica", 12, "bold"))
    
    # Configure labels
    style.configure("TLabel", background="#f0f0f0", font=("Helvetica", 10))
    
    # Configure buttons
    style.configure("TButton", 
                   background="#4a86e8", 
                   foreground="white",
                   font=("Helvetica", 10),
                   padding=10)
    
    style.map("TButton",
              background=[("active", "#3a76d8"), ("pressed", "#2a66c8")],
              foreground=[("active", "white"), ("pressed", "white")])
    
    # Configure entry fields
    style.configure("TEntry", 
                   fieldbackground="white",
                   padding=5)
    
    # Configure radio buttons
    style.configure("TRadiobutton", 
                   background="#f0f0f0",
                   font=("Helvetica", 10))
    
    # Configure custom button styles
    style.configure("Subject.TButton", 
                   font=("Helvetica", 12),
                   padding=15)
    
    style.configure("Auth.TButton", 
                   font=("Helvetica", 12),
                   padding=10)
    
    style.configure("Logout.TButton", 
                   font=("Helvetica", 12),
                   padding=10)
    
    style.configure("Hint.TButton", 
                   font=("Helvetica", 12),
                   padding=10)
    
    style.configure("Submit.TButton", 
                   font=("Helvetica", 12, "bold"),
                   padding=10)
    
    style.configure("TryAgain.TButton", 
                   font=("Helvetica", 12, "bold"),
                   padding=10)
    
    # Configure custom radio button style
    style.configure("Option.TRadiobutton", 
                   font=("Helvetica", 12),
                   background="#f0f0f0")
    
    return style 