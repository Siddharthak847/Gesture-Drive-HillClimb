import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

CONFIG_FILE = 'config.json'

class ConfigUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Gesture Drive - Settings")
        self.root.geometry("400x500")
        self.root.configure(bg="#1e1e1e")
        
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure("TLabel", background="#1e1e1e", foreground="white", font=("Segoe UI", 10))
        self.style.configure("TEntry", fieldbackground="#333333", foreground="white")
        self.style.configure("TButton", font=("Segoe UI", 10, "bold"))

        self.config = self.load_config()
        self.create_widgets()

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
        return {
            "gestures": {"accelerate": "right", "brake": "left", "nitro": "n", "reset": "r"},
            "thresholds": {"stability": 3, "tilt_angle": 15, "detection_con": 0.8},
            "calibration": {"neutral_tilt": 0}
        }

    def save_config(self):
        try:
            self.config["gestures"]["accelerate"] = self.accel_entry.get()
            self.config["gestures"]["brake"] = self.brake_entry.get()
            self.config["gestures"]["nitro"] = self.nitro_entry.get()
            self.config["thresholds"]["tilt_angle"] = int(self.tilt_entry.get())
            
            with open(CONFIG_FILE, 'w') as f:
                json.dump(self.config, f, indent=4)
            messagebox.showinfo("Success", "Settings saved successfully!")
            self.root.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save settings: {e}")

    def create_widgets(self):
        header = tk.Label(self.root, text="GESTURE MAPPING", font=("Segoe UI", 16, "bold"), bg="#1e1e1e", fg="#00ffcc")
        header.pack(pady=20)

        # Gestures
        self.create_field("Accelerate Key:", self.config["gestures"]["accelerate"], "accel_entry")
        self.create_field("Brake Key:", self.config["gestures"]["brake"], "brake_entry")
        self.create_field("Nitro Key:", self.config["gestures"]["nitro"], "nitro_entry")
        
        divider = tk.Frame(self.root, height=2, bd=1, relief="sunken", bg="#333333")
        divider.pack(fill="x", padx=20, pady=20)

        # Thresholds
        self.create_field("Tilt Sensitivity (Degrees):", self.config["thresholds"]["tilt_angle"], "tilt_entry")

        save_btn = tk.Button(self.root, text="SAVE & START", command=self.save_config, bg="#00ffcc", fg="#1e1e1e", padx=20, pady=10, relief="flat")
        save_btn.pack(pady=30)

    def create_field(self, label_text, default_val, attr_name):
        frame = tk.Frame(self.root, bg="#1e1e1e")
        frame.pack(fill="x", padx=40, pady=5)
        
        lbl = ttk.Label(frame, text=label_text)
        lbl.pack(side="left")
        
        entry = ttk.Entry(frame, width=10)
        entry.insert(0, str(default_val))
        entry.pack(side="right")
        setattr(self, attr_name, entry)

if __name__ == "__main__":
    app = ConfigUI()
    app.root.mainloop()
