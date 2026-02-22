"""
Veritabanı ve uygulama konfigürasyonları
Modern Dark Theme UI
"""

class Config:
    # Veritabanı havuzu ayarları
    DB_MIN_CONN = 1
    DB_MAX_CONN = 10
    
    # Uygulama ayarları
    APP_TITLE = "Aile Görev Yönetim Sistemi"
    APP_VERSION = "2.0"
    
    # Şifreleme ayarları
    PASSWORD_SALT_ROUNDS = 12
    
    # ==========================================
    # DARK THEME COLOR PALETTE
    # ==========================================
    
    # Ana Renkler
    COLOR_PRIMARY = "#8B5CF6"      # Violet-500 (Ana vurgu rengi)
    COLOR_SECONDARY = "#A78BFA"    # Violet-400
    COLOR_ACCENT = "#C4B5FD"       # Violet-300
    
    # Durum Renkleri
    COLOR_SUCCESS = "#10B981"      # Emerald-500
    COLOR_WARNING = "#F59E0B"      # Amber-500  
    COLOR_DANGER = "#EF4444"       # Red-500
    COLOR_INFO = "#3B82F6"         # Blue-500
    
    # Dark Theme Arka Plan Renkleri
    COLOR_BG_PRIMARY = "#0F0F0F"   # En koyu arka plan
    COLOR_BG_SECONDARY = "#1A1A1A" # İkincil arka plan
    COLOR_BG_TERTIARY = "#252525"  # Kartlar için
    COLOR_BG_ELEVATED = "#2D2D2D"  # Yükseltilmiş elementler
    
    # Dark Theme Metin Renkleri
    COLOR_TEXT_PRIMARY = "#FFFFFF"    # Ana metin
    COLOR_TEXT_SECONDARY = "#A1A1A1"  # İkincil metin
    COLOR_TEXT_MUTED = "#6B6B6B"      # Soluk metin
    
    # Border ve Divider
    COLOR_BORDER = "#333333"
    COLOR_DIVIDER = "#2A2A2A"
    
    # Hover States
    COLOR_HOVER = "#363636"
    COLOR_ACTIVE = "#404040"
    
    # Legacy Colors (Uyumluluk için)
    COLOR_DARK = "#FFFFFF"         # Artık beyaz (koyu temada)
    COLOR_LIGHT = "#1A1A1A"
    COLOR_WHITE = "#FFFFFF"
    
    # Font ayarları
    FONT_FAMILY = "Segoe UI"
    FONT_SIZE_LARGE = 16
    FONT_SIZE_MEDIUM = 12
    FONT_SIZE_SMALL = 10
    
    # Başlık fontları
    FONT_TITLE = ("Segoe UI", 28, "bold")
    FONT_SUBTITLE = ("Segoe UI", 14)
    FONT_BODY = ("Segoe UI", 12)
    FONT_SMALL = ("Segoe UI", 10)