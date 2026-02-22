"""
Ana uygulama başlatıcı
"""
import os
import sys
import tkinter as tk
from tkinter import messagebox
import psycopg2
import bcrypt

# Windows DPI Awareness - Yüksek çözünürlük desteği
if sys.platform == 'win32':
    try:
        import ctypes
        # DPI Awareness aktif et
        ctypes.windll.shcore.SetProcessDpiAwareness(2)  # PROCESS_PER_MONITOR_DPI_AWARE
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

# Tkinter için ortam değişkenleri (Windows)
if sys.platform == 'win32':
    python_dir = os.path.dirname(sys.executable)
    tcl_dir = os.path.join(python_dir, 'tcl')
    if os.path.exists(tcl_dir):
        os.environ['TCL_LIBRARY'] = os.path.join(tcl_dir, 'tcl8.6')
        os.environ['TK_LIBRARY'] = os.path.join(tcl_dir, 'tk8.6')

from config import Config
from database import DatabaseManager
from auth_screen import ConnectionScreen, LoginScreen
from main_screen import MainScreen

class Application:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(Config.APP_TITLE)
        
        # Ekran boyutunu al
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Responsive boyut hesapla
        window_width = min(1400, int(screen_width * 0.85))
        window_height = min(800, int(screen_height * 0.85))
        
        self.root.geometry(f"{window_width}x{window_height}")
        self.root.minsize(900, 600)
        self.root.configure(bg=Config.COLOR_BG_PRIMARY)
        
        # Yeniden boyutlandırma izni
        self.root.resizable(True, True)
        
        # Pencereyi ortala
        self.center_window(window_width, window_height)
        
        # Veritabanı yöneticisi
        self.db = DatabaseManager()
        
        # Başlangıç ekranı
        self.show_connection_screen()
    
    def center_window(self, width, height):
        """Pencereyi ekranın ortasına getir"""
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def show_connection_screen(self):
        """Veritabanı bağlantı ekranı"""
        def on_connected():
            # Bağlantı başarılı olunca şifreleri düzelt
            if messagebox.askyesno("Şifre Düzeltme", 
                                "Mevcut kullanıcıların şifrelerini güncellemek ister misiniz?\n\n"
                                "(İlk kurulumda bir kez yapılmalı)"):
                self.fix_passwords_once()
            self.show_login_screen()
        
        ConnectionScreen(self.root, on_connected).show()
    
    def show_login_screen(self):
        """Login ekranı"""
        LoginScreen(self.root, self.show_main_screen).show()
    
    def show_main_screen(self, user_data):
        """Ana ekran"""
        MainScreen(self.root, user_data, self.show_login_screen).show()
    
    def run(self):
        """Uygulamayı başlat"""
        # Kapanış eventi
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()
    
    def on_closing(self):
        """Uygulama kapatılırken"""
        if messagebox.askokcancel("Çıkış", "Uygulamadan çıkmak istediğinize emin misiniz?"):
            try:
                self.db.close_all_connections()
            except:
                pass
            self.root.destroy()

    def fix_passwords_once(self):
        """Tek seferlik şifre düzeltme (ilk çalıştırmada)"""
        try:
            from database import DatabaseOperations
            db_ops = DatabaseOperations()
            count = db_ops.fix_existing_passwords()
            messagebox.showinfo("Başarılı", f"{count} kullanıcının şifresi güncellendi!")
        except Exception as e:
            messagebox.showerror("Hata", f"Şifre güncelleme hatası:\n{str(e)}")

if __name__ == "__main__":
    try:
        app = Application()
        app.run()
    except Exception as e:
        messagebox.showerror("Kritik Hata", f"Uygulama başlatılamadı:\n{str(e)}")
        sys.exit(1)

    