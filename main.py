import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk, ImageOps
import os
import cv2
import numpy as np
import matplotlib.pyplot as plt

# Constants
HISTORY_FILE = "history.txt"
FREQUENCY_FILE = "frequency.txt"
IMAGE_SIZE = (100, 100)
BORDER_COLOR = "black"
BORDER_WIDTH = 2

# Theme settings
themes = {
    "Light": {"bg": "white", "fg": "black", "canvas_bg": "#EAE6D9", "btn_bg": "#f0f0f0"},
    "Dark": {"bg": "#2e2e2e", "fg": "white", "canvas_bg": "#3e3e3e", "btn_bg": "#4e4e4e"},
    "Custom": {"bg": "#5E8B7E", "fg": "white", "canvas_bg": "#D6C9B6", "btn_bg": "#3D6C84"}
}

class SignLanguageApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sign Language Generator")
        self.current_theme = "Light"
        self.apply_theme(themes[self.current_theme])
        
        # History and frequency loading
        self.history = self.load_history()
        self.search_frequency = self.load_frequency()
        self.setup_gui()

    def setup_gui(self):
        self.menu_bar = tk.Menu(self.root)
        self.root.config(menu=self.menu_bar)

        # Help menu
        help_menu = tk.Menu(self.menu_bar, tearoff=0)
        help_menu.add_command(label="Usage Instructions", command=self.show_help)
        self.menu_bar.add_cascade(label="Help", menu=help_menu)

        # Themes menu
        theme_menu = tk.Menu(self.menu_bar, tearoff=0)
        theme_menu.add_command(label="Light", command=lambda: self.set_theme("Light"))
        theme_menu.add_command(label="Dark", command=lambda: self.set_theme("Dark"))
        theme_menu.add_command(label="Custom", command=lambda: self.set_theme("Custom"))
        self.menu_bar.add_cascade(label="Themes", menu=theme_menu)

        # Analytics menu
        analytics_menu = tk.Menu(self.menu_bar, tearoff=0)
        analytics_menu.add_command(label="Show Analytics", command=self.show_analytics)
        self.menu_bar.add_cascade(label="Analytics", menu=analytics_menu)

        # Add "Most Searched" under Analytics menu
        analytics_menu.add_command(label="Most Searched", command=self.show_most_searched)

        # Main frame for content
        self.main_frame = tk.Frame(self.root, bg=themes[self.current_theme]["bg"])
        self.main_frame.pack(padx=20, pady=20, fill="both", expand=True)

        # Input area
        self.entry_label = tk.Label(self.main_frame, text="Enter a letter, name, or word:",
                                    bg=themes[self.current_theme]["bg"],
                                    fg=themes[self.current_theme]["fg"],
                                    font=("Arial", 12))
        self.entry_label.pack(pady=10)

        self.entry = ttk.Combobox(self.main_frame, width=50)
        self.entry.pack(pady=5)
        self.entry.bind("<KeyRelease>", self.update_suggestions)

        # Generate button
        self.generate_button = tk.Button(self.main_frame, text="Generate Sign", command=self.display_signs,
                                         bg=themes[self.current_theme]["btn_bg"], fg=themes[self.current_theme]["fg"],
                                         font=("Arial", 10))
        self.generate_button.pack(pady=10)

        # Output area (Canvas for displaying images)
        self.canvas = tk.Canvas(self.main_frame, width=400, height=200,
                                bg=themes[self.current_theme]["canvas_bg"], highlightthickness=0)
        self.canvas.pack(pady=10)

        # History list
        self.history_label = tk.Label(self.main_frame, text="Search History:",
                                      bg=themes[self.current_theme]["bg"],
                                      fg=themes[self.current_theme]["fg"],
                                      font=("Arial", 12))
        self.history_label.pack(pady=(10, 0))

        self.history_list = tk.Listbox(self.main_frame, width=50, height=10)
        self.history_list.pack(pady=5)
        self.update_history_list()

        # Clear history button
        self.clear_history_button = tk.Button(self.main_frame, text="Clear History", command=self.clear_history,
                                              bg=themes[self.current_theme]["btn_bg"], fg=themes[self.current_theme]["fg"],
                                              font=("Arial", 10))
        self.clear_history_button.pack(pady=10)

    def apply_theme(self, theme):
        self.root.configure(bg=theme["bg"])

    def set_theme(self, theme_name):
        self.current_theme = theme_name
        current = themes[theme_name]
        self.apply_theme(current)
        if hasattr(self, "main_frame"):
            self.main_frame.configure(bg=current["bg"])
        if hasattr(self, "entry_label"):
            self.entry_label.configure(bg=current["bg"], fg=current["fg"])
        if hasattr(self, "history_label"):
            self.history_label.configure(bg=current["bg"], fg=current["fg"])
        if hasattr(self, "canvas"):
            self.canvas.configure(bg=current["canvas_bg"])
        if hasattr(self, "generate_button"):
            self.generate_button.configure(bg=current["btn_bg"], fg=current["fg"])
        if hasattr(self, "clear_history_button"):
            self.clear_history_button.configure(bg=current["btn_bg"], fg=current["fg"])

    def load_history(self):
        if not os.path.exists(HISTORY_FILE):
            return []
        with open(HISTORY_FILE, "r") as file:
            return [line.strip() for line in file.readlines()]

    def load_frequency(self):
        frequency = {}
        if os.path.exists(FREQUENCY_FILE):
            with open(FREQUENCY_FILE, "r") as file:
                for line in file:
                    if ":" in line:
                        key, count = line.strip().split(":", 1)
                        try:
                            frequency[key] = int(count)
                        except ValueError:
                            frequency[key] = 0
        return frequency

    def save_frequency(self):
        with open(FREQUENCY_FILE, "w") as file:
            for key, count in self.search_frequency.items():
                file.write(f"{key}:{count}\n")

    def save_to_history(self, input_text):
        # it will remove the entry if it already exists and move it to the top
        self.history = [entry for entry in self.history if entry != input_text]
        self.history.insert(0, input_text)

        # updates the  frequency 
        self.search_frequency[input_text] = self.search_frequency.get(input_text, 0) + 1
        self.save_frequency()

        with open(HISTORY_FILE, "w") as file:
            file.writelines([f"{entry}\n" for entry in self.history])

        # Update the GUI history list
        self.update_history_list()

    def update_history_list(self):
        self.history_list.delete(0, tk.END)
        for item in self.history:
            self.history_list.insert(tk.END, item)

    def update_suggestions(self, event=None):
        typed_text = self.entry.get()
        suggestions = [item for item in self.history if item.startswith(typed_text)]
        self.entry['values'] = suggestions
        # Automatically open the dropdown if there are suggestions
        if suggestions:
            self.entry.event_generate('<Down>')

    def display_signs(self):
        input_text = self.entry.get().strip()
        self.canvas.delete("all") 

        if not input_text:
            messagebox.showwarning("Input Error", "Please enter a letter, name, or word!")
            return

        # Save the current input to history and update frequency
        self.save_to_history(input_text)

        if len(input_text) == 1:
            # Single alphabet input
            img = self.load_image(input_text.upper())
            if img is not None:
                tk_img = self.prepare_framed_image(img)
                # Center the image in the canvas
                self.canvas.config(width=IMAGE_SIZE[0] + 20, height=IMAGE_SIZE[1] + 20)
                self.canvas.create_image(10, 10, image=tk_img, anchor="nw")
                self.canvas.image = tk_img 
                img_id = self.canvas.create_image(10, 10, image=tk_img, anchor="nw")
                self.canvas.tag_bind(img_id, "<Button-1>", lambda event, path=os.path.join("sign_images", f"{char.upper()}.jpg"): self.zoom_image(path))
            else:
                messagebox.showerror("Error", f"No image found for the letter '{input_text.upper()}'")
        else:
            # For multiple character inputs, first check if a corresponding video exists.
            video_path = os.path.join("sign_videos", f"{input_text.lower()}.mp4")
            if " " in input_text:  # If it's a sentence
                self.merge_and_play_videos(input_text)
            elif os.path.exists(video_path):  # If it's a single word
                self.play_video(input_text.lower())
            else:
                num_chars = len(input_text)
                total_width = num_chars * (IMAGE_SIZE[0] + 10) + 10  # add margins between images
                total_height = IMAGE_SIZE[1] + 20
                # Resize canvas to fit all images side by side.
                self.canvas.config(width=total_width, height=total_height)
                self.photo_images = [] 
                x_offset = 10
                for char in input_text:
                    if char.isalpha():
                        img = self.load_image(char.upper())
                        if img is not None:
                            tk_img = self.prepare_framed_image(img)
                            self.canvas.create_image(x_offset, 10, image=tk_img, anchor="nw")
                            self.photo_images.append(tk_img)
                            img_id = self.canvas.create_image(x_offset, 10, image=tk_img, anchor="nw")
                            self.canvas.tag_bind(img_id, "<Button-1>", lambda event, path=os.path.join("sign_images", f"{char.upper()}.jpg"): self.zoom_image(path))
                            x_offset += IMAGE_SIZE[0] + 10
                        else:
                            messagebox.showerror("Error", f"No image found for the letter '{char.upper()}'")
                            return
                    else:
                        messagebox.showwarning("Input Warning", f"Ignoring non-alphabet character: {char}")

    def load_image(self, letter):
        # display photos 
        image_path = os.path.join("sign_images", f"{letter}.jpg")
        if not os.path.exists(image_path):
            return None
        
        try:
            img = Image.open(image_path)
            img = img.convert("RGB")
            return img
        except Exception as e:
            print(f"Error loading image {letter}: {e}")
            return None
        
    def zoom_image(self, file_path):
        try:
            # Create a new top-level window
            zoom_window = tk.Toplevel(self.root)
            zoom_window.title("Image Viewer")

            max_zoom_width = 800
            max_zoom_height = 600

            # Load the image and resize it dynamically
            image = Image.open(file_path)
            img_width, img_height = image.size

            # Calculate the scaling factor to fit the image within the max dimensions
            scale = min(max_zoom_width / img_width, max_zoom_height / img_height, 1)
            new_width = int(img_width * scale)
            new_height = int(img_height * scale)

            # Resize the image using the appropriate resampling filter
            image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image)

            # Create a label to display the image
            image_label = tk.Label(zoom_window, image=photo)
            image_label.pack()

            # Keep a reference to avoid garbage collection
            image_label.image = photo

            # Set the window size to match the resized image
            zoom_window.geometry(f"{new_width+20}x{new_height+20}") 
            zoom_window.resizable(False, False)

        except Exception as e:
            messagebox.showerror("Error", f"Failed to open image: {e}")

    def merge_and_play_videos(self, sentence):
        sanitized_sentence = sentence.lower().strip().replace(" ", "_")  
        full_sentence_path = os.path.join("sign_videos", f"{sanitized_sentence}.mp4")

        # Check if full sentence video exists
        if os.path.exists(full_sentence_path):
            self.play_video(sanitized_sentence) 
            return

        # If full sentence video is not found, find individual word videos
        words = sentence.lower().split()
        video_clips = []

        for word in words:
            word_video_path = os.path.join("sign_videos", f"{word}.mp4")
            if os.path.exists(word_video_path):
                video_clips.append(word_video_path)

        if not video_clips:
            messagebox.showerror("Error", "No videos found for the entered sentence or words.")
            return

        # Merge word videos and save as a new sentence video
        output_video_path = os.path.join("sign_videos", f"{sanitized_sentence}.mp4")
        self.concatenate_videos(video_clips, output_video_path)

        # Play the newly created merged video
        self.play_video(sanitized_sentence)

    def concatenate_videos(self, video_list, output_path):
        if not video_list:
            return

        frames = []
        for video in video_list:
            cap = cv2.VideoCapture(video)
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                frames.append(frame)
            cap.release()

        if not frames:
            return

        # Get the width, height, and FPS from the first video
        first_video = cv2.VideoCapture(video_list[0])
        fps = int(first_video.get(cv2.CAP_PROP_FPS))
        width = int(first_video.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(first_video.get(cv2.CAP_PROP_FRAME_HEIGHT))
        first_video.release()

        # Write the final merged video
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

        for frame in frames:
            out.write(frame)

        out.release()

    def prepare_framed_image(self, img):
        """Prepare an image by resizing it and adding a border without flipping."""
        img_resized = img.resize(IMAGE_SIZE, Image.LANCZOS)  # Resize image properly
        img_framed = ImageOps.expand(img_resized, border=BORDER_WIDTH, fill=BORDER_COLOR)  # Add border
        return ImageTk.PhotoImage(img_framed)

    def play_video(self, word):
        video_path = os.path.join("sign_videos", f"{word}.mp4")
        if os.path.exists(video_path):
            window_name = f"Sign Video for {word}"
            cv2.namedWindow(window_name)
            cap = cv2.VideoCapture(video_path)
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                cv2.imshow(window_name, frame)
                # Check if user pressed 'q' or if window is closed
                if cv2.waitKey(25) & 0xFF == ord('q'):
                    break
                if cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) < 1:
                    break
            cap.release()
            cv2.destroyAllWindows()
        else:
            messagebox.showerror("Error", f"No video found for the word '{word}'")

    def show_most_searched(self):
        if not self.search_frequency:
            messagebox.showinfo("Most Searched", "No search data available yet.")
            return

        most_searched = max(self.search_frequency, key=self.search_frequency.get)
        search_count = self.search_frequency[most_searched]

        messagebox.showinfo("Most Searched", f"Most searched: '{most_searched}'\nTimes searched: {search_count}")

    def show_help(self):
        help_text = (
            "Usage Instructions:\n"
            "- Enter a single letter to view the corresponding sign image in a framed border.\n"
            "- Enter a logical word (for which a video exists) to play its sign video.\n"
            "- If no video exists for a multi-character input, the app will display framed sign images for each character in order.\n"
            "- Use the history list to view your previous searches.\n"
            "- Use the 'Analytics' menu to view search frequency.\n"
            "Note: Non-alphabet characters will be ignored."
        )
        messagebox.showinfo("Help", help_text)

    def show_analytics(self):
        if not self.search_frequency:
            messagebox.showinfo("Analytics", "No data available for analytics.")
            return

        labels, values = zip(*self.search_frequency.items())

        plt.figure(figsize=(10, 5))  # Increase figure size for better spacing
        plt.bar(labels, values, color='skyblue')

        plt.title("Search Frequency")
        plt.xlabel("Letters/Words")
        plt.ylabel("Frequency")
        # Rotate labels 45 degrees and align right
        plt.xticks(rotation=45, ha="right")  

        plt.tight_layout()
        plt.show()

    def clear_history(self):
        self.history = []
        self.search_frequency = {}
        if os.path.exists(FREQUENCY_FILE):
            os.remove(FREQUENCY_FILE)
        open(HISTORY_FILE, "w").close()
        self.update_history_list()
        messagebox.showinfo("Clear History", "Search history cleared successfully!")

if __name__ == "__main__":
    root = tk.Tk()
    app = SignLanguageApp(root)
    root.mainloop()
