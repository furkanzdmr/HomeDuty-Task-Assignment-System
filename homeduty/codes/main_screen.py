"""
Modern Dark Theme Ana Ekran
Minimalist ve Şık Tasarım
"""
import tkinter as tk
from tkinter import ttk, messagebox, Canvas
from config import Config
from database import DatabaseOperations


class StatsCard(tk.Frame):
    """Modern istatistik kartı - dark tema"""
    def __init__(self, parent, icon, title, value, color, **kwargs):
        super().__init__(parent, bg=Config.COLOR_BG_TERTIARY, cursor='hand2', **kwargs)
        
        content = tk.Frame(self, bg=Config.COLOR_BG_TERTIARY)
        content.pack(fill='both', expand=True, padx=20, pady=18)
        
        top = tk.Frame(content, bg=Config.COLOR_BG_TERTIARY)
        top.pack(fill='x')
        
        icon_label = tk.Label(top,
                             text=icon,
                             font=(Config.FONT_FAMILY, 24),
                             bg=Config.COLOR_BG_TERTIARY,
                             fg=color)
        icon_label.pack(side='left', padx=(0, 15))
        
        value_frame = tk.Frame(top, bg=Config.COLOR_BG_TERTIARY)
        value_frame.pack(side='left', fill='both', expand=True)
        
        tk.Label(value_frame,
                text=str(value),
                font=(Config.FONT_FAMILY, 28, 'bold'),
                bg=Config.COLOR_BG_TERTIARY,
                fg=Config.COLOR_TEXT_PRIMARY).pack(anchor='w')
        
        tk.Label(value_frame,
                text=title,
                font=(Config.FONT_FAMILY, 11),
                bg=Config.COLOR_BG_TERTIARY,
                fg=Config.COLOR_TEXT_SECONDARY).pack(anchor='w')


class ModernTreeview(ttk.Treeview):
    """Modern tablo - dark tema"""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure("Dark.Treeview",
                        background=Config.COLOR_BG_TERTIARY,
                        foreground=Config.COLOR_TEXT_PRIMARY,
                        fieldbackground=Config.COLOR_BG_TERTIARY,
                        borderwidth=0,
                        rowheight=42,
                        font=(Config.FONT_FAMILY, 10))
        
        style.configure("Dark.Treeview.Heading",
                        background=Config.COLOR_BG_ELEVATED,
                        foreground=Config.COLOR_TEXT_PRIMARY,
                        borderwidth=0,
                        padding=(10, 12),
                        font=(Config.FONT_FAMILY, 10, 'bold'))
        
        style.map("Dark.Treeview.Heading",
                  background=[('active', Config.COLOR_HOVER)])
        
        style.map('Dark.Treeview',
                  background=[('selected', Config.COLOR_PRIMARY)],
                  foreground=[('selected', 'white')])
        
        self.configure(style="Dark.Treeview")


