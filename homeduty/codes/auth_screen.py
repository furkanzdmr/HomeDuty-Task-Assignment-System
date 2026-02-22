"""
Modern Dark Theme Kimlik Doğrulama Ekranları
Minimalist ve Şık Tasarım
"""
import tkinter as tk
from tkinter import messagebox, Canvas, ttk
from config import Config
from database import DatabaseManager, DatabaseOperations


class LoginScreen:
    """Modern Dark Theme Login Ekranı"""
    
    def __init__(self, root, on_success):
        self.root = root
        self.on_success = on_success
        self.db_ops = DatabaseOperations()
        
    def show(self):
        """Dark theme login ekranı"""
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Ana koyu arka plan
        main_frame = tk.Frame(self.root, bg=Config.COLOR_BG_PRIMARY)
        main_frame.pack(fill='both', expand=True)
        
        # Ortadaki login kartı
        self.root.update_idletasks()
        
        # Login container - koyu kart
        card_width = 420
        card = tk.Frame(main_frame, bg=Config.COLOR_BG_SECONDARY)
        card.place(relx=0.5, rely=0.5, anchor='center', width=card_width)
        
        # Kart içeriği
        content = tk.Frame(card, bg=Config.COLOR_BG_SECONDARY)
        content.pack(fill='both', expand=True, padx=50, pady=50)
        
        # Başlık
        tk.Label(content,
                text="Giriş Yap",
                font=(Config.FONT_FAMILY, 28, 'bold'),
                bg=Config.COLOR_BG_SECONDARY,
                fg=Config.COLOR_TEXT_PRIMARY).pack(anchor='w', pady=(0, 8))
        
        tk.Label(content,
                text="Hesabınıza erişin",
                font=(Config.FONT_FAMILY, 12),
                bg=Config.COLOR_BG_SECONDARY,
                fg=Config.COLOR_TEXT_SECONDARY).pack(anchor='w', pady=(0, 35))
        
        # Email alanı
        tk.Label(content,
                text="E-posta",
                font=(Config.FONT_FAMILY, 11, 'bold'),
                bg=Config.COLOR_BG_SECONDARY,
                fg=Config.COLOR_TEXT_PRIMARY).pack(anchor='w', pady=(0, 8))
        
        email_frame = tk.Frame(content, bg=Config.COLOR_BG_TERTIARY)
        email_frame.pack(fill='x', pady=(0, 20))
        
        self.email_entry = tk.Entry(email_frame,
                                   font=(Config.FONT_FAMILY, 12),
                                   relief='flat',
                                   bg=Config.COLOR_BG_TERTIARY,
                                   fg=Config.COLOR_TEXT_PRIMARY,
                                   insertbackground=Config.COLOR_PRIMARY,
                                   bd=0)
        self.email_entry.pack(fill='x', ipady=14, ipadx=15)
        
        # Şifre alanı
        tk.Label(content,
                text="Şifre",
                font=(Config.FONT_FAMILY, 11, 'bold'),
                bg=Config.COLOR_BG_SECONDARY,
                fg=Config.COLOR_TEXT_PRIMARY).pack(anchor='w', pady=(0, 8))
        
        pass_frame = tk.Frame(content, bg=Config.COLOR_BG_TERTIARY)
        pass_frame.pack(fill='x', pady=(0, 15))
        
        self.password_entry = tk.Entry(pass_frame,
                                      font=(Config.FONT_FAMILY, 12),
                                      relief='flat',
                                      bg=Config.COLOR_BG_TERTIARY,
                                      fg=Config.COLOR_TEXT_PRIMARY,
                                      insertbackground=Config.COLOR_PRIMARY,
                                      show='●',
                                      bd=0)
        self.password_entry.pack(fill='x', ipady=14, ipadx=15)
        
        # Şifreyi göster
        self.show_pass_var = tk.BooleanVar()
        
        check = tk.Checkbutton(content,
                              text="Şifreyi göster",
                              variable=self.show_pass_var,
                              command=self.toggle_password,
                              font=(Config.FONT_FAMILY, 10),
                              bg=Config.COLOR_BG_SECONDARY,
                              fg=Config.COLOR_TEXT_SECONDARY,
                              activebackground=Config.COLOR_BG_SECONDARY,
                              activeforeground=Config.COLOR_TEXT_SECONDARY,
                              selectcolor=Config.COLOR_BG_TERTIARY,
                              cursor='hand2')
        check.pack(anchor='w', pady=(0, 30))
        
        # Giriş butonu
        login_btn = tk.Button(content,
                             text="Giriş Yap",
                             font=(Config.FONT_FAMILY, 12, 'bold'),
                             bg=Config.COLOR_PRIMARY,
                             fg='white',
                             activebackground=Config.COLOR_SECONDARY,
                             activeforeground='white',
                             relief='flat',
                             cursor='hand2',
                             pady=14,
                             command=self.login)
        login_btn.pack(fill='x', pady=(0, 25))
        
        # Hover efekti
        login_btn.bind('<Enter>', lambda e: login_btn.configure(bg=Config.COLOR_SECONDARY))
        login_btn.bind('<Leave>', lambda e: login_btn.configure(bg=Config.COLOR_PRIMARY))
        
        # Enter tuşu
        self.password_entry.bind('<Return>', lambda e: self.login())
        self.email_entry.bind('<Return>', lambda e: self.password_entry.focus())
        
        # Kayıt ol linki
        register_frame = tk.Frame(content, bg=Config.COLOR_BG_SECONDARY)
        register_frame.pack()
        
        tk.Label(register_frame,
                text="Hesabınız yok mu?",
                font=(Config.FONT_FAMILY, 11),
                bg=Config.COLOR_BG_SECONDARY,
                fg=Config.COLOR_TEXT_SECONDARY).pack(side='left', padx=(0, 5))
        
        register_link = tk.Label(register_frame,
                                text="Kayıt Ol",
                                font=(Config.FONT_FAMILY, 11, 'bold'),
                                bg=Config.COLOR_BG_SECONDARY,
                                fg=Config.COLOR_PRIMARY,
                                cursor='hand2')
        register_link.pack(side='left')
        register_link.bind('<Button-1>', lambda e: self.show_register())
        register_link.bind('<Enter>', lambda e: register_link.config(fg=Config.COLOR_SECONDARY))
        register_link.bind('<Leave>', lambda e: register_link.config(fg=Config.COLOR_PRIMARY))
        
        # Alt bilgi
        footer = tk.Label(main_frame,
                         text=f"Aile Görev Yönetimi v{Config.APP_VERSION}",
                         font=(Config.FONT_FAMILY, 10),
                         bg=Config.COLOR_BG_PRIMARY,
                         fg=Config.COLOR_TEXT_MUTED)
        footer.pack(side='bottom', pady=20)
    
    def toggle_password(self):
        show = '' if self.show_pass_var.get() else '●'
        self.password_entry.config(show=show)
        
    def login(self):
        """Giriş yap"""
        email = self.email_entry.get().strip()
        password = self.password_entry.get()
        
        if not email or not password:
            messagebox.showwarning("Uyarı", "Lütfen tüm alanları doldurun!")
            return
        
        try:
            user = self.db_ops.authenticate_user(email, password)
            
            if user:
                messagebox.showinfo("Başarılı", f"Hoş geldiniz, {user['name']}!")
                self.on_success(user)
            else:
                messagebox.showerror("Hata", "E-posta veya şifre hatalı!")
                self.password_entry.delete(0, 'end')
        except Exception as e:
            messagebox.showerror("Hata", f"Giriş yapılamadı:\n{str(e)}")
    
    def show_register(self):
        """Kayıt ekranını göster"""
        RegisterScreen(self.root, lambda: self.show()).show()


