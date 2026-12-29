import tkinter as tk
import math
import os

class Clock(object):
    def __init__(self, root, w, h, init_h=12, init_m=0):
        self.canvas = tk.Canvas(root, width=math.floor(0.2 * w), height=math.floor(0.4 * h))
        self.canvas.place(x=math.floor(0.75 * w), y=50)
        
        # Digital display elements
        self.time_remaining_text = None
        self.time_used_text = None
        
        self.render()
        self.update_time(init_h, init_m)
    
    def render(self):
        self.canvas.create_text(150, 50, text="Time Remaining:", font=("Courier", 20), fill="white")
        # Creates digital display after background so it appears on top
        self.create_digital_display()
        return
    
    def create_digital_display(self):

        self.canvas.create_rectangle(50, 80, 250, 180, fill="black", outline="white", width=6)

        """Create the digital time display elements"""
        # Time Remaining display
        self.time_remaining_text = self.canvas.create_text(150, 130, text="12:00", 
                                                          font=("Courier", 50), fill="white")
        return
    
    def update_time(self, h, m):
        
        # Calculate total minutes for digital display
        # The analog clock shows remaining time, so h:m represents time remaining
        total_remaining_minutes = h*60 + m
        total_used_minutes = 12*60 - h*60 - m  # 12 hours total - remaining = used
        
        # Update digital displays
        self.update_digital_display(total_remaining_minutes, total_used_minutes)
        return
    
    def update_digital_display(self, remaining_minutes, used_minutes):
        """Update the digital time displays"""
        # Format remaining time (no seconds)
        rem_hours = remaining_minutes // 60
        rem_mins = remaining_minutes % 60
        remaining_str = f"{rem_hours:02d}:{rem_mins:02d}"
        
        # Format used time (no seconds)
        used_hours = used_minutes // 60
        used_mins = used_minutes % 60
        used_str = f"{used_hours:02d}:{used_mins:02d}"
        
        # Update the text displays
        self.canvas.itemconfig(self.time_remaining_text, text=remaining_str)
        self.canvas.itemconfig(self.time_used_text, text=used_str)
        return