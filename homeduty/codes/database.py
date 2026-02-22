"""
Veritabanı bağlantı havuzu ve işlemleri
"""
import psycopg2
from psycopg2 import pool
import bcrypt
from config import Config

class DatabaseManager:
    _instance = None
    _connection_pool = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseManager, cls).__new__(cls)
        return cls._instance
    
    def connect(self, host, port, database, user, password):
        """Veritabanı bağlantı havuzunu oluştur"""
        try:
            self._connection_pool = psycopg2.pool.ThreadedConnectionPool(
                Config.DB_MIN_CONN,
                Config.DB_MAX_CONN,
                host=host,
                port=port,
                database=database,
                user=user,
                password=password
            )
            return True
        except Exception as e:
            raise Exception(f"Bağlantı hatası: {str(e)}")
    
    def get_connection(self):
        """Havuzdan bağlantı al"""
        if self._connection_pool:
            return self._connection_pool.getconn()
        raise Exception("Bağlantı havuzu oluşturulmamış!")
    
    def return_connection(self, conn):
        """Bağlantıyı havuza geri ver"""
        if self._connection_pool and conn:
            self._connection_pool.putconn(conn)
    
    def close_all_connections(self):
        """Tüm bağlantıları kapat"""
        if self._connection_pool:
            self._connection_pool.closeall()
    
    def get_pool_status(self):
        """Havuz durumunu getir"""
        if self._connection_pool:
            return {
                'active': len(self._connection_pool._used),
                'idle': len(self._connection_pool._pool),
                'max': Config.DB_MAX_CONN
            }
        return None
    
    @staticmethod
    def hash_password(password):
        """Şifreyi hashle"""
        salt = bcrypt.gensalt(rounds=Config.PASSWORD_SALT_ROUNDS)
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    @staticmethod
    def verify_password(password, hashed):
        """Şifreyi doğrula"""
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

