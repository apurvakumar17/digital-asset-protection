import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading
from .stego import encode_text, decode_text
from .crypto import encrypt_data, decrypt_data
from .utils import create_payload, parse_payload

class SteganographyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Invisible Watermarking & Steganography Engine")
        self.root.geometry("600x500")
        self.root.resizable(False, False)

        style = ttk.Style()
        style.theme_use('clam')

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        self.encode_tab = ttk.Frame(self.notebook)
        self.decode_tab = ttk.Frame(self.notebook)

        self.notebook.add(self.encode_tab, text='Encode Data')
        self.notebook.add(self.decode_tab, text='Decode Data')

        self.setup_encode_tab()
        self.setup_decode_tab()

    def setup_encode_tab(self):
        # Input Image
        ttk.Label(self.encode_tab, text="Host Image:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.enc_host_img_var = tk.StringVar()
        ttk.Entry(self.encode_tab, textvariable=self.enc_host_img_var, width=40).grid(row=0, column=1, padx=10, pady=10)
        ttk.Button(self.encode_tab, text="Browse", command=lambda: self.browse_file(self.enc_host_img_var)).grid(row=0, column=2, padx=10, pady=10)

        # Output Image
        ttk.Label(self.encode_tab, text="Output Image (PNG):").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.enc_out_img_var = tk.StringVar()
        ttk.Entry(self.encode_tab, textvariable=self.enc_out_img_var, width=40).grid(row=1, column=1, padx=10, pady=10)
        ttk.Button(self.encode_tab, text="Save As", command=lambda: self.save_file(self.enc_out_img_var)).grid(row=1, column=2, padx=10, pady=10)

        # Secret Message
        ttk.Label(self.encode_tab, text="Secret Message:").grid(row=2, column=0, padx=10, pady=10, sticky="nw")
        self.enc_msg_text = tk.Text(self.encode_tab, height=5, width=30)
        self.enc_msg_text.grid(row=2, column=1, padx=10, pady=10)

        # Password (Optional)
        ttk.Label(self.encode_tab, text="Password (Optional):").grid(row=3, column=0, padx=10, pady=10, sticky="w")
        self.enc_pass_var = tk.StringVar()
        ttk.Entry(self.encode_tab, textvariable=self.enc_pass_var, show="*", width=20).grid(row=3, column=1, padx=10, sticky="w")

        # Encode Button
        self.enc_btn = ttk.Button(self.encode_tab, text="Encode & Save", command=self.run_encoding)
        self.enc_btn.grid(row=4, column=1, pady=20)

    def setup_decode_tab(self):
        # Encoded Image
        ttk.Label(self.decode_tab, text="Encoded Image:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.dec_host_img_var = tk.StringVar()
        ttk.Entry(self.decode_tab, textvariable=self.dec_host_img_var, width=40).grid(row=0, column=1, padx=10, pady=10)
        ttk.Button(self.decode_tab, text="Browse", command=lambda: self.browse_file(self.dec_host_img_var)).grid(row=0, column=2, padx=10, pady=10)

        # Password (Optional)
        ttk.Label(self.decode_tab, text="Password (Optional):").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.dec_pass_var = tk.StringVar()
        ttk.Entry(self.decode_tab, textvariable=self.dec_pass_var, show="*", width=20).grid(row=1, column=1, padx=10, sticky="w")

        # Decode Button
        self.dec_btn = ttk.Button(self.decode_tab, text="Extract Data", command=self.run_decoding)
        self.dec_btn.grid(row=2, column=1, pady=20)

        # Result Display
        ttk.Label(self.decode_tab, text="Extracted Final Message:").grid(row=3, column=0, padx=10, pady=10, sticky="nw")
        self.dec_msg_text = tk.Text(self.decode_tab, height=7, width=40, state=tk.DISABLED)
        self.dec_msg_text.grid(row=3, column=1, columnspan=2, padx=10, pady=10, sticky="w")

    def browse_file(self, var):
        filename = filedialog.askopenfilename(title="Select File", filetypes=(("Image files", "*.png *.jpg *.jpeg"), ("All files", "*.*")))
        if filename:
            var.set(filename)

    def save_file(self, var):
        filename = filedialog.asksaveasfilename(defaultextension=".png", title="Save As", filetypes=(("PNG files", "*.png"), ("All files", "*.*")))
        if filename:
            var.set(filename)

    def run_encoding(self):
        host = self.enc_host_img_var.get()
        out = self.enc_out_img_var.get()
        msg = self.enc_msg_text.get("1.0", tk.END).strip()
        pwd = self.enc_pass_var.get()

        if not host or not out or not msg:
            messagebox.showerror("Error", "Please fill out host image, output image, and message fields.")
            return

        def task():
            try:
                self.enc_btn.config(state=tk.DISABLED)
                payload = create_payload(msg, "GUI User")
                if pwd:
                    payload = encrypt_data(payload, pwd)
                
                encode_text(host, payload, out)
                messagebox.showinfo("Success", "Data encoded successfully into the image!")
            except Exception as e:
                messagebox.showerror("Encoding Error", str(e))
            finally:
                self.enc_btn.config(state=tk.NORMAL)

        threading.Thread(target=task, daemon=True).start()

    def run_decoding(self):
        host = self.dec_host_img_var.get()
        pwd = self.dec_pass_var.get()

        if not host:
            messagebox.showerror("Error", "Please select an encoded image.")
            return

        def task():
            try:
                self.dec_btn.config(state=tk.DISABLED)
                raw_payload = decode_text(host)
                if pwd:
                    raw_payload = decrypt_data(raw_payload, pwd)

                data = parse_payload(raw_payload)
                final_msg = f"Message: {data.get('message', raw_payload)}"
                if data.get('author'): final_msg += f"\nAuthor: {data['author']}"
                if data.get('timestamp'): final_msg += f"\nTimestamp: {data['timestamp']}"

                self.dec_msg_text.config(state=tk.NORMAL)
                self.dec_msg_text.delete("1.0", tk.END)
                self.dec_msg_text.insert(tk.END, final_msg)
                self.dec_msg_text.config(state=tk.DISABLED)
                
                messagebox.showinfo("Success", "Data extracted successfully!")

            except Exception as e:
                messagebox.showerror("Decoding Error", str(e))
            finally:
                self.dec_btn.config(state=tk.NORMAL)

        threading.Thread(target=task, daemon=True).start()

def main():
    root = tk.Tk()
    app = SteganographyApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
