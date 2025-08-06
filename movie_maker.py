import os
import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from PIL import Image, ImageTk
import imageio
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import matplotlib.animation as animation
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class AnimationMaker:
    def __init__(self, root):
        self.root = root
        self.root.title("Animation Maker")
        self.root.geometry("1000x700")
        
        self.selected_files = []
        self.preview_images = []
        self.current_preview_idx = 0
        
        # Animation settings
        self.interval = tk.IntVar(value=200)  # milliseconds
        self.fps = tk.IntVar(value=10)
        self.loop = tk.BooleanVar(value=True)
        self.output_format = tk.StringVar(value="gif")
        
        self.setup_ui()
    
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left panel for controls
        left_panel = ttk.Frame(main_frame, padding="5", width=300)
        left_panel.pack(side=tk.LEFT, fill=tk.Y)
        
        # Button to select files
        select_btn = ttk.Button(left_panel, text="Select Images", command=self.select_files)
        select_btn.pack(pady=10, fill=tk.X)
        
        # Label to show number of selected files
        self.files_label = ttk.Label(left_panel, text="No files selected")
        self.files_label.pack(pady=5)
        
        # Settings frame
        settings_frame = ttk.LabelFrame(left_panel, text="Animation Settings", padding="10")
        settings_frame.pack(pady=10, fill=tk.X)
        
        # Interval setting
        ttk.Label(settings_frame, text="Frame Interval (ms):").pack(anchor="w")
        interval_slider = ttk.Scale(settings_frame, from_=50, to=500, variable=self.interval, orient=tk.HORIZONTAL)
        interval_slider.pack(fill=tk.X)
        ttk.Label(settings_frame, textvariable=self.interval).pack(anchor="e")
        
        # FPS setting
        ttk.Label(settings_frame, text="FPS:").pack(anchor="w", pady=(10, 0))
        fps_slider = ttk.Scale(settings_frame, from_=1, to=30, variable=self.fps, orient=tk.HORIZONTAL)
        fps_slider.pack(fill=tk.X)
        ttk.Label(settings_frame, textvariable=self.fps).pack(anchor="e")
        
        # Loop setting
        loop_check = ttk.Checkbutton(settings_frame, text="Loop Animation", variable=self.loop)
        loop_check.pack(pady=10, anchor="w")
        
        # Output format
        ttk.Label(settings_frame, text="Output Format:").pack(anchor="w", pady=(10, 0))
        formats = ["gif", "mp4"]
        format_combo = ttk.Combobox(settings_frame, values=formats, textvariable=self.output_format, state="readonly")
        format_combo.pack(fill=tk.X, pady=5)
        
        # Preview button
        preview_btn = ttk.Button(left_panel, text="Preview Animation", command=self.preview_animation)
        preview_btn.pack(pady=10, fill=tk.X)
        
        # Save button
        save_btn = ttk.Button(left_panel, text="Save Animation", command=self.save_animation)
        save_btn.pack(pady=10, fill=tk.X)
        
        # Right panel for preview
        right_panel = ttk.Frame(main_frame)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Preview area
        preview_frame = ttk.LabelFrame(right_panel, text="Preview", padding="10")
        preview_frame.pack(fill=tk.BOTH, expand=True, padx=10)
        
        self.preview_canvas = tk.Canvas(preview_frame, bg="black")
        self.preview_canvas.pack(fill=tk.BOTH, expand=True)
        
        # Preview navigation
        nav_frame = ttk.Frame(preview_frame)
        nav_frame.pack(fill=tk.X, pady=10)
        
        prev_btn = ttk.Button(nav_frame, text="Previous", command=self.show_prev_image)
        prev_btn.pack(side=tk.LEFT)
        
        self.nav_label = ttk.Label(nav_frame, text="No images")
        self.nav_label.pack(side=tk.LEFT, padx=10, expand=True)
        
        next_btn = ttk.Button(nav_frame, text="Next", command=self.show_next_image)
        next_btn.pack(side=tk.RIGHT)
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def select_files(self):
        filetypes = [
            ("Image files", "*.png;*.jpg;*.jpeg;*.gif"),
            ("PNG", "*.png"),
            ("JPEG", "*.jpg;*.jpeg"),
            ("All files", "*.*")
        ]
        
        files = filedialog.askopenfilenames(
            title="Select Images",
            filetypes=filetypes
        )
        
        if files:
            self.selected_files = list(files)
            self.files_label.config(text=f"{len(self.selected_files)} files selected")
            self.status_var.set(f"Selected {len(self.selected_files)} images")
            self.load_preview_images()
    
    def load_preview_images(self):
        self.preview_images = []
        max_height = 500
        max_width = 650
        
        for file in self.selected_files:
            image = Image.open(file)
            
            # Resize while maintaining aspect ratio
            width, height = image.size
            scale = min(max_width/width, max_height/height)
            new_size = (int(width * scale), int(height * scale))
            
            resized_image = image.resize(new_size, Image.Resampling.LANCZOS)
            tk_image = ImageTk.PhotoImage(resized_image)
            
            self.preview_images.append({
                'path': file,
                'image': tk_image,
                'size': new_size
            })
        
        if self.preview_images:
            self.current_preview_idx = 0
            self.show_current_image()
    
    def show_current_image(self):
        if not self.preview_images:
            return
        
        self.preview_canvas.delete("all")
        img_data = self.preview_images[self.current_preview_idx]
        
        # Center the image on the canvas
        canvas_width = self.preview_canvas.winfo_width()
        canvas_height = self.preview_canvas.winfo_height()
        x = (canvas_width - img_data['size'][0]) // 2
        y = (canvas_height - img_data['size'][1]) // 2
        
        self.preview_canvas.create_image(x, y, anchor=tk.NW, image=img_data['image'])
        self.nav_label.config(text=f"Image {self.current_preview_idx + 1} of {len(self.preview_images)}")
    
    def show_next_image(self):
        if self.preview_images:
            self.current_preview_idx = (self.current_preview_idx + 1) % len(self.preview_images)
            self.show_current_image()
    
    def show_prev_image(self):
        if self.preview_images:
            self.current_preview_idx = (self.current_preview_idx - 1) % len(self.preview_images)
            self.show_current_image()
    
    def preview_animation(self):
        if not self.selected_files:
            messagebox.showinfo("Info", "Please select images first")
            return
        
        # Create a new window for the animation preview
        preview_window = tk.Toplevel(self.root)
        preview_window.title("Animation Preview")
        preview_window.geometry("800x600")
        
        # Create a matplotlib figure
        fig, ax = plt.subplots(figsize=(8, 6))
        plt.subplots_adjust(left=0, bottom=0, right=1, top=1, wspace=0, hspace=0)
        ax.axis('off')
        
        # Create canvas
        canvas = FigureCanvasTkAgg(fig, master=preview_window)
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Load the images
        images = [np.array(Image.open(f)) for f in self.selected_files]
        
        # Create animation
        img_display = ax.imshow(images[0])
        
        def animate(i):
            img_display.set_array(images[i % len(images)])
            return [img_display]
        
        interval = self.interval.get()
        ani = FuncAnimation(fig, animate, frames=len(images), interval=interval, blit=True, repeat=True)
        
        # Add a close button
        close_btn = ttk.Button(preview_window, text="Close Preview", command=preview_window.destroy)
        close_btn.pack(pady=10)
        
        canvas.draw()
    
    def save_animation(self):
        if not self.selected_files:
            messagebox.showinfo("Info", "Please select images first")
            return
        
        output_format = self.output_format.get()
        
        # Set the default extension and file types based on the selected format
        if output_format == "gif":
            default_ext = ".gif"
            filetypes = [("GIF files", "*.gif")]
        else:  # mp4
            default_ext = ".mp4"
            filetypes = [("MP4 files", "*.mp4")]
        
        # Ask for the save location
        save_path = filedialog.asksaveasfilename(
            defaultextension=default_ext,
            filetypes=filetypes,
            title="Save Animation As"
        )
        
        if not save_path:
            return  # User cancelled
        
        self.status_var.set("Creating animation...")
        self.root.update()
        
        try:
            if output_format == "gif":
                images = [Image.open(f) for f in self.selected_files]
                
                # Get the first image's size for consistency
                first_size = images[0].size
                resized_images = []
                
                for img in images:
                    if img.size != first_size:
                        img = img.resize(first_size, Image.Resampling.LANCZOS)
                    resized_images.append(img)
                
                # Save as GIF
                duration = self.interval.get() / 1000.0  # Convert ms to seconds
                resized_images[0].save(
                    save_path,
                    save_all=True,
                    append_images=resized_images[1:],
                    duration=duration,
                    loop=0 if self.loop.get() else 1
                )
                
            else:  # mp4
                # For MP4, we use imageio
                writer = imageio.get_writer(save_path, fps=self.fps.get())
                
                for file in self.selected_files:
                    img = imageio.imread(file)
                    writer.append_data(img)
                
                writer.close()
            
            self.status_var.set(f"Animation saved successfully to {save_path}")
            messagebox.showinfo("Success", f"Animation saved to {save_path}")
            
        except Exception as e:
            self.status_var.set("Error saving animation")
            messagebox.showerror("Error", f"Failed to save animation: {str(e)}")


if __name__ == "__main__":
    root = tk.Tk()
    app = AnimationMaker(root)
    root.mainloop()
