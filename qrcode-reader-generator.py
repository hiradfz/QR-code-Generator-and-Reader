#imports
import cv2
import qrcode
import tkinter as tk
from tkinter import filedialog, messagebox
from pyzbar import pyzbar
from PIL import Image, ImageTk

#main class

class QRApp:
    """Main app: dark theme + page switching (Home / Create / Read)."""

    # Dark theme colors
    BG = "#1e1e1e"
    PANEL = "#2d2d2d"
    TEXT = "#ffffff"
    MUTED = "#aaaaaa"
    ACCENT = "#00c853"
    BLUE = "#2979ff"
    RED = "#d9534f"

    def __init__(self, root):
        self.root = root
        self.root.title("QR Code Generator & Reader")
        self.root.geometry("700x650")
        self.root.configure(bg=self.BG)
        self.root.resizable(False, False)

        self._build_header()
        self._build_pages()
        self.show_page("home")

    #UI SETUP

    def _build_header(self):
        tk.Label(self.root, text="QR Code Tool", font=("Segoe UI", 20, "bold"),
                 bg=self.BG, fg=self.TEXT).pack(pady=(15, 5))

    def _build_pages(self):
        self.container = tk.Frame(self.root, bg=self.BG)
        self.container.pack(fill="both", expand=True)

        self.pages = {}
        for name in ("home", "create", "read"):
            page = tk.Frame(self.container, bg=self.BG)
            page.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.pages[name] = page

        self._build_home_page()
        self._build_create_page()
        self._build_read_page()

    #  PAGE 1: HOME ----------

    def _build_home_page(self):
        page = self.pages["home"]

        tk.Label(page, text="What would you like to do?", font=("Segoe UI", 14),
                 bg=self.BG, fg=self.MUTED).pack(pady=(60, 30))

        tk.Button(page, text="✚  Create QR Code", font=("Segoe UI", 15, "bold"),
                  bg=self.BLUE, fg="white", activebackground="#1565c0",
                  activeforeground="white", relief="flat", cursor="hand2",
                  width=22, height=2,
                  command=lambda: self.show_page("create")).pack(pady=12)

        tk.Button(page, text="📷  Read QR Code", font=("Segoe UI", 15, "bold"),
                  bg=self.ACCENT, fg="white", activebackground="#009624",
                  activeforeground="white", relief="flat", cursor="hand2",
                  width=22, height=2,
                  command=lambda: self.show_page("read")).pack(pady=12)

    #  PAGE 2: CREATE QR 

    def _build_create_page(self):
        page = self.pages["create"]
        self.qr_image_ref = None

        # Back button
        tk.Button(page, text="← Back", font=("Segoe UI", 11),
                  bg=self.PANEL, fg=self.TEXT, relief="flat", cursor="hand2",
                  command=lambda: self.show_page("home")).place(x=15, y=10)

        # Input field
        tk.Label(page, text="Enter text or URL:", font=("Segoe UI", 12),
                 bg=self.BG, fg=self.TEXT).pack(pady=(45, 5))

        self.create_entry = tk.Entry(page, font=("Consolas", 13), bg=self.PANEL,
                                     fg=self.TEXT, insertbackground=self.TEXT,
                                     relief="flat", justify="center")
        self.create_entry.pack(pady=8, ipady=6, padx=80, fill="x")
        self.create_entry.bind("<Return>", lambda e: self.generate_qr())

        # Buttons
        btn_frame = tk.Frame(page, bg=self.BG)
        btn_frame.pack(pady=8)

        tk.Button(btn_frame, text="Generate", font=("Segoe UI", 12, "bold"),
                  bg=self.ACCENT, fg="white", relief="flat", cursor="hand2",
                  padx=15, command=self.generate_qr).pack(side="left", padx=5)

        tk.Button(btn_frame, text="Save Image", font=("Segoe UI", 12),
                  bg=self.PANEL, fg=self.TEXT, relief="flat", cursor="hand2",
                  padx=15, command=self.save_qr).pack(side="left", padx=5)

        # QR display area
        self.qr_label = tk.Label(page, bg=self.PANEL, relief="solid", bd=1)
        self.qr_label.pack(pady=15)

        # Status
        self.create_status = tk.Label(page, text="", font=("Segoe UI", 10),
                                      bg=self.BG, fg=self.ACCENT)
        self.create_status.pack()

    def generate_qr(self):
        text = self.create_entry.get().strip()
        if not text:
            self.create_status.config(text="Please enter some text first!", fg=self.RED)
            return

        qr = qrcode.QRCode(version=1, box_size=8, border=4)
        qr.add_data(text)
        qr.make(fit=True)
        img = qr.make_image(fill_color="#ffffff", back_color="#1e1e1e").convert("RGB")

        self.last_qr_image = img  # keep for saving
        img_tk = ImageTk.PhotoImage(img)
        self.qr_label.config(image=img_tk)
        self.qr_label.image = img_tk
        self.create_status.config(text="QR Code generated!", fg=self.ACCENT)

    def save_qr(self):
        if not hasattr(self, "last_qr_image"):
            self.create_status.config(text="Generate a QR code first!", fg=self.RED)
            return
        path = filedialog.asksaveasfilename(defaultextension=".png",
                                            filetypes=[("PNG files", "*.png")])
        if path:
            self.last_qr_image.save(path)
            self.create_status.config(text=f"Saved to {path}", fg=self.ACCENT)

    #PAGE 3: READ QR 

    def _build_read_page(self):
        page = self.pages["read"]
        self.camera = None

        tk.Button(page, text="← Back", font=("Segoe UI", 11),
                  bg=self.PANEL, fg=self.TEXT, relief="flat", cursor="hand2",
                  command=lambda: self.show_page("home")).place(x=15, y=10)

        tk.Label(page, text="Point your camera at a QR / Barcode",
                 font=("Segoe UI", 12), bg=self.BG, fg=self.TEXT).pack(pady=(45, 5))

        self.video_label = tk.Label(page, bg=self.PANEL, relief="solid", bd=1)
        self.video_label.pack(pady=10)

        # Result display
        result_frame = tk.Frame(page, bg=self.PANEL, padx=15, pady=10)
        result_frame.pack(pady=8, fill="x", padx=40)

        self.read_result = tk.Label(result_frame, text="Scanning...",
                                    font=("Consolas", 12), bg=self.PANEL,
                                    fg=self.MUTED, wraplength=560)
        self.read_result.pack()

    #PAGE SWITCHING 

    def show_page(self, name):
        # Stop camera when leaving the read page
        if name != "read":
            self.stop_camera()
        # Clear scan result when entering read page
        if name == "read":
            self.read_result.config(text="Scanning...", fg=self.MUTED)
            self.start_camera()

        self.pages[name].tkraise()

    #CAMERA

    def start_camera(self):
        if self.camera is None:
            self.camera = cv2.VideoCapture(0)
            if not self.camera.isOpened():
                self.read_result.config(text="Error: Camera not found!", fg=self.RED)
                return
        self.update_camera_frame()

    def update_camera_frame(self):
        if self.camera is None or not self.camera.isOpened():
            return

        ret, frame = self.camera.read()
        if ret:
            # Decode barcodes
            for barcode in pyzbar.decode(frame):
                x, y, w, h = barcode.rect
                data = barcode.data.decode("utf-8")
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 200, 83), 2)
                cv2.putText(frame, data, (x, y - 8), cv2.FONT_HERSHEY_SIMPLEX,
                            0.7, (0, 255, 0), 2)
                self.read_result.config(text=f"Found: {data}", fg=self.ACCENT)

            # Show frame
            frame = cv2.resize(frame, (480, 360))
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img_tk = ImageTk.PhotoImage(image=Image.fromarray(rgb))
            self.video_label.config(image=img_tk)
            self.video_label.image = img_tk

        self.root.after(20, self.update_camera_frame)

    def stop_camera(self):
        if self.camera is not None:
            self.camera.release()
            self.camera = None


if __name__ == "__main__":
    root = tk.Tk()
    app = QRApp(root)
    root.mainloop()