class RegisterScreen:
    """Modern Dark Theme Kayıt Ekranı"""
    
    def __init__(self, root, on_back):
        self.root = root
        self.on_back = on_back
        self.db_ops = DatabaseOperations()
    
    def show(self):
        """Dark theme kayıt ekranı"""
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Ana koyu arka plan
        main_frame = tk.Frame(self.root, bg=Config.COLOR_BG_PRIMARY)
        main_frame.pack(fill='both', expand=True)
        
        # Kayıt kartı
        card = tk.Frame(main_frame, bg=Config.COLOR_BG_SECONDARY)
        card.place(relx=0.5, rely=0.5, anchor='center', width=500)
        
        content = tk.Frame(card, bg=Config.COLOR_BG_SECONDARY)
        content.pack(fill='both', expand=True, padx=50, pady=40)
        
        # Başlık
        tk.Label(content,
                text="Kayıt Ol",
                font=(Config.FONT_FAMILY, 26, 'bold'),
                bg=Config.COLOR_BG_SECONDARY,
                fg=Config.COLOR_TEXT_PRIMARY).pack(anchor='w', pady=(0, 5))
        
        tk.Label(content,
                text="Yeni hesap oluşturun",
                font=(Config.FONT_FAMILY, 11),
                bg=Config.COLOR_BG_SECONDARY,
                fg=Config.COLOR_TEXT_SECONDARY).pack(anchor='w', pady=(0, 25))
        
        # Form alanları
        self.entries = {}
        
        fields = [
            ("Ad", "name", False),
            ("Soyad", "surname", False),
            ("E-posta", "email", False),
            ("Şifre", "password", True)
        ]
        
        for label, key, is_password in fields:
            tk.Label(content,
                    text=label,
                    font=(Config.FONT_FAMILY, 10, 'bold'),
                    bg=Config.COLOR_BG_SECONDARY,
                    fg=Config.COLOR_TEXT_PRIMARY).pack(anchor='w', pady=(0, 5))
            
            entry_frame = tk.Frame(content, bg=Config.COLOR_BG_TERTIARY)
            entry_frame.pack(fill='x', pady=(0, 12))
            
            entry = tk.Entry(entry_frame,
                           font=(Config.FONT_FAMILY, 11),
                           relief='flat',
                           bg=Config.COLOR_BG_TERTIARY,
                           fg=Config.COLOR_TEXT_PRIMARY,
                           insertbackground=Config.COLOR_PRIMARY,
                           show='●' if is_password else '',
                           bd=0)
            entry.pack(fill='x', ipady=12, ipadx=12)
            self.entries[key] = entry
        
        # Rol seçimi
        tk.Label(content,
                text="Rol",
                font=(Config.FONT_FAMILY, 10, 'bold'),
                bg=Config.COLOR_BG_SECONDARY,
                fg=Config.COLOR_TEXT_PRIMARY).pack(anchor='w', pady=(0, 5))
        
        style = ttk.Style()
        style.configure('Dark.TCombobox', 
                       fieldbackground=Config.COLOR_BG_TERTIARY,
                       background=Config.COLOR_BG_TERTIARY,
                       foreground=Config.COLOR_TEXT_PRIMARY)
        
        self.role_combo = ttk.Combobox(content, 
                                       values=['Anne', 'Baba', 'Cocuk', 'Diger'],
                                       state='readonly',
                                       font=(Config.FONT_FAMILY, 11))
        self.role_combo.current(2)
        self.role_combo.pack(fill='x', ipady=8, pady=(0, 12))
        
        # Doğum tarihi
        tk.Label(content,
                text="Doğum Tarihi",
                font=(Config.FONT_FAMILY, 10, 'bold'),
                bg=Config.COLOR_BG_SECONDARY,
                fg=Config.COLOR_TEXT_PRIMARY).pack(anchor='w', pady=(0, 5))
        
        date_frame = tk.Frame(content, bg=Config.COLOR_BG_SECONDARY)
        date_frame.pack(fill='x', pady=(0, 20))
        
        self.year_spin = tk.Spinbox(date_frame, from_=1950, to=2025, width=8,
                                    font=(Config.FONT_FAMILY, 11), relief='flat',
                                    bg=Config.COLOR_BG_TERTIARY, 
                                    fg=Config.COLOR_TEXT_PRIMARY,
                                    buttonbackground=Config.COLOR_BG_ELEVATED,
                                    bd=0)
        self.year_spin.pack(side='left', ipady=8, padx=(0, 10))
        self.year_spin.delete(0, 'end')
        self.year_spin.insert(0, '2000')
        
        self.month_spin = tk.Spinbox(date_frame, from_=1, to=12, width=5,
                                     font=(Config.FONT_FAMILY, 11), format='%02.0f',
                                     relief='flat', 
                                     bg=Config.COLOR_BG_TERTIARY,
                                     fg=Config.COLOR_TEXT_PRIMARY,
                                     buttonbackground=Config.COLOR_BG_ELEVATED,
                                     bd=0)
        self.month_spin.pack(side='left', ipady=8, padx=10)
        self.month_spin.delete(0, 'end')
        self.month_spin.insert(0, '01')
        
        self.day_spin = tk.Spinbox(date_frame, from_=1, to=31, width=5,
                                   font=(Config.FONT_FAMILY, 11), format='%02.0f',
                                   relief='flat',
                                   bg=Config.COLOR_BG_TERTIARY,
                                   fg=Config.COLOR_TEXT_PRIMARY,
                                   buttonbackground=Config.COLOR_BG_ELEVATED,
                                   bd=0)
        self.day_spin.pack(side='left', ipady=8, padx=10)
        self.day_spin.delete(0, 'end')
        self.day_spin.insert(0, '01')
        
        # Butonlar
        btn_frame = tk.Frame(content, bg=Config.COLOR_BG_SECONDARY)
        btn_frame.pack(fill='x', pady=(10, 0))
        
        # Kayıt ol butonu
        register_btn = tk.Button(btn_frame,
                                text="Kayıt Ol",
                                font=(Config.FONT_FAMILY, 11, 'bold'),
                                bg=Config.COLOR_SUCCESS,
                                fg='white',
                                activebackground='#059669',
                                relief='flat',
                                cursor='hand2',
                                pady=12,
                                command=self.register)
        register_btn.pack(side='left', fill='x', expand=True, padx=(0, 10))
        
        # Geri butonu
        back_btn = tk.Button(btn_frame,
                            text="Geri",
                            font=(Config.FONT_FAMILY, 11, 'bold'),
                            bg=Config.COLOR_BG_ELEVATED,
                            fg=Config.COLOR_TEXT_PRIMARY,
                            activebackground=Config.COLOR_HOVER,
                            relief='flat',
                            cursor='hand2',
                            pady=12,
                            command=self.on_back)
        back_btn.pack(side='left', fill='x', expand=True)
    
    def register(self):
        """Kayıt işlemi"""
        try:
            name = self.entries['name'].get().strip()
            surname = self.entries['surname'].get().strip()
            email = self.entries['email'].get().strip()
            password = self.entries['password'].get()
            role = self.role_combo.get()
            
            if not all([name, surname, email, password, role]):
                messagebox.showwarning("Uyarı", "Lütfen tüm alanları doldurun!")
                return
            
            birth_date = f"{self.year_spin.get()}-{self.month_spin.get().zfill(2)}-{self.day_spin.get().zfill(2)}"
            
            hashed_password = DatabaseManager.hash_password(password)
            user_id = self.db_ops.add_user(name, surname, role, birth_date, email, hashed_password)
            
            if user_id:
                messagebox.showinfo("Başarılı", "Hesabınız oluşturuldu!\nGiriş yapabilirsiniz.")
                self.on_back()
            else:
                messagebox.showerror("Hata", "Kayıt başarısız!")
        except Exception as e:
            messagebox.showerror("Hata", f"Kayıt yapılamadı:\n{str(e)}")