class MainScreen:
    def __init__(self, root, user_data, on_logout):
        self.root = root
        self.user_data = user_data
        self.on_logout = on_logout
        self.db_ops = DatabaseOperations()
        self.content_frame = None
        self.active_menu = None
        self.menu_buttons = {}
        
    def show(self):
        """Dark theme ana ekran"""
        for widget in self.root.winfo_children():
            widget.destroy()
        
        main_container = tk.Frame(self.root, bg=Config.COLOR_BG_PRIMARY)
        main_container.pack(fill='both', expand=True)
        
        self.create_top_panel(main_container)
        
        bottom_container = tk.Frame(main_container, bg=Config.COLOR_BG_PRIMARY)
        bottom_container.pack(fill='both', expand=True)
        
        self.create_sidebar(bottom_container)
        
        self.content_frame = tk.Frame(bottom_container, bg=Config.COLOR_BG_PRIMARY)
        self.content_frame.pack(side='right', fill='both', expand=True)
        
        self.show_dashboard()
    
    def create_top_panel(self, parent):
        """Üst panel"""
        top_frame = tk.Frame(parent, bg=Config.COLOR_BG_SECONDARY, height=80)
        top_frame.pack(fill='x')
        top_frame.pack_propagate(False)
        
        user_frame = tk.Frame(top_frame, bg=Config.COLOR_BG_SECONDARY)
        user_frame.pack(side='left', padx=30, fill='y')
        
        user_content = tk.Frame(user_frame, bg=Config.COLOR_BG_SECONDARY)
        user_content.pack(expand=True)
        
        avatar_size = 46
        avatar = tk.Canvas(user_content, width=avatar_size, height=avatar_size, 
                          bg=Config.COLOR_BG_SECONDARY, highlightthickness=0)
        avatar.pack(side='left', padx=(0, 15))
        avatar.create_oval(2, 2, avatar_size-2, avatar_size-2, 
                          fill=Config.COLOR_PRIMARY, outline='')
        initial = self.user_data['name'][0].upper() if self.user_data['name'] else 'U'
        avatar.create_text(avatar_size//2, avatar_size//2, text=initial, 
                          fill='white', font=(Config.FONT_FAMILY, 16, 'bold'))
        
        info_frame = tk.Frame(user_content, bg=Config.COLOR_BG_SECONDARY)
        info_frame.pack(side='left')
        
        tk.Label(info_frame,
                text=self.user_data['name'],
                font=(Config.FONT_FAMILY, 14, 'bold'),
                bg=Config.COLOR_BG_SECONDARY,
                fg=Config.COLOR_TEXT_PRIMARY).pack(anchor='w')
        
        perm_text = "Yönetici" if self.is_parent() else "Kullanıcı"
        perm_color = Config.COLOR_SUCCESS if self.is_parent() else Config.COLOR_WARNING
        
        tk.Label(info_frame,
                text=perm_text,
                font=(Config.FONT_FAMILY, 11),
                bg=Config.COLOR_BG_SECONDARY,
                fg=perm_color).pack(anchor='w')
        
        btn_frame = tk.Frame(top_frame, bg=Config.COLOR_BG_SECONDARY)
        btn_frame.pack(side='right', padx=30)
        
        leader_btn = tk.Button(btn_frame,
                              text="Liderlik",
                              font=(Config.FONT_FAMILY, 10, 'bold'),
                              bg=Config.COLOR_WARNING,
                              fg='white',
                              activebackground='#D97706',
                              relief='flat',
                              cursor='hand2',
                              padx=16,
                              pady=8,
                              command=self.show_leaderboard)
        leader_btn.pack(side='left', padx=5)
        
        logout_btn = tk.Button(btn_frame,
                              text="Çıkış",
                              font=(Config.FONT_FAMILY, 10, 'bold'),
                              bg=Config.COLOR_DANGER,
                              fg='white',
                              activebackground='#DC2626',
                              relief='flat',
                              cursor='hand2',
                              padx=16,
                              pady=8,
                              command=self.logout)
        logout_btn.pack(side='left', padx=5)
    
    def create_sidebar(self, parent):
        """Sidebar"""
        sidebar_width = 220
        
        sidebar = tk.Frame(parent, bg=Config.COLOR_BG_SECONDARY, width=sidebar_width)
        sidebar.pack(side='left', fill='y')
        sidebar.pack_propagate(False)
        
        menu_header = tk.Frame(sidebar, bg=Config.COLOR_BG_SECONDARY)
        menu_header.pack(fill='x', pady=25, padx=20)
        
        tk.Label(menu_header,
                text="MENÜ",
                font=(Config.FONT_FAMILY, 10, 'bold'),
                bg=Config.COLOR_BG_SECONDARY,
                fg=Config.COLOR_TEXT_MUTED).pack(anchor='w')
        
        # Menü öğeleri - Görev Yönetimi KALDIRILDI
        menus = [
            ("Dashboard", self.show_dashboard, True),
            ("Aktif Görevler", self.show_active_tasks, True),
            ("Tamamlanan", self.show_completed_tasks, True),
            ("Başarısız", self.show_failed_tasks, True),
        ]
        
        if self.is_parent():
            menus.extend([
                ("---", None, True),
                ("Yeni Görev", self.show_add_task, True),
                ("Görev Yönetimi", self.show_task_management, True),
                ("Onay Bekleyenler", self.show_pending_approvals, True),
                ("İstatistikler", self.show_statistics, True),
                ("Kullanıcılar", self.show_user_management, True),
            ])
        
        menus.append(("---", None, True))
        menus.append(("Profilim", self.show_profile, True))
        
        for text, command, show in menus:
            if not show:
                continue
            if text == "---":
                sep = tk.Frame(sidebar, height=1, bg=Config.COLOR_BORDER)
                sep.pack(fill='x', padx=20, pady=10)
            else:
                self.create_menu_item(sidebar, text, command)
    
    def create_menu_item(self, parent, text, command):
        """Menü öğesi"""
        btn = tk.Frame(parent, bg=Config.COLOR_BG_SECONDARY, cursor='hand2')
        btn.pack(fill='x', pady=1)
        
        content = tk.Frame(btn, bg=Config.COLOR_BG_SECONDARY)
        content.pack(fill='x', padx=15, pady=12)
        
        label = tk.Label(content,
                        text=text,
                        font=(Config.FONT_FAMILY, 11),
                        bg=Config.COLOR_BG_SECONDARY,
                        fg=Config.COLOR_TEXT_SECONDARY,
                        anchor='w')
        label.pack(side='left', fill='x')
        
        self.menu_buttons[text] = {'frame': btn, 'content': content, 'label': label}
        
        def on_enter(e):
            if self.active_menu != text:
                btn.configure(bg=Config.COLOR_HOVER)
                content.configure(bg=Config.COLOR_HOVER)
                label.configure(bg=Config.COLOR_HOVER, fg=Config.COLOR_TEXT_PRIMARY)
        
        def on_leave(e):
            if self.active_menu != text:
                btn.configure(bg=Config.COLOR_BG_SECONDARY)
                content.configure(bg=Config.COLOR_BG_SECONDARY)
                label.configure(bg=Config.COLOR_BG_SECONDARY, fg=Config.COLOR_TEXT_SECONDARY)
        
        def on_click(e):
            if self.active_menu and self.active_menu in self.menu_buttons:
                prev = self.menu_buttons[self.active_menu]
                prev['frame'].configure(bg=Config.COLOR_BG_SECONDARY)
                prev['content'].configure(bg=Config.COLOR_BG_SECONDARY)
                prev['label'].configure(bg=Config.COLOR_BG_SECONDARY, 
                                       fg=Config.COLOR_TEXT_SECONDARY)
            
            self.active_menu = text
            btn.configure(bg=Config.COLOR_ACTIVE)
            content.configure(bg=Config.COLOR_ACTIVE)
            label.configure(bg=Config.COLOR_ACTIVE, fg=Config.COLOR_PRIMARY)
            
            if command:
                command()
        
        for widget in [btn, content, label]:
            widget.bind('<Enter>', on_enter)
            widget.bind('<Leave>', on_leave)
            widget.bind('<Button-1>', on_click)
    
    def is_parent(self):
        return self.user_data.get('permission', '') == 'Parent'
    
    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    def create_page_header(self, title, subtitle=""):
        """Sayfa başlığı"""
        header = tk.Frame(self.content_frame, bg=Config.COLOR_BG_PRIMARY)
        header.pack(fill='x', padx=30, pady=(25, 15))
        
        tk.Label(header,
                text=title,
                font=(Config.FONT_FAMILY, 24, 'bold'),
                bg=Config.COLOR_BG_PRIMARY,
                fg=Config.COLOR_TEXT_PRIMARY).pack(anchor='w')
        
        if subtitle:
            tk.Label(header,
                    text=subtitle,
                    font=(Config.FONT_FAMILY, 12),
                    bg=Config.COLOR_BG_PRIMARY,
                    fg=Config.COLOR_TEXT_SECONDARY).pack(anchor='w', pady=(5, 0))
    
    def show_dashboard(self):
        """Dashboard"""
        self.clear_content()
        self.active_menu = "Dashboard"
        
        self.create_page_header("Dashboard", "Genel bakış ve istatistikler")
        
        stats_container = tk.Frame(self.content_frame, bg=Config.COLOR_BG_PRIMARY)
        stats_container.pack(fill='x', padx=30, pady=10)
        
        try:
            active_tasks = len(self.db_ops.get_user_tasks(self.user_data['id'], 'active'))
            completed_tasks = len(self.db_ops.get_user_tasks(self.user_data['id'], 'completed'))
            failed_tasks = len(self.db_ops.get_user_tasks(self.user_data['id'], 'failed'))
            user_info = self.db_ops.get_user_info(self.user_data['id'])
            total_xp = user_info[0][4] if user_info else 0
        except Exception as e:
            print(f"Dashboard veri hatası: {e}")
            active_tasks = completed_tasks = failed_tasks = total_xp = 0
        
        stats_data = [
            ("📝", "Aktif Görevler", active_tasks, Config.COLOR_INFO),
            ("✅", "Tamamlanan", completed_tasks, Config.COLOR_SUCCESS),
            ("❌", "Başarısız", failed_tasks, Config.COLOR_DANGER),
            ("⭐", "Toplam Puan", total_xp, Config.COLOR_WARNING),
        ]
        
        for i, (icon, title, value, color) in enumerate(stats_data):
            card = StatsCard(stats_container, icon, title, value, color)
            card.grid(row=0, column=i, padx=8, pady=10, sticky='nsew')
        
        for i in range(4):
            stats_container.grid_columnconfigure(i, weight=1)
        
        self.show_recent_tasks()
    
    def show_recent_tasks(self):
        """Son görevler tablosu"""
        container = tk.Frame(self.content_frame, bg=Config.COLOR_BG_SECONDARY)
        container.pack(fill='both', expand=True, padx=30, pady=20)
        
        header = tk.Frame(container, bg=Config.COLOR_BG_SECONDARY)
        header.pack(fill='x', padx=20, pady=15)
        
        tk.Label(header,
                text="Son Görevlerim",
                font=(Config.FONT_FAMILY, 16, 'bold'),
                bg=Config.COLOR_BG_SECONDARY,
                fg=Config.COLOR_TEXT_PRIMARY).pack(side='left')
        
        see_all = tk.Label(header,
                          text="Tümünü Gör →",
                          font=(Config.FONT_FAMILY, 11),
                          bg=Config.COLOR_BG_SECONDARY,
                          fg=Config.COLOR_PRIMARY,
                          cursor='hand2')
        see_all.pack(side='right')
        see_all.bind('<Button-1>', lambda e: self.show_active_tasks())
        
        tree_frame = tk.Frame(container, bg=Config.COLOR_BG_SECONDARY)
        tree_frame.pack(fill='both', expand=True, padx=20, pady=(0, 20))
        
        columns = ('ID', 'Başlık', 'Tarih', 'Durum')
        tree = ModernTreeview(tree_frame, columns=columns, show='headings', height=8)
        
        tree.column('ID', width=80, anchor='center')
        tree.column('Başlık', width=350)
        tree.column('Tarih', width=150, anchor='center')
        tree.column('Durum', width=120, anchor='center')
        
        for col in columns:
            tree.heading(col, text=col)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        scrollbar.pack(side='right', fill='y')
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(fill='both', expand=True)
        
        try:
            tasks = self.db_ops.get_user_tasks(self.user_data['id'], 'active')[:10]
            for task in tasks:
                tree.insert('', 'end', values=task)
        except Exception as e:
            print(f"Görevler yüklenemedi: {e}")
    
    def show_task_list(self, title, subtitle, status):
        """Görev listesi şablonu"""
        self.clear_content()
        self.create_page_header(title, subtitle)
        
        card = tk.Frame(self.content_frame, bg=Config.COLOR_BG_SECONDARY)
        card.pack(fill='both', expand=True, padx=30, pady=(0, 30))
        
        tree_frame = tk.Frame(card, bg=Config.COLOR_BG_SECONDARY)
        tree_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        columns = ('ID', 'Başlık', 'Tarih', 'Durum')
        tree = ModernTreeview(tree_frame, columns=columns, show='headings', height=12)
        
        tree.column('ID', width=80, anchor='center')
        tree.column('Başlık', width=400)
        tree.column('Tarih', width=150, anchor='center')
        tree.column('Durum', width=120, anchor='center')
        
        for col in columns:
            tree.heading(col, text=col)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        scrollbar.pack(side='right', fill='y')
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(fill='both', expand=True)
        
        try:
            tasks = self.db_ops.get_user_tasks(self.user_data['id'], status)
            for task in tasks:
                tree.insert('', 'end', values=task)
        except Exception as e:
            messagebox.showerror("Hata", str(e))
        
        return tree, card
    
    def show_active_tasks(self):
        """Aktif görevler"""
        self.active_menu = "Aktif Görevler"
        tree, card = self.show_task_list("Aktif Görevlerim", 
                                         "Tamamlanmayı bekleyen görevler", 'active')
        
        btn_frame = tk.Frame(card, bg=Config.COLOR_BG_SECONDARY)
        btn_frame.pack(pady=20)
        
        def complete():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Uyarı", "Lütfen bir görev seçin!")
                return
            
            atama_id = tree.item(selected[0])['values'][0]
            baslik = tree.item(selected[0])['values'][1]
            
            if messagebox.askyesno("Onay", f"'{baslik}' görevini tamamladınız mı?"):
                try:
                    # Yaş kontrolü ile tamamlama
                    result = self.db_ops.complete_task_with_approval_check(
                        atama_id, self.user_data['id']
                    )
                    
                    if result == "approval_required":
                        messagebox.showinfo("Bilgi", 
                            "Görev onay için gönderildi!\n\n"
                            "12 yaşından küçük olduğunuz için ebeveyn onayı gerekiyor.")
                    else:
                        messagebox.showinfo("Başarılı", "Görev tamamlandı!")
                    
                    self.show_active_tasks()
                except Exception as e:
                    messagebox.showerror("Hata", str(e))
        
        complete_btn = tk.Button(btn_frame,
                                text="Görevi Tamamla",
                                font=(Config.FONT_FAMILY, 11, 'bold'),
                                bg=Config.COLOR_SUCCESS,
                                fg='white',
                                activebackground='#059669',
                                relief='flat',
                                cursor='hand2',
                                padx=30,
                                pady=12,
                                command=complete)
        complete_btn.pack()
    
    def show_completed_tasks(self):
        """Tamamlanan görevler"""
        self.active_menu = "Tamamlanan"
        self.show_task_list("Tamamlanan Görevler", 
                           "Başarıyla tamamladığınız görevler", 'completed')
    
    def show_failed_tasks(self):
        """Başarısız görevler"""
        self.active_menu = "Başarısız"
        self.show_task_list("Başarısız Görevler", 
                           "Tamamlanamayan görevler", 'failed')
    
    def show_add_task(self):
        """Yeni görev ekle - AKTİF"""
        if not self.is_parent():
            messagebox.showerror("Yetki Hatası", "Bu işlem için yönetici yetkisi gerekli!")
            return
        
        self.clear_content()
        self.active_menu = "Yeni Görev"
        self.create_page_header("Yeni Görev Ekle", "Aile üyelerine görev atayın")
        
        card = tk.Frame(self.content_frame, bg=Config.COLOR_BG_SECONDARY)
        card.pack(fill='both', expand=True, padx=30, pady=(0, 30))
        
        form_frame = tk.Frame(card, bg=Config.COLOR_BG_SECONDARY)
        form_frame.pack(padx=40, pady=30, fill='x')
        
        # Form alanları
        fields = {}
        
        # Başlık
        tk.Label(form_frame, text="Görev Başlığı", font=(Config.FONT_FAMILY, 10, 'bold'),
                bg=Config.COLOR_BG_SECONDARY, fg=Config.COLOR_TEXT_PRIMARY).pack(anchor='w', pady=(0, 5))
        
        title_frame = tk.Frame(form_frame, bg=Config.COLOR_BG_TERTIARY)
        title_frame.pack(fill='x', pady=(0, 15))
        fields['title'] = tk.Entry(title_frame, font=(Config.FONT_FAMILY, 11), relief='flat',
                                   bg=Config.COLOR_BG_TERTIARY, fg=Config.COLOR_TEXT_PRIMARY,
                                   insertbackground=Config.COLOR_PRIMARY, bd=0)
        fields['title'].pack(fill='x', ipady=12, ipadx=12)
        
        # Açıklama
        tk.Label(form_frame, text="Açıklama", font=(Config.FONT_FAMILY, 10, 'bold'),
                bg=Config.COLOR_BG_SECONDARY, fg=Config.COLOR_TEXT_PRIMARY).pack(anchor='w', pady=(0, 5))
        
        desc_frame = tk.Frame(form_frame, bg=Config.COLOR_BG_TERTIARY)
        desc_frame.pack(fill='x', pady=(0, 15))
        fields['desc'] = tk.Text(desc_frame, height=3, font=(Config.FONT_FAMILY, 11), relief='flat',
                                 bg=Config.COLOR_BG_TERTIARY, fg=Config.COLOR_TEXT_PRIMARY,
                                 insertbackground=Config.COLOR_PRIMARY, bd=0)
        fields['desc'].pack(fill='x', padx=12, pady=12)
        
        # İki kolonlu alanlar
        row1 = tk.Frame(form_frame, bg=Config.COLOR_BG_SECONDARY)
        row1.pack(fill='x', pady=(0, 15))
        
        # Puan
        col1 = tk.Frame(row1, bg=Config.COLOR_BG_SECONDARY)
        col1.pack(side='left', fill='x', expand=True, padx=(0, 10))
        tk.Label(col1, text="Puan", font=(Config.FONT_FAMILY, 10, 'bold'),
                bg=Config.COLOR_BG_SECONDARY, fg=Config.COLOR_TEXT_PRIMARY).pack(anchor='w', pady=(0, 5))
        puan_frame = tk.Frame(col1, bg=Config.COLOR_BG_TERTIARY)
        puan_frame.pack(fill='x')
        fields['puan'] = tk.Spinbox(puan_frame, from_=1, to=100, font=(Config.FONT_FAMILY, 11),
                                    relief='flat', bg=Config.COLOR_BG_TERTIARY, 
                                    fg=Config.COLOR_TEXT_PRIMARY, bd=0)
        fields['puan'].pack(fill='x', ipady=10, ipadx=12)
        fields['puan'].delete(0, 'end')
        fields['puan'].insert(0, '10')
        
        # Ceza
        col2 = tk.Frame(row1, bg=Config.COLOR_BG_SECONDARY)
        col2.pack(side='left', fill='x', expand=True, padx=(10, 0))
        tk.Label(col2, text="Ceza Puanı", font=(Config.FONT_FAMILY, 10, 'bold'),
                bg=Config.COLOR_BG_SECONDARY, fg=Config.COLOR_TEXT_PRIMARY).pack(anchor='w', pady=(0, 5))
        ceza_frame = tk.Frame(col2, bg=Config.COLOR_BG_TERTIARY)
        ceza_frame.pack(fill='x')
        fields['ceza'] = tk.Spinbox(ceza_frame, from_=-50, to=0, font=(Config.FONT_FAMILY, 11),
                                    relief='flat', bg=Config.COLOR_BG_TERTIARY,
                                    fg=Config.COLOR_TEXT_PRIMARY, bd=0)
        fields['ceza'].pack(fill='x', ipady=10, ipadx=12)
        fields['ceza'].delete(0, 'end')
        fields['ceza'].insert(0, '-5')
        
        # İkinci satır - Comboboxlar
        row2 = tk.Frame(form_frame, bg=Config.COLOR_BG_SECONDARY)
        row2.pack(fill='x', pady=(0, 15))
        
        # Tür
        col3 = tk.Frame(row2, bg=Config.COLOR_BG_SECONDARY)
        col3.pack(side='left', fill='x', expand=True, padx=(0, 10))
        tk.Label(col3, text="Tür", font=(Config.FONT_FAMILY, 10, 'bold'),
                bg=Config.COLOR_BG_SECONDARY, fg=Config.COLOR_TEXT_PRIMARY).pack(anchor='w', pady=(0, 5))
        fields['tur'] = ttk.Combobox(col3, values=['Rutin', 'Ozel', 'Acil'], state='readonly',
                                     font=(Config.FONT_FAMILY, 11))
        fields['tur'].current(0)
        fields['tur'].pack(fill='x', ipady=6)
        
        # Sıklık
        col4 = tk.Frame(row2, bg=Config.COLOR_BG_SECONDARY)
        col4.pack(side='left', fill='x', expand=True, padx=(10, 0))
        tk.Label(col4, text="Sıklık", font=(Config.FONT_FAMILY, 10, 'bold'),
                bg=Config.COLOR_BG_SECONDARY, fg=Config.COLOR_TEXT_PRIMARY).pack(anchor='w', pady=(0, 5))
        fields['siklik'] = ttk.Combobox(col4, values=['Gunluk', 'Haftalik', 'Aylik', 'TekSeferlik'],
                                        state='readonly', font=(Config.FONT_FAMILY, 11))
        fields['siklik'].current(0)
        fields['siklik'].pack(fill='x', ipady=6)
        
        # Üçüncü satır
        row3 = tk.Frame(form_frame, bg=Config.COLOR_BG_SECONDARY)
        row3.pack(fill='x', pady=(0, 15))
        
        # Kategori
        col5 = tk.Frame(row3, bg=Config.COLOR_BG_SECONDARY)
        col5.pack(side='left', fill='x', expand=True, padx=(0, 10))
        tk.Label(col5, text="Kategori", font=(Config.FONT_FAMILY, 10, 'bold'),
                bg=Config.COLOR_BG_SECONDARY, fg=Config.COLOR_TEXT_PRIMARY).pack(anchor='w', pady=(0, 5))
        fields['kategori'] = ttk.Combobox(col5, values=['Temizlik', 'Yemek', 'Alisveris', 'Egitim', 'Diger'],
                                          state='readonly', font=(Config.FONT_FAMILY, 11))
        fields['kategori'].current(0)
        fields['kategori'].pack(fill='x', ipady=6)
        
        # Aidiyet
        col6 = tk.Frame(row3, bg=Config.COLOR_BG_SECONDARY)
        col6.pack(side='left', fill='x', expand=True, padx=(10, 0))
        tk.Label(col6, text="Aidiyet", font=(Config.FONT_FAMILY, 10, 'bold'),
                bg=Config.COLOR_BG_SECONDARY, fg=Config.COLOR_TEXT_PRIMARY).pack(anchor='w', pady=(0, 5))
        fields['aidiyet'] = ttk.Combobox(col6, values=['Kisisel', 'Ortak'], state='readonly',
                                         font=(Config.FONT_FAMILY, 11))
        fields['aidiyet'].current(0)
        fields['aidiyet'].pack(fill='x', ipady=6)
        
        # Kaydet butonu
        def save_task():
            title = fields['title'].get().strip()
            desc = fields['desc'].get("1.0", 'end').strip()
            
            if not title:
                messagebox.showwarning("Uyarı", "Görev başlığı gerekli!")
                return
            
            try:
                puan = int(fields['puan'].get())
                ceza = int(fields['ceza'].get())
                
                gorev_id = self.db_ops.add_task(
                    title, desc, puan, ceza,
                    fields['tur'].get(),
                    fields['siklik'].get(),
                    fields['kategori'].get(),
                    fields['aidiyet'].get()
                )
                
                if gorev_id:
                    messagebox.showinfo("Başarılı", f"Görev eklendi! (ID: {gorev_id})")
                    self.show_add_task()  # Formu temizle
                else:
                    messagebox.showerror("Hata", "Görev eklenemedi!")
            except Exception as e:
                messagebox.showerror("Hata", str(e))
        
        btn_frame = tk.Frame(form_frame, bg=Config.COLOR_BG_SECONDARY)
        btn_frame.pack(pady=20)
        
        save_btn = tk.Button(btn_frame,
                            text="Görev Ekle",
                            font=(Config.FONT_FAMILY, 11, 'bold'),
                            bg=Config.COLOR_SUCCESS,
                            fg='white',
                            activebackground='#059669',
                            relief='flat',
                            cursor='hand2',
                            padx=40,
                            pady=12,
                            command=save_task)
        save_btn.pack()
    
    def show_pending_approvals(self):
        """Onay bekleyen görevler - PARENT İÇİN"""
        if not self.is_parent():
            messagebox.showerror("Yetki Hatası", "Bu işlem için yönetici yetkisi gerekli!")
            return
        
        self.clear_content()
        self.active_menu = "Onay Bekleyenler"
        self.create_page_header("Onay Bekleyen Görevler", 
                               "12 yaşından küçük kullanıcıların tamamladığı görevler")
        
        card = tk.Frame(self.content_frame, bg=Config.COLOR_BG_SECONDARY)
        card.pack(fill='both', expand=True, padx=30, pady=(0, 30))
        
        tree_frame = tk.Frame(card, bg=Config.COLOR_BG_SECONDARY)
        tree_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        columns = ('ID', 'Görev', 'Kullanıcı', 'Tarih')
        tree = ModernTreeview(tree_frame, columns=columns, show='headings', height=12)
        
        tree.column('ID', width=80, anchor='center')
        tree.column('Görev', width=300)
        tree.column('Kullanıcı', width=200)
        tree.column('Tarih', width=150, anchor='center')
        
        for col in columns:
            tree.heading(col, text=col)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        scrollbar.pack(side='right', fill='y')
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(fill='both', expand=True)
        
        try:
            tasks = self.db_ops.get_pending_approval_tasks()
            for task in tasks:
                # (atama_id, baslik, ad, soyad, tarih)
                display = (task[0], task[1], f"{task[2]} {task[3]}", task[4])
                tree.insert('', 'end', values=display)
        except Exception as e:
            messagebox.showerror("Hata", str(e))
        
        # Butonlar
        btn_frame = tk.Frame(card, bg=Config.COLOR_BG_SECONDARY)
        btn_frame.pack(pady=20)
        
        def approve():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Uyarı", "Lütfen bir görev seçin!")
                return
            
            atama_id = tree.item(selected[0])['values'][0]
            baslik = tree.item(selected[0])['values'][1]
            
            if messagebox.askyesno("Onay", f"'{baslik}' görevini onaylıyor musunuz?"):
                try:
                    self.db_ops.approve_task(atama_id)
                    messagebox.showinfo("Başarılı", "Görev onaylandı!")
                    self.show_pending_approvals()
                except Exception as e:
                    messagebox.showerror("Hata", str(e))
        
        def reject():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Uyarı", "Lütfen bir görev seçin!")
                return
            
            atama_id = tree.item(selected[0])['values'][0]
            baslik = tree.item(selected[0])['values'][1]
            
            if messagebox.askyesno("Red", f"'{baslik}' görevini reddediyor musunuz?"):
                try:
                    self.db_ops.reject_task(atama_id)
                    messagebox.showinfo("Bilgi", "Görev reddedildi.")
                    self.show_pending_approvals()
                except Exception as e:
                    messagebox.showerror("Hata", str(e))
        
        approve_btn = tk.Button(btn_frame,
                               text="Onayla",
                               font=(Config.FONT_FAMILY, 11, 'bold'),
                               bg=Config.COLOR_SUCCESS,
                               fg='white',
                               activebackground='#059669',
                               relief='flat',
                               cursor='hand2',
                               padx=30,
                               pady=12,
                               command=approve)
        approve_btn.pack(side='left', padx=5)
        
        reject_btn = tk.Button(btn_frame,
                              text="Reddet",
                              font=(Config.FONT_FAMILY, 11, 'bold'),
                              bg=Config.COLOR_DANGER,
                              fg='white',
                              activebackground='#DC2626',
                              relief='flat',
                              cursor='hand2',
                              padx=30,
                              pady=12,
                              command=reject)
        reject_btn.pack(side='left', padx=5)
    
    def show_user_management(self):
        """Kullanıcı yönetimi"""
        if not self.is_parent():
            messagebox.showerror("Yetki Hatası", "Bu işlem için yönetici yetkisi gerekli!")
            return
        
        self.clear_content()
        self.active_menu = "Kullanıcılar"
        self.create_page_header("Kullanıcı Yönetimi", "Aile üyelerini görüntüleyin")
        
        card = tk.Frame(self.content_frame, bg=Config.COLOR_BG_SECONDARY)
        card.pack(fill='both', expand=True, padx=30, pady=(0, 30))
        
        tree_frame = tk.Frame(card, bg=Config.COLOR_BG_SECONDARY)
        tree_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        columns = ('ID', 'Ad', 'Soyad', 'Rol', 'Yetki', 'Puan')
        tree = ModernTreeview(tree_frame, columns=columns, show='headings', height=12)
        
        tree.column('ID', width=60, anchor='center')
        tree.column('Ad', width=150)
        tree.column('Soyad', width=150)
        tree.column('Rol', width=100, anchor='center')
        tree.column('Yetki', width=100, anchor='center')
        tree.column('Puan', width=80, anchor='center')
        
        for col in columns:
            tree.heading(col, text=col)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        scrollbar.pack(side='right', fill='y')
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(fill='both', expand=True)
        
        try:
            users = self.db_ops.get_all_users()
            for user in users:
                tree.insert('', 'end', values=user)
        except Exception as e:
            messagebox.showerror("Hata", str(e))
    
    def show_task_management(self):
        """Görev yönetimi - silme ve arama"""
        if not self.is_parent():
            messagebox.showerror("Yetki Hatası", "Bu işlem için yönetici yetkisi gerekli!")
            return
        
        self.clear_content()
        self.active_menu = "Görev Yönetimi"
        self.create_page_header("Görev Yönetimi", "Görevleri arayın, düzenleyin veya silin")
        
        # Arama çubuğu
        search_frame = tk.Frame(self.content_frame, bg=Config.COLOR_BG_PRIMARY)
        search_frame.pack(fill='x', padx=30, pady=(0, 10))
        
        tk.Label(search_frame,
                text="Görev Ara:",
                font=(Config.FONT_FAMILY, 11, 'bold'),
                bg=Config.COLOR_BG_PRIMARY,
                fg=Config.COLOR_TEXT_PRIMARY).pack(side='left', padx=(0, 10))
        
        search_entry = tk.Entry(search_frame,
                               font=(Config.FONT_FAMILY, 11),
                               relief='flat',
                               bg=Config.COLOR_BG_TERTIARY,
                               fg=Config.COLOR_TEXT_PRIMARY,
                               insertbackground=Config.COLOR_PRIMARY,
                               width=30)
        search_entry.pack(side='left', ipady=8, ipadx=10)
        
        card = tk.Frame(self.content_frame, bg=Config.COLOR_BG_SECONDARY)
        card.pack(fill='both', expand=True, padx=30, pady=(0, 30))
        
        tree_frame = tk.Frame(card, bg=Config.COLOR_BG_SECONDARY)
        tree_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        columns = ('ID', 'Başlık', 'Puan', 'Ceza', 'Kategori', 'Aidiyet')
        tree = ModernTreeview(tree_frame, columns=columns, show='headings', height=12)
        
        tree.column('ID', width=60, anchor='center')
        tree.column('Başlık', width=250)
        tree.column('Puan', width=80, anchor='center')
        tree.column('Ceza', width=80, anchor='center')
        tree.column('Kategori', width=100, anchor='center')
        tree.column('Aidiyet', width=100, anchor='center')
        
        for col in columns:
            tree.heading(col, text=col)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        scrollbar.pack(side='right', fill='y')
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(fill='both', expand=True)
        
        def load_tasks(search_term=""):
            """Görevleri yükle"""
            for item in tree.get_children():
                tree.delete(item)
            try:
                if search_term:
                    # INDEX kullanan arama
                    tasks = self.db_ops.search_tasks_by_title(search_term)
                else:
                    tasks = self.db_ops.get_all_tasks()
                for task in tasks:
                    tree.insert('', 'end', values=task)
            except Exception as e:
                messagebox.showerror("Hata", str(e))
        
        def search(_=None):
            term = search_entry.get().strip()
            load_tasks(term)
        
        search_entry.bind('<Return>', search)
        
        search_btn = tk.Button(search_frame,
                              text="Ara",
                              font=(Config.FONT_FAMILY, 10, 'bold'),
                              bg=Config.COLOR_PRIMARY,
                              fg='white',
                              activebackground=Config.COLOR_SECONDARY,
                              relief='flat',
                              cursor='hand2',
                              padx=20,
                              pady=6,
                              command=search)
        search_btn.pack(side='left', padx=10)
        
        reset_btn = tk.Button(search_frame,
                             text="Temizle",
                             font=(Config.FONT_FAMILY, 10),
                             bg=Config.COLOR_BG_ELEVATED,
                             fg=Config.COLOR_TEXT_PRIMARY,
                             activebackground=Config.COLOR_HOVER,
                             relief='flat',
                             cursor='hand2',
                             padx=15,
                             pady=6,
                             command=lambda: [search_entry.delete(0, 'end'), load_tasks()])
        reset_btn.pack(side='left')
        
        # Görevleri yükle
        load_tasks()
        
        # Silme butonu
        btn_frame = tk.Frame(card, bg=Config.COLOR_BG_SECONDARY)
        btn_frame.pack(pady=20)
        
        def delete_selected():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Uyarı", "Lütfen silmek istediğiniz görevi seçin!")
                return
            
            gorev_id = tree.item(selected[0])['values'][0]
            baslik = tree.item(selected[0])['values'][1]
            
            if messagebox.askyesno("Görev Silme", 
                                   f"'{baslik}' görevi ve tüm atamaları silinecek.\n\nDevam etmek istiyor musunuz?"):
                try:
                    result = self.db_ops.delete_task(gorev_id)
                    if result:
                        messagebox.showinfo("Başarılı", f"'{result}' görevi silindi!\n\n(Trigger: İlgili atamalar otomatik silindi)")
                        load_tasks(search_entry.get().strip())
                    else:
                        messagebox.showerror("Hata", "Görev bulunamadı!")
                except Exception as e:
                    messagebox.showerror("Hata", str(e))
        
        delete_btn = tk.Button(btn_frame,
                              text="Seçili Görevi Sil",
                              font=(Config.FONT_FAMILY, 11, 'bold'),
                              bg=Config.COLOR_DANGER,
                              fg='white',
                              activebackground='#DC2626',
                              relief='flat',
                              cursor='hand2',
                              padx=30,
                              pady=12,
                              command=delete_selected)
        delete_btn.pack()
    
    def show_statistics(self):
        """İstatistikler sayfası"""
        if not self.is_parent():
            messagebox.showerror("Yetki Hatası", "Bu işlem için yönetici yetkisi gerekli!")
            return
        
        self.clear_content()
        self.active_menu = "İstatistikler"
        self.create_page_header("İstatistikler", "Kategori bazlı görev istatistikleri")
        
        # Ana scrollable container
        main_canvas = tk.Canvas(self.content_frame, bg=Config.COLOR_BG_PRIMARY, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.content_frame, orient="vertical", command=main_canvas.yview)
        scrollable_frame = tk.Frame(main_canvas, bg=Config.COLOR_BG_PRIMARY)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        )
        
        main_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        main_canvas.configure(yscrollcommand=scrollbar.set)
        
        # Mouse wheel scroll binding
        def _on_mousewheel(event):
            main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        main_canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        scrollbar.pack(side="right", fill="y")
        main_canvas.pack(side="left", fill="both", expand=True)
        
        # Kategori İstatistikleri Kartı
        card = tk.Frame(scrollable_frame, bg=Config.COLOR_BG_SECONDARY)
        card.pack(fill='x', padx=30, pady=(0, 20))
        
        tk.Label(card,
                text="📊 Kategori İstatistikleri",
                font=(Config.FONT_FAMILY, 14, 'bold'),
                bg=Config.COLOR_BG_SECONDARY,
                fg=Config.COLOR_TEXT_PRIMARY).pack(pady=(15, 5), anchor='w', padx=20)
        
        # Minimum görev sayısı filtresi
        filter_frame = tk.Frame(card, bg=Config.COLOR_BG_SECONDARY)
        filter_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Label(filter_frame,
                text="Minimum görev sayısı:",
                font=(Config.FONT_FAMILY, 11),
                bg=Config.COLOR_BG_SECONDARY,
                fg=Config.COLOR_TEXT_PRIMARY).pack(side='left', padx=(0, 10))
        
        min_count_spin = tk.Spinbox(filter_frame, from_=1, to=20, width=5,
                                   font=(Config.FONT_FAMILY, 11), relief='flat',
                                   bg=Config.COLOR_BG_TERTIARY, 
                                   fg=Config.COLOR_TEXT_PRIMARY,
                                   bd=0)
        min_count_spin.pack(side='left', ipady=8)
        min_count_spin.delete(0, 'end')
        min_count_spin.insert(0, '1')
        
        tree_frame = tk.Frame(card, bg=Config.COLOR_BG_SECONDARY)
        tree_frame.pack(fill='x', padx=20, pady=(0, 15))
        
        columns = ('Kategori', 'Toplam Görev', 'Ortalama Puan')
        tree = ModernTreeview(tree_frame, columns=columns, show='headings', height=8)
        
        tree.column('Kategori', width=200, anchor='center')
        tree.column('Toplam Görev', width=150, anchor='center')
        tree.column('Ortalama Puan', width=150, anchor='center')
        
        for col in columns:
            tree.heading(col, text=col)
        
        tree_scroll = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        tree_scroll.pack(side='right', fill='y')
        tree.configure(yscrollcommand=tree_scroll.set)
        tree.pack(fill='x', expand=True)
        
        def load_stats():
            for item in tree.get_children():
                tree.delete(item)
            try:
                min_count = int(min_count_spin.get())
                stats = self.db_ops.get_category_stats(min_count)
                for stat in stats:
                    tree.insert('', 'end', values=stat)
                if not stats:
                    messagebox.showinfo("Bilgi", f"Minimum {min_count} göreve sahip kategori bulunamadı.")
            except Exception as e:
                messagebox.showerror("Hata", str(e))
        
        filter_btn = tk.Button(filter_frame,
                              text="Filtrele",
                              font=(Config.FONT_FAMILY, 10, 'bold'),
                              bg=Config.COLOR_PRIMARY,
                              fg='white',
                              activebackground=Config.COLOR_SECONDARY,
                              relief='flat',
                              cursor='hand2',
                              padx=20,
                              pady=6,
                              command=load_stats)
        filter_btn.pack(side='left', padx=20)
        
        # Yükle
        load_stats()
        
        # Görev Durumları Kartı
        status_card = tk.Frame(scrollable_frame, bg=Config.COLOR_BG_SECONDARY)
        status_card.pack(fill='x', padx=30, pady=(0, 20))
        
        tk.Label(status_card,
                text="📋 Tüm Görev Durumları",
                font=(Config.FONT_FAMILY, 14, 'bold'),
                bg=Config.COLOR_BG_SECONDARY,
                fg=Config.COLOR_TEXT_PRIMARY).pack(pady=(15, 10), anchor='w', padx=20)
        
        tree2_frame = tk.Frame(status_card, bg=Config.COLOR_BG_SECONDARY)
        tree2_frame.pack(fill='x', padx=20, pady=(0, 15))
        
        columns2 = ('Başlık', 'Durum Grubu')
        tree2 = ModernTreeview(tree2_frame, columns=columns2, show='headings', height=8)
        
        tree2.column('Başlık', width=300)
        tree2.column('Durum Grubu', width=150, anchor='center')
        
        for col in columns2:
            tree2.heading(col, text=col)
        
        tree2_scroll = ttk.Scrollbar(tree2_frame, orient='vertical', command=tree2.yview)
        tree2_scroll.pack(side='right', fill='y')
        tree2.configure(yscrollcommand=tree2_scroll.set)
        tree2.pack(fill='x', expand=True)
        
        try:
            statuses = self.db_ops.get_all_task_statuses()
            for status in statuses:
                tree2.insert('', 'end', values=status)
        except Exception as e:
            print(f"Görev durumları yüklenirken hata: {e}")
    
    def show_profile(self):
        """Profil"""
        self.clear_content()
        self.active_menu = "Profilim"
        self.create_page_header("Profilim", "Kişisel bilgileriniz")
        
        card = tk.Frame(self.content_frame, bg=Config.COLOR_BG_SECONDARY)
        card.pack(fill='x', padx=30, pady=(0, 30))
        
        try:
            info = self.db_ops.get_user_info(self.user_data['id'])
            info = info[0] if info else (self.user_data['name'], '', '', '', 0, '')
            badge = self.db_ops.get_user_badge(self.user_data['id'])
            
            avatar_frame = tk.Frame(card, bg=Config.COLOR_BG_SECONDARY)
            avatar_frame.pack(pady=35)
            
            avatar_size = 100
            avatar = tk.Canvas(avatar_frame, width=avatar_size, height=avatar_size, 
                             bg=Config.COLOR_BG_SECONDARY, highlightthickness=0)
            avatar.pack()
            avatar.create_oval(5, 5, avatar_size-5, avatar_size-5, 
                             fill=Config.COLOR_PRIMARY, outline='')
            initial = info[0][0].upper() if info[0] else 'U'
            avatar.create_text(avatar_size//2, avatar_size//2, text=initial,
                             fill='white', font=(Config.FONT_FAMILY, 40, 'bold'))
            
            tk.Label(card,
                    text=f"{info[0]} {info[1]}",
                    font=(Config.FONT_FAMILY, 24, 'bold'),
                    bg=Config.COLOR_BG_SECONDARY,
                    fg=Config.COLOR_TEXT_PRIMARY).pack(pady=10)
            
            if len(info) > 2:
                tk.Label(card,
                        text=f"{info[2]}",
                        font=(Config.FONT_FAMILY, 13),
                        bg=Config.COLOR_BG_SECONDARY,
                        fg=Config.COLOR_TEXT_SECONDARY).pack(pady=5)
            
            point_frame = tk.Frame(card, bg=Config.COLOR_SUCCESS)
            point_frame.pack(pady=25, ipadx=40, ipady=15)
            
            tk.Label(point_frame,
                    text="Toplam Puan",
                    font=(Config.FONT_FAMILY, 11),
                    bg=Config.COLOR_SUCCESS,
                    fg='white').pack()
            
            tk.Label(point_frame,
                    text=str(info[4] if len(info) > 4 else 0),
                    font=(Config.FONT_FAMILY, 36, 'bold'),
                    bg=Config.COLOR_SUCCESS,
                    fg='white').pack()
            
            if badge:
                tk.Label(card,
                        text=f"🏅 {badge[0] if isinstance(badge, tuple) else badge}",
                        font=(Config.FONT_FAMILY, 14, 'bold'),
                        bg=Config.COLOR_BG_SECONDARY,
                        fg=Config.COLOR_WARNING).pack(pady=15)
            
            # Detaylı Rapor Butonu (CURSOR/RECORD fonksiyonu)
            def show_detailed_report():
                """Detaylı rapor göster"""
                try:
                    report = self.db_ops.get_user_report(self.user_data['id'])
                    if report:
                        report_text = "\n".join([row[0] for row in report])
                        
                        # Rapor penceresi
                        report_window = tk.Toplevel(self.root)
                        report_window.title("Detaylı Rapor")
                        report_window.geometry("500x400")
                        report_window.configure(bg=Config.COLOR_BG_PRIMARY)
                        
                        tk.Label(report_window,
                                text="📊 Detaylı Kullanıcı Raporu",
                                font=(Config.FONT_FAMILY, 16, 'bold'),
                                bg=Config.COLOR_BG_PRIMARY,
                                fg=Config.COLOR_TEXT_PRIMARY).pack(pady=15)
                        

                        
                        text_frame = tk.Frame(report_window, bg=Config.COLOR_BG_TERTIARY)
                        text_frame.pack(fill='both', expand=True, padx=20, pady=15)
                        
                        report_display = tk.Text(text_frame,
                                                font=('Consolas', 11),
                                                bg=Config.COLOR_BG_TERTIARY,
                                                fg=Config.COLOR_TEXT_PRIMARY,
                                                relief='flat',
                                                wrap='word')
                        report_display.pack(fill='both', expand=True, padx=10, pady=10)
                        report_display.insert('1.0', report_text)
                        report_display.config(state='disabled')
                        
                        close_btn = tk.Button(report_window,
                                            text="Kapat",
                                            font=(Config.FONT_FAMILY, 10, 'bold'),
                                            bg=Config.COLOR_PRIMARY,
                                            fg='white',
                                            relief='flat',
                                            cursor='hand2',
                                            padx=20,
                                            pady=8,
                                            command=report_window.destroy)
                        close_btn.pack(pady=15)
                    else:
                        messagebox.showinfo("Bilgi", "Rapor oluşturulamadı.")
                except Exception as e:
                    messagebox.showerror("Hata", f"Rapor yüklenirken hata: {str(e)}")
            
            report_btn = tk.Button(card,
                                  text="📋 Detaylı Rapor Göster",
                                  font=(Config.FONT_FAMILY, 11, 'bold'),
                                  bg=Config.COLOR_INFO,
                                  fg='white',
                                  activebackground='#0284C7',
                                  relief='flat',
                                  cursor='hand2',
                                  padx=25,
                                  pady=12,
                                  command=show_detailed_report)
            report_btn.pack(pady=20)

        except Exception as e:
            messagebox.showerror("Hata", f"Profil yüklenirken hata: {str(e)}")

    def show_leaderboard(self):
        """Liderlik tablosu"""
        self.clear_content()
        self.active_menu = None

        self.create_page_header("Liderlik Tablosu", "En yüksek puanlı kullanıcılar")

        card = tk.Frame(self.content_frame, bg=Config.COLOR_BG_SECONDARY)
        card.pack(fill='both', expand=True, padx=30, pady=(0, 30))

        tree_frame = tk.Frame(card, bg=Config.COLOR_BG_SECONDARY)
        tree_frame.pack(fill='both', expand=True, padx=20, pady=20)

        columns = ('Sıra', 'Kullanıcı', 'Rol', 'Puan')
        tree = ModernTreeview(tree_frame, columns=columns, show='headings', height=15)

        tree.column('Sıra', width=80, anchor='center')
        tree.column('Kullanıcı', width=300)
        tree.column('Rol', width=120, anchor='center')
        tree.column('Puan', width=100, anchor='center')

        for col in columns:
            tree.heading(col, text=col)

        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        scrollbar.pack(side='right', fill='y')
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(fill='both', expand=True)

        try:
            users = self.db_ops.get_all_users()
            sorted_users = sorted(users, key=lambda x: x[5] if len(x) > 5 else 0, reverse=True)

            for idx, user in enumerate(sorted_users, 1):
                if idx == 1:
                    rank = "🥇 1"
                elif idx == 2:
                    rank = "🥈 2"
                elif idx == 3:
                    rank = "🥉 3"
                else:
                    rank = str(idx)

                name = f"{user[1]} {user[2]}"
                tree.insert('', 'end', values=(rank, name, user[3], user[5]))

        except Exception as e:
            print(f"Liderlik tablosu hatası: {e}")

    def logout(self):
        """Çıkış"""
        if messagebox.askyesno("Çıkış", "Uygulamadan çıkmak istediğinize emin misiniz?"):
            try:
                if self.on_logout:
                    self.on_logout()
                else:
                    self.root.destroy()
            except Exception as e:
                print(f"Çıkış hatası: {e}")
                self.root.destroy()