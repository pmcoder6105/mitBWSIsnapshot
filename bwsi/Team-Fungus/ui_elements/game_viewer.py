import math
import tkinter as tk
from os.path import join, exists
from PIL import ImageTk, Image


class GameViewer(object):
    def __init__(self, root, w, h, data_fp, humanoid, fog_overlay_fp):
        self.image_cache = {}  # Cache for preloaded images

        canvas_width = 960
        canvas_height = int(canvas_width * 9 / 16)  # = 540

        self.canvas = tk.Canvas(root, width=canvas_width, height=canvas_height)
        self.canvas.place(x=50, y=50)
        self.canvas.update()

        self.clear_photo = None
        self.clear_photo_item = None  # Store the canvas item ID for the main image
        self.foggy_overlay = None
        self.is_revealed = False

        self.data_fp = data_fp

        # Fog overlay setup
        self.fog_overlay_image = Image.open(fog_overlay_fp).convert("RGBA")
        self.fog_overlay_resized = None  # Cache resized version

        # Extract filename from humanoid.fp
        import os
        filename = os.path.basename(humanoid.fp)
        self.clear_image_fp = join(data_fp, filename)

        print(f"Debug - Clear image path: {self.clear_image_fp}")
        print(f"Clear image exists: {exists(self.clear_image_fp)}")
        print(f"Fog overlay path: {fog_overlay_fp}")
        print(f"Fog overlay exists: {exists(fog_overlay_fp)}")

        # Show images
        try:
            self.create_photo(self.clear_image_fp)
            self.create_foggy_overlay()
        except Exception as e:
            self.canvas.create_text(canvas_width // 2, canvas_height // 2,
                                    text=f"Error loading images:\n{e}",
                                    font=("Arial", 16), fill="red", anchor=tk.CENTER)

    def delete_photo(self, event=None):
        self.canvas.delete('photo')
        self.clear_photo_item = None

    def delete_foggy_overlay(self, event=None):
        self.canvas.delete('foggy_overlay')
        self.is_revealed = True

    def show_main_image(self):
        """Make the main image visible"""
        if self.clear_photo_item:
            self.canvas.itemconfig(self.clear_photo_item, state='normal')

    def hide_main_image(self):
        """Hide the main image"""
        if self.clear_photo_item:
            self.canvas.itemconfig(self.clear_photo_item, state='hidden')

    def create_photo(self, fp):
        self.canvas.delete('photo')
        self.clear_photo_item = None
        self.canvas.update()
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()

        if canvas_width > 1 and canvas_height > 1:
            self.clear_photo = display_photo(fp, canvas_width, canvas_height, self.image_cache)
            # Create the image but keep it hidden initially
            self.clear_photo_item = self.canvas.create_image(0, 0, anchor=tk.NW,
                                                             image=self.clear_photo,
                                                             tags='photo',
                                                             state='hidden')
        else:
            self.canvas.after(0, lambda: self.create_photo(fp))

    def create_foggy_overlay(self):
        self.canvas.delete('foggy_overlay')
        self.canvas.update()
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()

        if canvas_width > 1 and canvas_height > 1:
            if (self.fog_overlay_resized is None or
                    self.fog_overlay_resized.width() != canvas_width or
                    self.fog_overlay_resized.height() != canvas_height):
                resized = self.fog_overlay_image.resize((canvas_width, canvas_height), Image.LANCZOS)
                self.fog_overlay_resized = ImageTk.PhotoImage(resized)

            self.canvas.create_image(0, 0, anchor=tk.NW, image=self.fog_overlay_resized, tags='foggy_overlay')
            self.canvas.image = self.fog_overlay_resized

            # Now that fog overlay is created, show the main image underneath
            self.show_main_image()
        else:
            self.canvas.after(0, self.create_foggy_overlay)

    def update_humanoid(self, humanoid):
        import os
        filename = os.path.basename(humanoid.fp)
        self.clear_image_fp = join(self.data_fp, filename)
        self.is_revealed = False

        print(f"Debug - New clear image path: {self.clear_image_fp}")
        print(f"Exists: {exists(self.clear_image_fp)}")

        try:
            # Hide any existing main image first
            self.hide_main_image()
            self.create_photo(self.clear_image_fp)
            self.create_foggy_overlay()  # This will show the main image when fog is ready
        except Exception as e:
            canvas_width = self.canvas.winfo_width()
            canvas_height = self.canvas.winfo_height()
            self.canvas.delete("all")
            self.clear_photo_item = None
            self.canvas.create_text(canvas_width // 2, canvas_height // 2,
                                    text=f"Error loading images:\n{e}",
                                    font=("Arial", 16), fill="red", anchor=tk.CENTER)

    def reveal_image(self):
        """Reveal the main image by hiding the fog overlay"""
        self.canvas.delete('foggy_overlay')
        self.is_revealed = True

    def hide_image(self):
        """Hide the main image by recreating the fog overlay"""
        if not self.is_revealed:
            return
        self.create_foggy_overlay()
        self.is_revealed = False

    def display_score(self, score):
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        center_x = canvas_width // 2
        center_y = canvas_height // 2

        self.canvas.create_text(center_x, center_y - 50, text="FINAL SCORE",
                                font=("Courier", 40, "bold"), fill="white",
                                anchor=tk.CENTER, tags="score_text")
        self.canvas.create_text(center_x, center_y, text="Killed {}".format(score["killed"]),
                                font=("Courier", 18), fill="darkred",
                                anchor=tk.CENTER, tags="score_text")
        self.canvas.create_text(center_x, center_y + 30, text="Saved {}".format(score["saved"]),
                                font=("Courier", 18), fill="darkgreen",
                                anchor=tk.CENTER, tags="score_text")

    def reset(self):
        self.canvas.delete("all")
        self.clear_photo = None
        self.clear_photo_item = None
        self.foggy_overlay = None
        self.is_revealed = False

        self.create_photo(self.clear_image_fp)
        self.create_foggy_overlay()
        self.canvas.update()


def display_photo(img_path, w, h, cache=None):
    key = (img_path, w, h)

    if cache is not None and key in cache:
        return cache[key]

    try:
        if not exists(img_path):
            raise FileNotFoundError(f"Image file not found: {img_path}")

        img = Image.open(img_path)
        resized = img.resize((w, h), Image.LANCZOS)
        tk_img = ImageTk.PhotoImage(resized)

        if cache is not None:
            cache[key] = tk_img

        return tk_img
    except Exception as e:
        print(f"Error loading image {img_path}: {e}")
        placeholder = Image.new('RGBA', (w, h), color='gray')
        tk_img = ImageTk.PhotoImage(placeholder)
        if cache is not None:
            cache[key] = tk_img
        return tk_img