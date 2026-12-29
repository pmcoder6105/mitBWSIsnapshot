import math
import tkinter as tk

class CapacityMeter(object):
    def __init__(self, root, w, h, max_cap):
        self.canvas = tk.Canvas(root, width=math.floor(0.2 * w), height=math.floor(0.45 * h))
        self.canvas.place(x=math.floor(0.75 * w), y=math.floor(0.32 * h))
        self.__units = []
        self.unit_size = 45
        self.canvas.update()
        self.render(max_cap, self.unit_size)
    
    def render(self, max_cap, size):
        self.canvas.create_rectangle(50, 0, 250, 330, fill="lightblue", outline="")

        self.canvas.create_text(120, 30, text="Capacity:", font=("Courier", 20), fill="black")
        
        start_x = 95 # For trying to center the 8 squares
        start_y = 50

        x = start_x  
        y = 60  
        boxes_per_row = 2
        for i in range(0, max_cap):
            self.__units.append(create_unit(self.canvas, x, y, size))
            x += size * 1.5
            # Check if we've reached the end of a row
            if (i + 1) % boxes_per_row == 0:
                x = start_x
                y += size * 1.5
    
    def update_fill(self, index):
        if index != 0:
            self.canvas.itemconfig(self.__units[index-1], fill="gray")
        else:
            for unit in self.__units:
                self.canvas.itemconfig(unit, fill="white")

def create_unit(canvas, x, y, size):
    return canvas.create_rectangle(x, y, x+size, y+size, fill="white")