class DatabaseOperations:
    """Veritabanı CRUD işlemleri"""
    
    def __init__(self):
        self.db = DatabaseManager()
    
    def execute_query(self, query, params=None, fetch=False):
        """Query çalıştır"""
        conn = None
        cursor = None
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)
            
            if fetch:
                result = cursor.fetchall()
                return result
            else:
                conn.commit()
                return True
        except Exception as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if cursor:
                cursor.close()
            if conn:
                self.db.return_connection(conn)
    
    def authenticate_user(self, email, password):
        """Kullanıcı kimlik doğrulama"""
        conn = None
        cursor = None
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            query = """
                SELECT a.birey_id, a.ad, a.soyad, a.yetki_turu, o.sifre
                FROM ailebireyleri a
                JOIN ozelbilgiler o ON a.birey_id = o.birey_id
                WHERE o.email = %s
            """
            cursor.execute(query, (email,))
            result = cursor.fetchone()
            
            if not result:
                print(f"Email bulunamadı: {email}")  # Debug için
                return None
            
            birey_id, ad, soyad, yetki_turu, hashed_password = result
            
            print(f"Kullanıcı bulundu: {ad} {soyad}")  # Debug için
            
            # Şifre doğrulama
            if DatabaseManager.verify_password(password, hashed_password):
                print("Şifre doğru!")  # Debug için
                return {
                    'id': birey_id,
                    'name': f"{ad} {soyad}",
                    'permission': yetki_turu
                }
            else:
                print("Şifre yanlış!")  # Debug için
                return None
                
        except Exception as e:
            print(f"Authenticate hatası: {str(e)}")  # Debug için
            raise e
        finally:
            if cursor:
                cursor.close()
            if conn:
                self.db.return_connection(conn)
    
    def get_all_users(self):
        """Tüm kullanıcıları getir"""
        query = """
            SELECT birey_id, ad, soyad, rol, yetki_turu, toplam_xp
            FROM ailebireyleri
            ORDER BY toplam_xp DESC
        """
        return self.execute_query(query, fetch=True)
    
    def get_user_tasks(self, user_id, status='active'):
        """Kullanıcının görevlerini getir"""
        if status == 'active':
            query = "SELECT * FROM birey_gorevlerini_getir(%s)"
        elif status == 'completed':
            query = "SELECT * FROM bireyin_yaptigi_gorevleri_getir(%s)"
        else:
            query = "SELECT * FROM bireyin_yapmadigi_gorevleri_getir(%s)"
        
        return self.execute_query(query, (user_id,), fetch=True)
    
    def complete_task(self, atama_id):
        """Görevi tamamla"""
        query = """
            UPDATE gorevatamalari 
            SET durum = 'Yapildi', tamamlanma_tarihi = NOW()
            WHERE atama_id = %s
        """
        return self.execute_query(query, (atama_id,))
    
    def add_task(self, title, description, points, penalty, task_type, 
                 frequency, category, ownership):
        """Yeni görev ekle"""
        query = """
            INSERT INTO gorevler(baslik, aciklama, puan_degeri, ceza_puani, 
                               tur, siklik, kategori, aidiyet)
            VALUES (%s, %s, %s, %s, %s::gorev_tur_enum, %s::gorev_siklik_enum, 
                    %s::gorev_kategori_enum, %s::gorev_aidiyet_enum)
            RETURNING gorev_id
        """
        result = self.execute_query(query, (title, description, points, penalty,
                                           task_type, frequency, category, ownership), 
                                   fetch=True)
        return result[0][0] if result else None
    
    def add_user(self, name, surname, role, birth_date, email, password):
        """Yeni kullanıcı ekle"""
        conn = None
        cursor = None
        try:
            # Önce email kontrolü yap
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT birey_id FROM ozelbilgiler WHERE email = %s", (email,))
            if cursor.fetchone():
                raise Exception("Bu email adresi zaten kullanılıyor!")
            
            # Şifreyi hashle
            hashed_password = DatabaseManager.hash_password(password)
            print(f"Hashlenmiş şifre: {hashed_password[:50]}...")  # Debug için
            
            # Kullanıcıyı ekle
            cursor.execute(
                "SELECT insertNewPerson(%s, %s, %s, %s::date, %s, %s)",
                (name, surname, role, birth_date, email, hashed_password)
            )
            result = cursor.fetchone()
            conn.commit()
            
            if result and result[0]:
                print(f"Kullanıcı eklendi, ID: {result[0]}")  # Debug için
                return result[0]
            return None
            
        except Exception as e:
            if conn:
                conn.rollback()
            print(f"Add user hatası: {str(e)}")  # Debug için
            raise e
        finally:
            if cursor:
                cursor.close()
            if conn:
                self.db.return_connection(conn)
    
    def get_leaderboard(self):
        """Puan tablosunu getir"""
        query = "SELECT * FROM pointList()"
        return self.execute_query(query, fetch=True)
    
    def get_user_info(self, user_id):
        """Kullanıcı bilgilerini getir"""
        query = "SELECT * FROM userInfoWithPermission(%s)"
        return self.execute_query(query, (user_id,), fetch=True)
    
    def get_user_badge(self, user_id):
        """Kullanıcı rozetini getir"""
        query = """
            SELECT r.rozet_adi, r.hedef_puan 
            FROM birey_rozetleri br
            JOIN rozetler r ON br.rozet_id = r.rozet_id
            WHERE br.birey_id = %s
            ORDER BY r.hedef_puan DESC
            LIMIT 1
        """
        result = self.execute_query(query, (user_id,), fetch=True)
        return result[0] if result else None
    
    def get_user_age(self, user_id):
        """Kullanıcının yaşını getir"""
        query = """
            SELECT EXTRACT(YEAR FROM AGE(CURRENT_DATE, dogum_tarihi))::INTEGER
            FROM ailebireyleri
            WHERE birey_id = %s
        """
        result = self.execute_query(query, (user_id,), fetch=True)
        return result[0][0] if result else 0
    
    def requires_approval(self, user_id):
        """12 yaşından küçük kullanıcılar onay gerektirir"""
        age = self.get_user_age(user_id)
        return age < 12
    
    def complete_task_with_approval_check(self, atama_id, user_id):
        """Görevi tamamla - yaş kontrolü ile"""
        if self.requires_approval(user_id):
            # 12 yaşından küçükler için "OnayBekliyor" durumuna geç
            query = """
                UPDATE gorevatamalari 
                SET durum = 'OnayBekliyor'
                WHERE atama_id = %s
            """
            self.execute_query(query, (atama_id,))
            return "approval_required"
        else:
            # 12 yaşından büyükler direkt tamamlayabilir
            query = """
                UPDATE gorevatamalari 
                SET durum = 'Yapildi', tamamlanma_tarihi = NOW()
                WHERE atama_id = %s
            """
            self.execute_query(query, (atama_id,))
            return "completed"
    
    def approve_task(self, atama_id):
        """Parent onayı ile görevi tamamla"""
        query = """
            UPDATE gorevatamalari 
            SET durum = 'Yapildi', tamamlanma_tarihi = NOW()
            WHERE atama_id = %s
        """
        return self.execute_query(query, (atama_id,))
    
    def reject_task(self, atama_id):
        """Parent reddi - görevi reddet"""
        query = """
            UPDATE gorevatamalari 
            SET durum = 'Reddedildi'
            WHERE atama_id = %s
        """
        return self.execute_query(query, (atama_id,))
    
    def get_pending_approval_tasks(self):
        """Onay bekleyen görevleri getir (Parent için)"""
        query = """
            SELECT ga.atama_id, g.baslik, a.ad, a.soyad, ga.tarih
            FROM gorevatamalari ga
            JOIN gorevler g ON ga.gorev_id = g.gorev_id
            JOIN ailebireyleri a ON ga.birey_id = a.birey_id
            WHERE ga.durum = 'OnayBekliyor'
            ORDER BY ga.tarih DESC
        """
        return self.execute_query(query, fetch=True)
    
    def get_all_tasks(self):
        """Tüm görevleri getir"""
        query = """
            SELECT gorev_id, baslik, puan_degeri, ceza_puani, tur, siklik, kategori, aidiyet
            FROM gorevler
            ORDER BY olusturma_tarihi DESC
        """
        return self.execute_query(query, fetch=True)
    
    def get_all_users_for_assignment(self):
        """Görev atama için tüm kullanıcıları getir"""
        query = """
            SELECT birey_id, ad, soyad, rol
            FROM ailebireyleri
            ORDER BY ad
        """
        return self.execute_query(query, fetch=True)
    
    def assign_task_to_user(self, gorev_id, birey_id):
        """Belirli bir kullanıcıya görev ata"""
        # Yaş kontrolü
        age = self.get_user_age(birey_id)
        durum = 'OnayBekliyor' if age < 12 else 'Beklemede'
        
        query = """
            INSERT INTO gorevatamalari (atama_id, gorev_id, birey_id, tarih, atama_notu, durum)
            VALUES (nextval('seq'), %s, %s, NOW(), 'Manuel atama', %s::gorev_durum_enum)
            RETURNING atama_id
        """
        result = self.execute_query(query, (gorev_id, birey_id, durum), fetch=True)
        return result[0][0] if result else None

    def fix_existing_passwords(self, default_password="123456"):
        """Mevcut kullanıcıların şifrelerini hashle"""
        conn = None
        cursor = None
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Hash edilmemiş şifreleri bul ($2 ile başlamayanlar)
            cursor.execute("""
                SELECT birey_id, email, sifre 
                FROM ozelbilgiler 
                WHERE sifre NOT LIKE '$2%'
            """)
            
            users = cursor.fetchall()
            
            for birey_id, email, raw_password in users:
                # Ham şifreyi hashle
                hashed = DatabaseManager.hash_password(raw_password)
                
                # Güncelle
                cursor.execute("""
                    UPDATE ozelbilgiler 
                    SET sifre = %s 
                    WHERE birey_id = %s
                """, (hashed, birey_id))
                
                print(f"✓ Şifre güncellendi: {email}")
            
            conn.commit()
            print(f"\n✓ Toplam {len(users)} kullanıcının şifresi güncellendi!")
            return len(users)
            
        except Exception as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if cursor:
                cursor.close()
            if conn:
                self.db.return_connection(conn)
    
    # ============================================
    # YENİ FONKSİYONLAR (Proje Gereksinimleri)
    # ============================================
    
    def delete_task(self, gorev_id):
        """Görevi sil - CASCADE ile otomatik atamalar da silinir"""
        conn = None
        cursor = None
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Önce görev adını al
            cursor.execute("SELECT baslik FROM gorevler WHERE gorev_id = %s", (gorev_id,))
            result = cursor.fetchone()
            
            if not result:
                return None
            
            baslik = result[0]
            
            # Görevi sil (CASCADE ile atamalar da silinir)
            cursor.execute("DELETE FROM gorevler WHERE gorev_id = %s", (gorev_id,))
            conn.commit()
            
            return baslik
        except Exception as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if cursor:
                cursor.close()
            if conn:
                self.db.return_connection(conn)
    
    def search_tasks_by_title(self, search_term):
        """Başlığa göre arama - INDEX kullanır"""
        query = """
            SELECT gorev_id, baslik, puan_degeri, ceza_puani, kategori, aidiyet
            FROM gorevler 
            WHERE baslik ILIKE %s
            ORDER BY baslik
        """
        return self.execute_query(query, (f'%{search_term}%',), fetch=True)
    
    def get_category_stats(self, min_count=1):
        """Kategori istatistikleri - AGGREGATE + HAVING kullanır"""
        query = "SELECT * FROM kategori_istatistikleri(%s)"
        return self.execute_query(query, (min_count,), fetch=True)
    
    def get_user_report(self, birey_id):
        """Detaylı kullanıcı raporu - CURSOR ve RECORD kullanır"""
        query = "SELECT * FROM birey_detayli_rapor(%s)"
        return self.execute_query(query, (birey_id,), fetch=True)
    
    def get_all_task_statuses(self):
        """Tüm görev durumları - UNION VIEW kullanır"""
        query = "SELECT * FROM tum_gorev_kategorileri ORDER BY durum_grubu, baslik"
        return self.execute_query(query, fetch=True)
    
    def get_active_and_successful_users(self):
        """Hem aktif hem başarılı görevi olan kullanıcılar - INTERSECT kullanır"""
        query = "SELECT * FROM aktif_ve_basarili_bireyler()"
        return self.execute_query(query, fetch=True)
    
    def add_task_with_trigger_feedback(self, title, description, points, penalty, 
                                       task_type, frequency, category, ownership):
        """Yeni görev ekle ve trigger mesajlarını al"""
        conn = None
        cursor = None
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # NOTICE mesajlarını yakalamak için
            notices = []
            def notice_handler(msg):
                notices.append(msg.message)
            conn.notices = notices
            
            # Görevi ekle (trigger otomatik çalışır)
            cursor.execute("""
                INSERT INTO gorevler(baslik, aciklama, puan_degeri, ceza_puani, 
                                   tur, siklik, kategori, aidiyet)
                VALUES (%s, %s, %s, %s, %s::gorev_tur_enum, %s::gorev_siklik_enum, 
                        %s::gorev_kategori_enum, %s::gorev_aidiyet_enum)
                RETURNING gorev_id
            """, (title, description, points, penalty,
                  task_type, frequency, category, ownership))
            
            result = cursor.fetchone()
            conn.commit()
            
            gorev_id = result[0] if result else None
            
            # NOTICE mesajlarını al
            trigger_messages = conn.notices if hasattr(conn, 'notices') else []
            
            return {
                'gorev_id': gorev_id,
                'trigger_messages': trigger_messages
            }
        except Exception as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if cursor:
                cursor.close()
            if conn:
                self.db.return_connection(conn)