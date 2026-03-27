import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import sys
import os
import shutil
import subprocess
import threading
from pathlib import Path
import tempfile
from PIL import Image, ImageTk, ImageOps

# Import drag and drop support
from tkinterdnd2 import TkinterDnD, DND_FILES

VALID_EXTENSIONS = {'.jpg', '.jpeg', '.png'}
REPO_DIR = os.path.expanduser("~/Documents/applemrsharp")
MODEL_PATH = "sharp_2572gikvuh.pt"
CONDA_PREFIX = os.path.expanduser("~/miniconda3/envs/sharp")

class MLSharpApp(TkinterDnD.Tk):
    def __init__(self):
        super().__init__()
        
        self.title("Apple ML Sharp / 3D Gaussians")
        self.geometry("900x600")
        self.minsize(800, 500)
        
        # Styles
        style = ttk.Style(self)
        try:
            style.theme_use('aqua') # Try native Mac theme if available
        except tk.TclError:
            style.theme_use('clam')
            
        style.configure("Title.TLabel", font=("Helvetica", 18, "bold"))
        style.configure("Preview.TLabel", font=("Helvetica", 14), foreground="gray")
        style.configure("Success.TLabel", font=("Helvetica", 16, "bold"), foreground="green")
        
        # Input List
        self.file_paths = []
        self.current_preview_image = None
        
        # UI Setup
        self.create_widgets()
        
        # Process any drag/drop arguments passed from AppleScript wrapper
        if len(sys.argv) > 1:
            for arg in sys.argv[1:]:
                self.add_path(arg)
                
    def create_widgets(self):
        # ---------------- Top Title Bar ----------------
        top_frame = ttk.Frame(self, padding=(15, 15, 15, 5))
        top_frame.pack(fill=tk.X)
        lbl_title = ttk.Label(top_frame, text="Generate 3D Gaussians from Images", style="Title.TLabel")
        lbl_title.pack(anchor=tk.W)
        lbl_desc = ttk.Label(top_frame, text="Select images or folders below. Ensure files are right side up.")
        lbl_desc.pack(anchor=tk.W)
        
        # ---------------- Main Splitter ----------------
        paned_window = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        
        # --- LEFT PANE (Controls & List) ---
        left_pane = ttk.Frame(paned_window, width=320)
        paned_window.add(left_pane, weight=1)
        
        # Buttons Grid (More robust against resizing)
        btn_frame = ttk.Frame(left_pane, padding=(0, 0, 0, 10))
        btn_frame.pack(fill=tk.X)
        btn_frame.columnconfigure(0, weight=1)
        btn_frame.columnconfigure(1, weight=1)
        btn_frame.columnconfigure(2, weight=1)
        
        ttk.Button(btn_frame, text="Files", command=self.browse_files).grid(row=0, column=0, sticky="ew", padx=(0, 2))
        ttk.Button(btn_frame, text="Folders", command=self.browse_folder).grid(row=0, column=1, sticky="ew", padx=2)
        ttk.Button(btn_frame, text="Clear", command=self.clear_list).grid(row=0, column=2, sticky="ew", padx=(2, 0))
        
        # Listbox
        list_scroll = ttk.Scrollbar(left_pane, orient=tk.VERTICAL)
        self.listbox = tk.Listbox(left_pane, selectmode=tk.EXTENDED, yscrollcommand=list_scroll.set, font=("Helvetica", 12))
        list_scroll.config(command=self.listbox.yview)
        
        list_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.listbox.bind('<<ListboxSelect>>', self.on_list_select)
        
        # --- Drag and Drop Registration ---
        # Register the listbox (and optionally left pane) to accept dropped files
        self.listbox.drop_target_register(DND_FILES)
        self.listbox.dnd_bind('<<Drop>>', self.on_drop_files)
        
        # --- RIGHT PANE (Previews) ---
        right_pane = ttk.Frame(paned_window)
        paned_window.add(right_pane, weight=2)
        
        right_splitter = ttk.PanedWindow(right_pane, orient=tk.VERTICAL)
        right_splitter.pack(fill=tk.BOTH, expand=True)
        
        # Input Preview Area (Top Half)
        input_frame = ttk.LabelFrame(right_splitter, text=" Input Image Preview ", padding=10)
        right_splitter.add(input_frame, weight=2) # Weight 2 for image
        
        self.lbl_preview_img = ttk.Label(input_frame, text="Select an image from the list to preview", style="Preview.TLabel", anchor=tk.CENTER)
        self.lbl_preview_img.pack(fill=tk.BOTH, expand=True)
        self.lbl_preview_img.bind("<Configure>", self._resize_preview)
        
        # Output Progress Console Area (Bottom Half)
        output_frame = ttk.LabelFrame(right_splitter, text=" Batch Conversion Progress ", padding=10)
        right_splitter.add(output_frame, weight=1) # Weight 1 for log table
        
        columns = ("file", "status")
        self.tree_progress = ttk.Treeview(output_frame, columns=columns, show="headings", height=8)
        self.tree_progress.heading("file", text="Image File")
        self.tree_progress.heading("status", text="Status")
        self.tree_progress.column("file", width=150, anchor=tk.W)
        self.tree_progress.column("status", width=100, anchor=tk.CENTER)
        
        tree_scroll = ttk.Scrollbar(output_frame, command=self.tree_progress.yview)
        self.tree_progress.config(yscrollcommand=tree_scroll.set)
        
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree_progress.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # ---------------- Bottom Status Bar ----------------
        bot_frame = ttk.Frame(self, padding=(15, 10, 15, 15))
        bot_frame.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.lbl_status = ttk.Label(bot_frame, text="Ready.")
        self.lbl_status.pack(side=tk.TOP, anchor=tk.W, pady=(0, 5))
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(bot_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(side=tk.TOP, fill=tk.X, pady=5)
        
        # Action Buttons Bottom Right
        action_frame = ttk.Frame(bot_frame)
        action_frame.pack(side=tk.RIGHT, pady=5)
        
        # Swap Save and Start button positions
        self.btn_convert = ttk.Button(action_frame, text="Start 3D Conversion", command=self.start_conversion)
        self.btn_convert.pack(side=tk.LEFT, padx=5)
        
        self.btn_save = ttk.Button(action_frame, text="Save Models", command=self.trigger_save_dialog, state=tk.DISABLED)
        self.btn_save.pack(side=tk.RIGHT)

        # State Variables
        self.current_output_tmp = None
        self.raw_preview_img = None
        self._resize_timer = None
        
        # Pack paned_window last so it fills remaining space
        paned_window.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=15, pady=5)

    def add_path(self, path):
        path_obj = Path(path).resolve()
        if path_obj.is_file() and path_obj.suffix.lower() in VALID_EXTENSIONS:
            if str(path_obj) not in self.file_paths:
                self.file_paths.append(str(path_obj))
                self.listbox.insert(tk.END, path_obj.name)
        elif path_obj.is_dir():
            for root, _, files in os.walk(path_obj):
                for file in files:
                    p = Path(root) / file
                    if p.is_file() and p.suffix.lower() in VALID_EXTENSIONS:
                        if str(p) not in self.file_paths:
                            self.file_paths.append(str(p))
                            self.listbox.insert(tk.END, p.name)

    def browse_files(self):
        files = filedialog.askopenfilenames(
            title="Select Images",
            filetypes=[("Images", "*.jpg *.jpeg *.png"), ("All Files", "*.*")]
        )
        for f in files:
            self.add_path(f)
            
    def browse_folder(self):
        folder = filedialog.askdirectory(title="Select Folder full of Images")
        if folder:
            self.add_path(folder)
            
    def clear_list(self):
        self.file_paths.clear()
        self.listbox.delete(0, tk.END)
        self.lbl_preview_img.config(image='', text="Select an image from the list to preview")
        self.current_preview_image = None
        self.raw_preview_img = None
        self.lbl_status.config(text="Ready.")
        self.progress_var.set(0)
        
        for item in self.tree_progress.get_children():
            self.tree_progress.delete(item)
            
        self.btn_save.config(state=tk.DISABLED)
        if self.current_output_tmp and os.path.exists(self.current_output_tmp):
            shutil.rmtree(self.current_output_tmp, ignore_errors=True)
            self.current_output_tmp = None

    def on_drop_files(self, event):
        if event.data:
            files = self.tk.splitlist(event.data)
            for f in files:
                self.add_path(f)
        
    def on_list_select(self, event):
        selection = self.listbox.curselection()
        if not selection:
            return
        
        index = selection[0]
        full_path = self.file_paths[index]
        path_obj = Path(full_path)
        
        if path_obj.is_file():
            self.show_image_preview(path_obj)
        else:
            self.lbl_preview_img.config(image='', text=f"[Directory selected]\n{path_obj.name}\nContains multiple images.")
            self.current_preview_image = None
            self.raw_preview_img = None

    def show_image_preview(self, img_path):
        try:
            img = Image.open(img_path)
            self.raw_preview_img = ImageOps.exif_transpose(img) # Fix rotation issues
            self._execute_resize()
            
        except Exception as e:
            self.lbl_preview_img.config(image='', text=f"Could not load image preview:\n{e}")
            self.current_preview_image = None
            self.raw_preview_img = None

    def _resize_preview(self, event):
        # Debounce to prevent lag during rapid resize
        if self._resize_timer:
            self.after_cancel(self._resize_timer)
        self._resize_timer = self.after(100, self._execute_resize)
            
    def _execute_resize(self):
        if not self.raw_preview_img:
            return
            
        # Get current dimensions of the label pane, ignoring padding limits
        w = max(100, self.lbl_preview_img.winfo_width())
        h = max(100, self.lbl_preview_img.winfo_height())
        
        try:
            # Create a copy so we don't shrink the original forever
            img_copy = self.raw_preview_img.copy()
            img_copy.thumbnail((w, h), Image.Resampling.LANCZOS)
            
            self.current_preview_image = ImageTk.PhotoImage(img_copy)
            self.lbl_preview_img.config(image=self.current_preview_image, text="")
        except Exception as e:
            print(f"Resize failed: {e}")

    def extract_images(self, target_dir):
        images_to_process = []
        for path_str in self.file_paths:
            path_obj = Path(path_str)
            if path_obj.is_file() and path_obj.suffix.lower() in VALID_EXTENSIONS:
                images_to_process.append(path_obj)
                            
        if not images_to_process:
            return 0
            
        for idx, img in enumerate(images_to_process):
            dest_name = f"{img.name}" # Remove idx prefix to keep logs clean
            shutil.copy2(img, Path(target_dir) / dest_name)
            
        return len(images_to_process)

    def populate_tree(self):
        for item in self.tree_progress.get_children():
            self.tree_progress.delete(item)
        for path_str in self.file_paths:
            path_obj = Path(path_str)
            if path_obj.is_file() and path_obj.suffix.lower() in VALID_EXTENSIONS:
                self.tree_progress.insert("", tk.END, iid=path_obj.name, values=(path_obj.name, "Waiting"))

    def update_tree_status(self, file_id, status_text):
        self.after(0, self._update_tree_status_safe, file_id, status_text)
        
    def _update_tree_status_safe(self, file_id, status_text):
        if self.tree_progress.exists(file_id):
            self.tree_progress.set(file_id, column="status", value=status_text)
            self.tree_progress.see(file_id)

    def start_conversion(self):
        if not self.file_paths:
            messagebox.showwarning("No Input", "Please add some files or folders first!")
            return
            
        # UI resets
        self.btn_convert.config(state=tk.DISABLED)
        self.btn_save.config(state=tk.DISABLED)
        self.lbl_status.config(text="Extracting valid images...")
        self.progress_var.set(5)
        
        if self.current_output_tmp and os.path.exists(self.current_output_tmp):
            shutil.rmtree(self.current_output_tmp, ignore_errors=True)
            self.current_output_tmp = None
            
        thread = threading.Thread(target=self.run_mlsharp_pipeline)
        thread.daemon = True
        thread.start()

    def run_mlsharp_pipeline(self):
        output_tmp = tempfile.mkdtemp(prefix="mlsharp_out_")
        self.current_output_tmp = output_tmp
        
        with tempfile.TemporaryDirectory() as input_tmp:
            try:
                self.after(0, self.populate_tree)
                
                num_images = self.extract_images(input_tmp)
                if num_images == 0:
                    self.update_gui_thread_safe("No valid images found!", 0, enable_convert=True)
                    return
                
                self.update_gui_thread_safe(f"Processing {num_images} images...", 10)
                
                env = os.environ.copy()
                env["PATH"] = f"{CONDA_PREFIX}/bin:" + env.get("PATH", "")
                
                cmd = ["sharp", "predict", "-i", input_tmp, "-o", output_tmp, "-c", MODEL_PATH]
                process = subprocess.Popen(cmd, cwd=REPO_DIR, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                
                current_file = None
                processed_count = 0
                
                while True:
                    line = process.stdout.readline()
                    if not line and process.poll() is not None:
                        break
                    
                    if line:
                        line_str = line.strip()
                        # Parse logs to show per-file progress explicitly
                        if "Processing /" in line_str:
                            current_file = Path(line_str.split("Processing ")[-1]).name
                            self.update_tree_status(current_file, "Pre-processing...")
                        elif "Running inference" in line_str and current_file:
                            self.update_tree_status(current_file, "Running Inference...")
                        elif "Saving 3DGS" in line_str and current_file:
                            self.update_tree_status(current_file, "Rotating 180°...")
                        elif "Applying automatic 180" in line_str and current_file:
                            self.update_tree_status(current_file, "✅ Done")
                            processed_count += 1
                            # Update overall bottom progress bar relative to files done
                            overall_prog = 10 + int((processed_count / num_images) * 85)
                            self.update_gui_thread_safe(f"Finished {processed_count}/{num_images} models", overall_prog)
                            current_file = None
                            
                returncode = process.wait()
                
                if returncode != 0:
                    err = process.stderr.read()
                    self.update_gui_thread_safe("Conversion failed!", 0, enable_convert=True)
                    self.show_error("Prediction Error", err)
                    return
                
                self.update_gui_thread_safe("Finished All Files!", 100, enable_convert=True, enable_save=True)
                
            except Exception as e:
                self.update_gui_thread_safe(f"Exception: {str(e)}", 0, enable_convert=True)
                self.show_error("Exception", str(e))

    def update_gui_thread_safe(self, status_text, progress_val, enable_convert=False, enable_save=False):
        self.after(0, self.lbl_status.config, {"text": status_text})
        self.after(0, self.progress_var.set, progress_val)
        if enable_convert:
            self.after(0, self.btn_convert.config, {"state": tk.NORMAL})
        if enable_save:
            self.after(0, self.btn_save.config, {"state": tk.NORMAL})
            
    def trigger_save_dialog(self):
        default_dir = os.path.expanduser("~")
        if self.file_paths:
            default_dir = str(Path(self.file_paths[0]).parent)
            
        save_dir = filedialog.askdirectory(title="Save 3D .ply Models To...", initialdir=default_dir)
        
        if save_dir and self.current_output_tmp and os.path.exists(self.current_output_tmp):
            try:
                count = 0
                for root, _, files in os.walk(self.current_output_tmp):
                    for file in files:
                        src_file = Path(root) / file
                        dst_file = Path(save_dir) / src_file.name
                        counter = 1
                        while dst_file.exists():
                            dst_file = Path(save_dir) / f"{src_file.stem}_{counter}{src_file.suffix}"
                            counter += 1
                        shutil.copy2(src_file, dst_file)
                        count += 1
                
                messagebox.showinfo("Saved!", f"✅ Successfully saved {count} models to:\n{save_dir}")
                
            except Exception as e:
                messagebox.showerror("Save Error", f"❌ Failed to save files: {e}")
        else:
            pass # Save cancelled
            
    def show_error(self, title, message):
        self.after(0, messagebox.showerror, title, message)

if __name__ == "__main__":
    app = MLSharpApp()
    # Bring window to front
    app.lift()
    app.attributes('-topmost',True)
    app.after_idle(app.attributes,'-topmost',False)
    app.mainloop()