class ConnectionScreen:
    """Modern Dark Theme Veritabanı Bağlantı Ekranı"""
    
    def __init__(self, root, on_success):
        self.root = root
        self.on_success = on_success
        self.db = DatabaseManager()
    
    def show(self):
        """Dark theme bağlantı ekranı"""
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Ana koyu arka plan
        main_frame = tk.Frame(self.root, bg=Config.COLOR_BG_PRIMARY)
        main_frame.pack(fill='both', expand=True)
        
        # Bağlantı kartı
        card = tk.Frame(main_frame, bg=Config.COLOR_BG_SECONDARY)
        card.place(relx=0.5, rely=0.5, anchor='center', width=450)
        
        content = tk.Frame(card, bg=Config.COLOR_BG_SECONDARY)
        content.pack(fill='both', expand=True, padx=50, pady=45)
        
        # Başlık
        tk.Label(content,
                text="Veritabanı Bağlantısı",
                font=(Config.FONT_FAMILY, 22, 'bold'),
                bg=Config.COLOR_BG_SECONDARY,
                fg=Config.COLOR_TEXT_PRIMARY).pack(anchor='w', pady=(0, 5))
        
        tk.Label(content,
                text="PostgreSQL bilgilerinizi girin",
                font=(Config.FONT_FAMILY, 11),
                bg=Config.COLOR_BG_SECONDARY,
                fg=Config.COLOR_TEXT_SECONDARY).pack(anchor='w', pady=(0, 30))
        
        # Form alanları
        fields = [
            ("Host", "localhost"),
            ("Port", "5432"),
            ("Database", ""),
            ("Kullanıcı", ""),
            ("Şifre", "")
        ]
        
        self.entries = {}
        
        for label, default in fields:
            tk.Label(content,
                    text=label,
                    font=(Config.FONT_FAMILY, 10, 'bold'),
                    bg=Config.COLOR_BG_SECONDARY,
                    fg=Config.COLOR_TEXT_PRIMARY).pack(anchor='w', pady=(0, 5))
            
            entry_frame = tk.Frame(content, bg=Config.COLOR_BG_TERTIARY)
            entry_frame.pack(fill='x', pady=(0, 12))
            
            is_password = label == "Şifre"
            entry = tk.Entry(entry_frame,
                           font=(Config.FONT_FAMILY, 11),
                           relief='flat',
                           bg=Config.COLOR_BG_TERTIARY,
                           fg=Config.COLOR_TEXT_PRIMARY,
                           insertbackground=Config.COLOR_PRIMARY,
                           show='●' if is_password else '',
                           bd=0)
            entry.pack(fill='x', ipady=12, ipadx=12)
            
            if default:
                entry.insert(0, default)
            
            self.entries[label] = entry
        
        # Bağlan butonu
        connect_btn = tk.Button(content,
                               text="Bağlan",
                               font=(Config.FONT_FAMILY, 12, 'bold'),
                               bg=Config.COLOR_PRIMARY,
                               fg='white',
                               activebackground=Config.COLOR_SECONDARY,
                               relief='flat',
                               cursor='hand2',
                               pady=14,
                               command=self.connect)
        connect_btn.pack(fill='x', pady=(15, 0))
        
        # Hover efekti
        connect_btn.bind('<Enter>', lambda e: connect_btn.configure(bg=Config.COLOR_SECONDARY))
        connect_btn.bind('<Leave>', lambda e: connect_btn.configure(bg=Config.COLOR_PRIMARY))
        
        # Alt bilgi
        footer = tk.Label(main_frame,
                         text=f"Aile Görev Yönetimi v{Config.APP_VERSION}",
                         font=(Config.FONT_FAMILY, 10),
                         bg=Config.COLOR_BG_PRIMARY,
                         fg=Config.COLOR_TEXT_MUTED)
        footer.pack(side='bottom', pady=20)
    
    def connect(self):
        """Veritabanına bağlan"""
        try:
            self.db.connect(
                host=self.entries["Host"].get() or 'localhost',
                port=self.entries["Port"].get() or '5432',
                database=self.entries["Database"].get(),
                user=self.entries["Kullanıcı"].get(),
                password=self.entries["Şifre"].get()
            )
            messagebox.showinfo("Başarılı", "Veritabanına bağlandı!")
            self.on_success()
        except Exception as e:
            messagebox.showerror("Bağlantı Hatası", str(e))