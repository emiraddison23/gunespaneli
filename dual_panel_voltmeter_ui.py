import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import serial
import serial.tools.list_ports
import threading
import time
from datetime import datetime
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import re


class DualPanelVoltmeterUI:
    def __init__(self, root):
        self.root = root
        self.root.title("İki Panel Voltaj Ölçüm Sistemi")
        self.root.geometry("1200x800")

        # Bağlantı değişkenleri
        self.arduino = None
        self.connected = False
        self.running = False

        # Veri tamponları (son 200 değer)
        self.panel1_voltage = []
        self.panel2_voltage = []
        self.max_data_points = 200

        # UI oluştur
        self._create_widgets()
        self._refresh_ports()

    def _create_widgets(self):
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill="both", expand=True)

        # Bağlantı satırı
        conn = ttk.LabelFrame(main, text="Arduino Bağlantısı", padding=10)
        conn.pack(fill="x", pady=(0, 10))

        ttk.Label(conn, text="Port:").grid(row=0, column=0, padx=5)
        self.port_var = tk.StringVar()
        self.port_combo = ttk.Combobox(conn, textvariable=self.port_var, width=20)
        self.port_combo.grid(row=0, column=1, padx=5)

        ttk.Label(conn, text="Baud:").grid(row=0, column=2, padx=(20, 5))
        self.baud_var = tk.StringVar(value="9600")
        self.baud_combo = ttk.Combobox(conn, textvariable=self.baud_var, width=10,
                                       values=["9600", "19200", "38400", "57600", "115200"])
        self.baud_combo.grid(row=0, column=3, padx=5)

        ttk.Button(conn, text="Portları Yenile", command=self._refresh_ports).grid(row=0, column=4, padx=5)
        self.connect_btn = ttk.Button(conn, text="Bağlan", command=self._connect)
        self.connect_btn.grid(row=0, column=5, padx=5)
        self.disconnect_btn = ttk.Button(conn, text="Kes", command=self._disconnect, state="disabled")
        self.disconnect_btn.grid(row=0, column=6, padx=5)
        self.status_label = ttk.Label(conn, text="Bağlantı Yok", foreground="red")
        self.status_label.grid(row=0, column=7, padx=(20, 0))

        # Sol panel: Kontroller
        left = ttk.LabelFrame(main, text="Kontrol", padding=10)
        left.pack(side="left", fill="y", padx=(0, 10))

        self.start_btn = ttk.Button(left, text="Ölçümü Başlat", command=self._start, state="disabled", width=20)
        self.start_btn.pack(pady=5)
        self.stop_btn = ttk.Button(left, text="Durdur", command=self._stop, state="disabled", width=20)
        self.stop_btn.pack(pady=5)

        ttk.Separator(left, orient="horizontal").pack(fill="x", pady=10)

        # Son değerler gösterimi
        ttk.Label(left, text="Son Değerler", font=("Arial", 10, "bold")).pack(pady=(10, 5))
        
        panel1_frame = ttk.LabelFrame(left, text="Panel 1", padding=5)
        panel1_frame.pack(fill="x", pady=5)
        self.panel1_value_label = ttk.Label(panel1_frame, text="0.00 V", font=("Arial", 14, "bold"), foreground="blue")
        self.panel1_value_label.pack()

        panel2_frame = ttk.LabelFrame(left, text="Panel 2", padding=5)
        panel2_frame.pack(fill="x", pady=5)
        self.panel2_value_label = ttk.Label(panel2_frame, text="0.00 V", font=("Arial", 14, "bold"), foreground="green")
        self.panel2_value_label.pack()

        # Sağ panel: Grafikler
        right = ttk.Frame(main)
        right.pack(side="right", fill="both", expand=True)

        # Panel 1 grafiği
        panel1_graph_frame = ttk.LabelFrame(right, text="Panel 1 Voltaj Grafiği", padding=5)
        panel1_graph_frame.pack(fill="both", expand=True, pady=(0, 10))

        self.fig1 = Figure(figsize=(10, 4), dpi=100)
        self.ax1 = self.fig1.add_subplot(111)
        self.ax1.set_xlabel("Örnek Sayısı", fontsize=10)
        self.ax1.set_ylabel("Voltaj (V)", fontsize=10)
        self.ax1.set_title("Panel 1 Voltaj Değişimi", fontsize=12, fontweight="bold")
        self.ax1.grid(True, alpha=0.3)
        (self.line1,) = self.ax1.plot([], [], color="#007bff", linewidth=2, label="Panel 1")
        self.ax1.legend()
        self.canvas1 = FigureCanvasTkAgg(self.fig1, master=panel1_graph_frame)
        self.canvas1.get_tk_widget().pack(fill="both", expand=True)

        # Panel 2 grafiği
        panel2_graph_frame = ttk.LabelFrame(right, text="Panel 2 Voltaj Grafiği", padding=5)
        panel2_graph_frame.pack(fill="both", expand=True, pady=(0, 10))

        self.fig2 = Figure(figsize=(10, 4), dpi=100)
        self.ax2 = self.fig2.add_subplot(111)
        self.ax2.set_xlabel("Örnek Sayısı", fontsize=10)
        self.ax2.set_ylabel("Voltaj (V)", fontsize=10)
        self.ax2.set_title("Panel 2 Voltaj Değişimi", fontsize=12, fontweight="bold")
        self.ax2.grid(True, alpha=0.3)
        (self.line2,) = self.ax2.plot([], [], color="#28a745", linewidth=2, label="Panel 2")
        self.ax2.legend()
        self.canvas2 = FigureCanvasTkAgg(self.fig2, master=panel2_graph_frame)
        self.canvas2.get_tk_widget().pack(fill="both", expand=True)

        # Log alanı
        log_frame = ttk.LabelFrame(right, text="Sistem Logu", padding=5)
        log_frame.pack(fill="both", expand=True)
        self.log_text = scrolledtext.ScrolledText(log_frame, height=6)
        self.log_text.pack(fill="both", expand=True)

    def _refresh_ports(self):
        ports = serial.tools.list_ports.comports()
        values = [p.device for p in ports]
        self.port_combo["values"] = values
        if values:
            self.port_combo.current(0)

    def _connect(self):
        try:
            port = self.port_var.get()
            baud = int(self.baud_var.get())
            if not port:
                messagebox.showerror("Hata", "Lütfen bir port seçin")
                return
            self.arduino = serial.Serial(port, baud, timeout=1)
            time.sleep(2)  # Arduino'nun başlaması için bekle
            self.connected = True
            self.status_label.config(text="Bağlı", foreground="green")
            self.connect_btn.config(state="disabled")
            self.disconnect_btn.config(state="normal")
            self.start_btn.config(state="normal")
            self._log(f"Bağlandı: {port} @ {baud} baud")
        except Exception as e:
            messagebox.showerror("Bağlantı Hatası", str(e))
            self._log(f"Bağlantı hatası: {e}")

    def _disconnect(self):
        self._stop()
        if self.arduino and self.arduino.is_open:
            self.arduino.close()
        self.connected = False
        self.status_label.config(text="Bağlantı Yok", foreground="red")
        self.connect_btn.config(state="normal")
        self.disconnect_btn.config(state="disabled")
        self.start_btn.config(state="disabled")
        self._log("Bağlantı kesildi")

    def _start(self):
        if not self.connected:
            return
        self.running = True
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        threading.Thread(target=self._read_loop, daemon=True).start()
        self._log("Ölçüm başlatıldı")

    def _stop(self):
        self.running = False
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self._log("Ölçüm durduruldu")

    def _read_loop(self):
        buffer = ""
        while self.running and self.connected:
            try:
                if self.arduino and self.arduino.in_waiting > 0:
                    data = self.arduino.readline().decode("utf-8", errors="ignore")
                    buffer += data
                    
                    # Satır satır işle
                    while "\n" in buffer:
                        line, buffer = buffer.split("\n", 1)
                        line = line.strip()
                        if line:
                            self._process_line(line)
                
                time.sleep(0.01)  # CPU kullanımını azalt
            except Exception as e:
                self._log(f"Okuma hatası: {e}")
                break

    def _process_line(self, line):
        """Arduino'dan gelen satırı parse et"""
        # Format: "Panel 1 Voltaj: X.XX V" veya "Panel 2 Voltaj: X.XX V"
        panel1_match = re.search(r"Panel 1 Voltaj:\s*([\d.]+)\s*V", line, re.IGNORECASE)
        panel2_match = re.search(r"Panel 2 Voltaj:\s*([\d.]+)\s*V", line, re.IGNORECASE)
        
        if panel1_match:
            try:
                voltage = float(panel1_match.group(1))
                self.panel1_voltage.append(voltage)
                if len(self.panel1_voltage) > self.max_data_points:
                    self.panel1_voltage.pop(0)
                self.panel1_value_label.config(text=f"{voltage:.2f} V")
                self._update_graph1()
                self._log(f"Panel 1: {voltage:.2f} V")
            except ValueError:
                pass
        
        elif panel2_match:
            try:
                voltage = float(panel2_match.group(1))
                self.panel2_voltage.append(voltage)
                if len(self.panel2_voltage) > self.max_data_points:
                    self.panel2_voltage.pop(0)
                self.panel2_value_label.config(text=f"{voltage:.2f} V")
                self._update_graph2()
                self._log(f"Panel 2: {voltage:.2f} V")
            except ValueError:
                pass

    def _update_graph1(self):
        """Panel 1 grafiğini güncelle"""
        if not self.panel1_voltage:
            return
        
        x_data = list(range(len(self.panel1_voltage)))
        self.line1.set_data(x_data, self.panel1_voltage)
        
        # Eksen sınırlarını ayarla
        if len(self.panel1_voltage) > 0:
            y_min = min(self.panel1_voltage)
            y_max = max(self.panel1_voltage)
            y_range = y_max - y_min
            if y_range < 0.1:  # Çok küçük aralık varsa
                y_center = (y_min + y_max) / 2
                y_min = y_center - 0.5
                y_max = y_center + 0.5
            else:
                y_min -= y_range * 0.1
                y_max += y_range * 0.1
            
            self.ax1.set_xlim(max(0, len(self.panel1_voltage) - self.max_data_points), len(self.panel1_voltage))
            self.ax1.set_ylim(y_min, y_max)
        
        self.canvas1.draw()

    def _update_graph2(self):
        """Panel 2 grafiğini güncelle"""
        if not self.panel2_voltage:
            return
        
        x_data = list(range(len(self.panel2_voltage)))
        self.line2.set_data(x_data, self.panel2_voltage)
        
        # Eksen sınırlarını ayarla
        if len(self.panel2_voltage) > 0:
            y_min = min(self.panel2_voltage)
            y_max = max(self.panel2_voltage)
            y_range = y_max - y_min
            if y_range < 0.1:  # Çok küçük aralık varsa
                y_center = (y_min + y_max) / 2
                y_min = y_center - 0.5
                y_max = y_center + 0.5
            else:
                y_min -= y_range * 0.1
                y_max += y_range * 0.1
            
            self.ax2.set_xlim(max(0, len(self.panel2_voltage) - self.max_data_points), len(self.panel2_voltage))
            self.ax2.set_ylim(y_min, y_max)
        
        self.canvas2.draw()

    def _log(self, msg):
        """Log mesajı ekle"""
        t = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{t}] {msg}\n")
        self.log_text.see(tk.END)
        # Log çok uzarsa eski satırları sil
        if int(self.log_text.index('end-1c').split('.')[0]) > 100:
            self.log_text.delete('1.0', '50.0')


def main():
    root = tk.Tk()
    app = DualPanelVoltmeterUI(root)
    
    def on_close():
        if app.connected:
            app._disconnect()
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_close)
    root.mainloop()


if __name__ == "__main__":
    main()
