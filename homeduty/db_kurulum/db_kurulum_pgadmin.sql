--
-- PostgreSQL database dump (pgAdmin Uyumlu)
-- Bu dosya pgAdmin üzerinden çalıştırılmak için düzenlenmiştir.
--

-- Dumped from database version 18.0
-- Dumped by pg_dump version 18.0

-- Started on 2025-12-28 16:09:12

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
-- SET transaction_timeout = 0; -- Bazı PostgreSQL sürümlerinde desteklenmez
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', 'public', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- TOC entry 885 (class 1247 OID 17324)
-- Name: birey_rol_enum; Type: TYPE; Schema: public
--

CREATE TYPE public.birey_rol_enum AS ENUM (
    'Anne',
    'Baba',
    'Cocuk',
    'Diger'
);

--
-- TOC entry 897 (class 1247 OID 17364)
-- Name: gorev_aidiyet_enum; Type: TYPE; Schema: public
--

CREATE TYPE public.gorev_aidiyet_enum AS ENUM (
    'Kisisel',
    'Ortak'
);

--
-- TOC entry 900 (class 1247 OID 17370)
-- Name: gorev_durum_enum; Type: TYPE; Schema: public
--

CREATE TYPE public.gorev_durum_enum AS ENUM (
    'Beklemede',
    'OnayBekliyor',
    'Yapildi',
    'Yapilmadi',
    'Reddedildi'
);

--
-- TOC entry 894 (class 1247 OID 17352)
-- Name: gorev_kategori_enum; Type: TYPE; Schema: public
--

CREATE TYPE public.gorev_kategori_enum AS ENUM (
    'Temizlik',
    'Yemek',
    'Alisveris',
    'Egitim',
    'Diger'
);

--
-- TOC entry 891 (class 1247 OID 17342)
-- Name: gorev_siklik_enum; Type: TYPE; Schema: public
--

CREATE TYPE public.gorev_siklik_enum AS ENUM (
    'Gunluk',
    'Haftalik',
    'Aylik',
    'TekSeferlik'
);

--
-- TOC entry 888 (class 1247 OID 17334)
-- Name: gorev_tur_enum; Type: TYPE; Schema: public
--

CREATE TYPE public.gorev_tur_enum AS ENUM (
    'Rutin',
    'Ozel',
    'Acil'
);

--
-- TOC entry 933 (class 1247 OID 25734)
-- Name: yetki_turu_enum; Type: TYPE; Schema: public
--

CREATE TYPE public.yetki_turu_enum AS ENUM (
    'Parent',
    'Child'
);

--
-- TOC entry 233 (class 1255 OID 17496)
-- Name: add_task; Type: FUNCTION; Schema: public
--

CREATE FUNCTION public.add_task(title character varying, decription text, puan integer, fine integer, gorev_tur public.gorev_tur_enum, gorev_siklik public.gorev_siklik_enum, category public.gorev_kategori_enum, gorev_aidiyet public.gorev_aidiyet_enum) RETURNS integer
    LANGUAGE plpgsql
    AS $$
DECLARE
    yeni_gorev_id INTEGER;
BEGIN
    INSERT INTO gorevler(baslik, aciklama, puan_degeri, ceza_puani, tur, siklik, kategori, aidiyet)
    VALUES (title, decription, puan, fine, gorev_tur, gorev_siklik, category, gorev_aidiyet)
    RETURNING gorev_id INTO yeni_gorev_id;
    
    RAISE NOTICE 'Görev başarıyla eklendi. Görev ID: %', yeni_gorev_id;
    RETURN yeni_gorev_id;
EXCEPTION
    WHEN OTHERS THEN
        RAISE NOTICE 'Görev eklenemedi: %', SQLERRM;
        RETURN NULL;
END;
$$;

--
-- TOC entry 235 (class 1255 OID 17539)
-- Name: assign_all_pending_tasks; Type: FUNCTION; Schema: public
--

CREATE FUNCTION public.assign_all_pending_tasks() RETURNS void
    LANGUAGE plpgsql
    AS $$
BEGIN
    PERFORM check_and_assign_periodic_tasks();
    RAISE NOTICE 'Tüm bekleyen görevler kontrol edildi ve atandı';
END;
$$;

--
-- TOC entry 253 (class 1255 OID 17522)
-- Name: birey_gorevlerini_getir; Type: FUNCTION; Schema: public
--

CREATE FUNCTION public.birey_gorevlerini_getir(p_bireyid integer) RETURNS TABLE(c_atama_id integer, c_baslik character varying, c_tarih timestamp without time zone, c_durum public.gorev_durum_enum)
    LANGUAGE plpgsql
    AS $$
BEGIN
    RETURN QUERY 
    SELECT atama_id, baslik, tarih, durum 
    FROM aktif_gorevler 
    WHERE birey_id = p_bireyID
    ORDER BY tarih DESC;
END;
$$;

--
-- TOC entry 254 (class 1255 OID 17523)
-- Name: bireyin_yapmadigi_gorevleri_getir; Type: FUNCTION; Schema: public
--

CREATE FUNCTION public.bireyin_yapmadigi_gorevleri_getir(p_bireyid integer) RETURNS TABLE(c_atama_id integer, c_baslik character varying, c_tarih timestamp without time zone, c_durum public.gorev_durum_enum)
    LANGUAGE plpgsql
    AS $$
BEGIN
    RETURN QUERY 
    SELECT atama_id, baslik, tarih, durum 
    FROM basarisiz_gorevler 
    WHERE birey_id = p_bireyID
    ORDER BY tarih DESC;
END;
$$;

--
-- TOC entry 255 (class 1255 OID 17524)
-- Name: bireyin_yaptigi_gorevleri_getir; Type: FUNCTION; Schema: public
--

CREATE FUNCTION public.bireyin_yaptigi_gorevleri_getir(p_bireyid integer) RETURNS TABLE(c_atama_id integer, c_baslik character varying, c_tarih timestamp without time zone, c_durum public.gorev_durum_enum)
    LANGUAGE plpgsql
    AS $$
BEGIN
    RETURN QUERY 
    SELECT atama_id, baslik, tarih, durum 
    FROM basarili_gorevler 
    WHERE birey_id = p_bireyID
    ORDER BY tarih DESC;
END;
$$;

--
-- TOC entry 238 (class 1255 OID 25742)
-- Name: can_add_task; Type: FUNCTION; Schema: public
--

CREATE FUNCTION public.can_add_task(p_birey_id integer) RETURNS boolean
    LANGUAGE plpgsql
    AS $$
BEGIN
    RETURN check_user_permission(p_birey_id, 'Parent');
END;
$$;

--
-- TOC entry 237 (class 1255 OID 25741)
-- Name: can_delete_task; Type: FUNCTION; Schema: public
--

CREATE FUNCTION public.can_delete_task(p_birey_id integer) RETURNS boolean
    LANGUAGE plpgsql
    AS $$
BEGIN
    RETURN check_user_permission(p_birey_id, 'Parent');
END;
$$;

--
-- TOC entry 239 (class 1255 OID 25743)
-- Name: can_edit_task; Type: FUNCTION; Schema: public
--

CREATE FUNCTION public.can_edit_task(p_birey_id integer) RETURNS boolean
    LANGUAGE plpgsql
    AS $$
BEGIN
    RETURN check_user_permission(p_birey_id, 'Parent');
END;
$$;

--
-- TOC entry 240 (class 1255 OID 25744)
-- Name: can_manage_users; Type: FUNCTION; Schema: public
--

CREATE FUNCTION public.can_manage_users(p_birey_id integer) RETURNS boolean
    LANGUAGE plpgsql
    AS $$
BEGIN
    RETURN check_user_permission(p_birey_id, 'Parent');
END;
$$;

--
-- TOC entry 256 (class 1255 OID 17538)
-- Name: check_and_assign_periodic_tasks; Type: FUNCTION; Schema: public
--

CREATE FUNCTION public.check_and_assign_periodic_tasks() RETURNS TABLE(mesaj text)
    LANGUAGE plpgsql
    AS $$
DECLARE
    gorev RECORD;
    son_atama TIMESTAMP;
    atama_yapilsin BOOLEAN;
BEGIN
    -- Tüm tekrarlayan görevleri kontrol et
    FOR gorev IN 
        SELECT * FROM gorevler 
        WHERE siklik IN ('Gunluk', 'Haftalik', 'Aylik')
    LOOP
        atama_yapilsin := FALSE;
        
        -- Son atama tarihini al
        SELECT son_atama_tarihi INTO son_atama 
        FROM gorev_son_atama 
        WHERE gorev_id = gorev.gorev_id;
        
        -- İlk kez atama yapılıyor
        IF son_atama IS NULL THEN
            atama_yapilsin := TRUE;
        ELSE
            -- Günlük görevler - 1 gün geçti mi?
            IF gorev.siklik = 'Gunluk' AND 
               son_atama + INTERVAL '1 day' <= CURRENT_TIMESTAMP THEN
                atama_yapilsin := TRUE;
            
            -- Haftalık görevler - 7 gün geçti mi?
            ELSIF gorev.siklik = 'Haftalik' AND 
                  son_atama + INTERVAL '7 days' <= CURRENT_TIMESTAMP THEN
                atama_yapilsin := TRUE;
            
            -- Aylık görevler - 1 ay geçti mi?
            ELSIF gorev.siklik = 'Aylik' AND 
                  son_atama + INTERVAL '1 month' <= CURRENT_TIMESTAMP THEN
                atama_yapilsin := TRUE;
            END IF;
        END IF;
        
        -- Görev ataması yap
        IF atama_yapilsin THEN
            IF gorev.aidiyet = 'Kisisel' THEN
                PERFORM personalTaskManager(gorev.gorev_id);
                mesaj := 'Kisisel ' || gorev.siklik || ' gorev atandi: ' || gorev.baslik;
                RETURN NEXT;
            ELSE
                PERFORM commonTaskManager(gorev.gorev_id);
                mesaj := 'Ortak ' || gorev.siklik || ' gorev atandi: ' || gorev.baslik;
                RETURN NEXT;
            END IF;
            
            -- Son atama tarihini güncelle
            INSERT INTO gorev_son_atama (gorev_id, son_atama_tarihi)
            VALUES (gorev.gorev_id, CURRENT_TIMESTAMP)
            ON CONFLICT (gorev_id) 
            DO UPDATE SET son_atama_tarihi = CURRENT_TIMESTAMP;
        END IF;
    END LOOP;
    
    IF NOT FOUND THEN
        mesaj := 'Atanacak gorev bulunamadi';
        RETURN NEXT;
    END IF;
END;
$$;

--
-- TOC entry 236 (class 1255 OID 25740)
-- Name: check_user_permission; Type: FUNCTION; Schema: public
--

CREATE FUNCTION public.check_user_permission(p_birey_id integer, p_required_permission public.yetki_turu_enum) RETURNS boolean
    LANGUAGE plpgsql
    AS $$
DECLARE
    user_permission yetki_turu_enum;
BEGIN
    SELECT yetki_turu INTO user_permission 
    FROM ailebireyleri 
    WHERE birey_id = p_birey_id;
    
    -- Parent her şeyi yapabilir
    IF user_permission = 'Parent' THEN
        RETURN TRUE;
    END IF;
    
    -- Child sadece kendi yetkisi varsa yapabilir
    IF user_permission = p_required_permission THEN
        RETURN TRUE;
    END IF;
    
    RETURN FALSE;
END;
$$;

--
-- TOC entry 261 (class 1255 OID 17502)
-- Name: commontaskmanager; Type: FUNCTION; Schema: public
--

CREATE FUNCTION public.commontaskmanager(gorevid integer) RETURNS void
    LANGUAGE plpgsql
    AS $$
DECLARE
    bireyID INTEGER;
    gorevAd VARCHAR(100);
    isim VARCHAR(50);
BEGIN
    -- En az görevi olan ve 12 yaşından büyük kişiyi bul
    SELECT a.birey_id INTO bireyID 
    FROM ailebireyleri a
    WHERE EXTRACT(YEAR FROM AGE(CURRENT_DATE, a.dogum_tarihi)) >= 12
    GROUP BY a.birey_id
    ORDER BY (
        SELECT COUNT(*) 
        FROM gorevatamalari ga 
        WHERE ga.birey_id = a.birey_id 
        AND ga.durum IN ('Beklemede', 'OnayBekliyor')
    ) ASC
    LIMIT 1;
    
    IF bireyID IS NULL THEN
        -- Yaş sınırı olmadan dene
        SELECT a.birey_id INTO bireyID 
        FROM ailebireyleri a
        GROUP BY a.birey_id
        ORDER BY (
            SELECT COUNT(*) 
            FROM gorevatamalari ga 
            WHERE ga.birey_id = a.birey_id 
            AND ga.durum IN ('Beklemede', 'OnayBekliyor')
        ) ASC
        LIMIT 1;
        
        IF bireyID IS NULL THEN
            RAISE NOTICE 'Hic birey bulunamadi!';
            RETURN;
        END IF;
    END IF;
    
    -- Görevi ata
    INSERT INTO gorevatamalari(atama_id, gorev_id, birey_id, tarih, atama_notu, durum, tamamlanma_tarihi)
    VALUES (nextval('seq'), gorevID, bireyID, NOW(), 'Ortak gorev atandi', 'Beklemede', NULL);
    
    -- Bildirim
    SELECT baslik INTO gorevAd FROM gorevler WHERE gorev_id = gorevID;
    SELECT ad INTO isim FROM ailebireyleri WHERE birey_id = bireyID;
    
    RAISE NOTICE '% gorevi % kisisine otomatik atanmistir', gorevAd, isim;
END;
$$;

--
-- TOC entry 262 (class 1255 OID 17505)
-- Name: insertnewperson; Type: FUNCTION; Schema: public
--

CREATE FUNCTION public.insertnewperson(isim character varying, soyisim character varying, aile_rol public.birey_rol_enum, birth_date date, email character varying, pswd text) RETURNS integer
    LANGUAGE plpgsql
    AS $$
DECLARE
    bireyID INTEGER;
    user_yetki yetki_turu_enum;
BEGIN
    -- Rol bazlı yetki belirleme
    IF aile_rol IN ('Anne', 'Baba') THEN
        user_yetki := 'Parent';
    ELSE
        user_yetki := 'Child';
    END IF;
    
    INSERT INTO ailebireyleri (ad, soyad, rol, dogum_tarihi, toplam_xp, yetki_turu)
    VALUES (isim, soyisim, aile_rol, birth_date, 0, user_yetki)
    RETURNING birey_id INTO bireyID;
    
    INSERT INTO ozelbilgiler (birey_id, email, sifre) 
    VALUES (bireyID, email, pswd);
    
    -- İlk rozeti ver
    INSERT INTO birey_rozetleri (birey_id, rozet_id)
    SELECT bireyID, rozet_id FROM rozetler WHERE rozet_adi = 'Başlangıç'
    ON CONFLICT DO NOTHING;
    
    RAISE NOTICE 'Kullanıcı başarıyla eklendi. Birey ID: %, Yetki: %', bireyID, user_yetki;
    RETURN bireyID;
EXCEPTION
    WHEN OTHERS THEN
        RAISE NOTICE 'Kullanıcı eklenemedi: %', SQLERRM;
        RETURN NULL;
END;
$$;

--
-- TOC entry 260 (class 1255 OID 17501)
-- Name: personaltaskmanager; Type: FUNCTION; Schema: public
--

CREATE FUNCTION public.personaltaskmanager(gorevid integer) RETURNS void
    LANGUAGE plpgsql
    AS $$
DECLARE
    birey RECORD;
    onay_durum gorev_durum_enum := 'Beklemede';
    age INTEGER;
    atama_sayisi INTEGER := 0;
BEGIN
    FOR birey IN SELECT birey_id, dogum_tarihi, ad, soyad FROM ailebireyleri
    LOOP
        age := EXTRACT(YEAR FROM AGE(CURRENT_DATE, birey.dogum_tarihi));
        
        IF age < 12 THEN
            onay_durum := 'OnayBekliyor';
        ELSE
            onay_durum := 'Beklemede';
        END IF;
        
        INSERT INTO gorevatamalari(atama_id, gorev_id, birey_id, tarih, atama_notu, durum, tamamlanma_tarihi)
        VALUES (nextval('seq'), gorevID, birey.birey_id, NOW(), 'Kisisel gorev atandi', onay_durum, NULL);
        
        atama_sayisi := atama_sayisi + 1;
        RAISE NOTICE 'Kisisel gorev % icin atandi: % %', gorevID, birey.ad, birey.soyad;
    END LOOP;
    
    RAISE NOTICE 'Toplam % bireye kisisel gorev atandi', atama_sayisi;
END;
$$;

--
-- TOC entry 234 (class 1255 OID 17497)
-- Name: pointlist; Type: FUNCTION; Schema: public
--

CREATE FUNCTION public.pointlist() RETURNS TABLE(ad character varying, soyad character varying, toplam_xp integer)
    LANGUAGE plpgsql
    AS $$
BEGIN
    RETURN QUERY
    SELECT a.ad, a.soyad, a.toplam_xp 
    FROM ailebireyleri a 
    ORDER BY a.toplam_xp DESC;
END;
$$;

--
-- TOC entry 259 (class 1255 OID 17498)
-- Name: rozetupdate; Type: FUNCTION; Schema: public
--

CREATE FUNCTION public.rozetupdate(puan integer) RETURNS TABLE(rozet_id integer, rozet_adi character varying, hedef_puan integer)
    LANGUAGE plpgsql
    AS $$
BEGIN
    RETURN QUERY
    SELECT r.rozet_id, r.rozet_adi, r.hedef_puan 
    FROM rozetler r
    WHERE r.hedef_puan = (
        SELECT MAX(roz.hedef_puan) 
        FROM rozetler roz
        WHERE roz.hedef_puan <= puan
    );
END;
$$;

--
-- TOC entry 257 (class 1255 OID 17503)
-- Name: taskmanager; Type: FUNCTION; Schema: public
--

CREATE FUNCTION public.taskmanager() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
DECLARE
    gorev_aidiyet public.gorev_aidiyet_enum;
BEGIN
    RAISE NOTICE 'taskManager tetiklendi - Gorev ID: %', NEW.gorev_id;
    
    SELECT aidiyet INTO gorev_aidiyet FROM gorevler WHERE gorev_id = NEW.gorev_id;
    
    RAISE NOTICE 'Gorev aidiyet: %', gorev_aidiyet;
    
    IF gorev_aidiyet = 'Kisisel' THEN
        RAISE NOTICE 'Kisisel gorev ataniyor...';
        PERFORM personalTaskManager(NEW.gorev_id);
    ELSE
        RAISE NOTICE 'Ortak gorev ataniyor...';
        PERFORM commonTaskManager(NEW.gorev_id);
    END IF;
    
    RETURN NEW;
END;
$$;

--
-- TOC entry 258 (class 1255 OID 17499)
-- Name: updatepoint; Type: FUNCTION; Schema: public
--

CREATE FUNCTION public.updatepoint() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
DECLARE
    gorevi_yapan INTEGER;
    gorevinPuani INTEGER;
    gorev INTEGER;
    isim VARCHAR;
    eskiPuan INTEGER;
    yeniPuan INTEGER;
    yeni_rozet RECORD;
    eski_rozet RECORD;
BEGIN
    -- INSERT durumunda işlem yapma (sadece UPDATE)
    IF TG_OP = 'INSERT' THEN
        RETURN NEW;
    END IF;
    
    -- Durum değişikliği yoksa işlem yapma
    IF OLD.durum = NEW.durum THEN
        RETURN NEW;
    END IF;
    
    -- Yapıldı durumuna geçiş
    IF NEW.durum = 'Yapildi' THEN
        gorevi_yapan := NEW.birey_id;
        gorev := NEW.gorev_id;
        
        -- Pozitif puan ekle
        SELECT puan_degeri INTO gorevinPuani 
        FROM gorevler 
        WHERE gorev_id = gorev;
        
    -- Yapılmadı durumuna geçiş
    ELSIF NEW.durum = 'Yapilmadi' THEN
        gorevi_yapan := NEW.birey_id;
        gorev := NEW.gorev_id;
        
        -- Negatif puan ekle (ceza)
        SELECT ceza_puani INTO gorevinPuani 
        FROM gorevler 
        WHERE gorev_id = gorev;
        
    ELSE
        -- Diğer durum değişikliklerinde puan güncelleme yapma
        RETURN NEW;
    END IF;
    
    -- Eski puanı kaydet
    SELECT toplam_xp INTO eskiPuan 
    FROM ailebireyleri 
    WHERE birey_id = gorevi_yapan;
    
    -- Puanı güncelle
    UPDATE ailebireyleri 
    SET toplam_xp = toplam_xp + gorevinPuani 
    WHERE birey_id = gorevi_yapan;
    
    -- Yeni puanı al
    SELECT toplam_xp INTO yeniPuan 
    FROM ailebireyleri 
    WHERE birey_id = gorevi_yapan;
    
    -- Eski rozeti al
    SELECT r.rozet_id, r.rozet_adi INTO eski_rozet
    FROM birey_rozetleri br
    JOIN rozetler r ON br.rozet_id = r.rozet_id
    WHERE br.birey_id = gorevi_yapan
    ORDER BY r.hedef_puan DESC
    LIMIT 1;
    
    -- Yeni rozet kontrolü
    SELECT * INTO yeni_rozet FROM rozetUpdate(yeniPuan);
    
    -- Eğer yeni bir rozet kazanıldıysa
    IF yeni_rozet.rozet_id IS NOT NULL THEN
        IF eski_rozet.rozet_id IS NULL OR eski_rozet.rozet_id != yeni_rozet.rozet_id THEN
            INSERT INTO birey_rozetleri (birey_id, rozet_id)
            VALUES (gorevi_yapan, yeni_rozet.rozet_id)
            ON CONFLICT (birey_id, rozet_id) DO NOTHING;
            
            RAISE NOTICE 'Yeni rozet kazandınız: %', yeni_rozet.rozet_adi;
        END IF;
    END IF;
    
    -- İsmi al ve bildirim göster
    SELECT ad INTO isim FROM ailebireyleri WHERE birey_id = gorevi_yapan;
    RAISE NOTICE '% için puan güncellemesi - Eski puan: %, Yeni puan: %, Kazanılan: %', 
                 isim, eskiPuan, yeniPuan, gorevinPuani;
    
    RETURN NEW;
END;
$$;

--
-- TOC entry 252 (class 1255 OID 17506)
-- Name: userinfo; Type: FUNCTION; Schema: public
--

CREATE FUNCTION public.userinfo(bireyid integer) RETURNS TABLE(c_isim character varying, c_soyisim character varying, c_rol public.birey_rol_enum, c_dogum_tarihi date, c_toplam_xp integer)
    LANGUAGE plpgsql
    AS $$
BEGIN
    RETURN QUERY
    SELECT ad, soyad, rol, dogum_tarihi, toplam_xp 
    FROM ailebireyleri 
    WHERE birey_id = bireyID;
END;
$$;

--
-- TOC entry 263 (class 1255 OID 25745)
-- Name: userinfowithpermission; Type: FUNCTION; Schema: public
--

CREATE FUNCTION public.userinfowithpermission(bireyid integer) RETURNS TABLE(c_isim character varying, c_soyisim character varying, c_rol public.birey_rol_enum, c_dogum_tarihi date, c_toplam_xp integer, c_yetki public.yetki_turu_enum)
    LANGUAGE plpgsql
    AS $$
BEGIN
    RETURN QUERY
    SELECT ad, soyad, rol, dogum_tarihi, toplam_xp, yetki_turu
    FROM ailebireyleri 
    WHERE birey_id = bireyID;
END;
$$;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- TOC entry 220 (class 1259 OID 17382)
-- Name: ailebireyleri; Type: TABLE; Schema: public
--

CREATE TABLE public.ailebireyleri (
    birey_id integer NOT NULL,
    ad character varying(50) NOT NULL,
    soyad character varying(50) NOT NULL,
    rol public.birey_rol_enum NOT NULL,
    dogum_tarihi date NOT NULL,
    toplam_xp integer DEFAULT 0,
    kayit_tarihi timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    yetki_turu public.yetki_turu_enum DEFAULT 'Child'::public.yetki_turu_enum
);

--
-- TOC entry 219 (class 1259 OID 17381)
-- Name: ailebireyleri_birey_id_seq; Type: SEQUENCE; Schema: public
--

CREATE SEQUENCE public.ailebireyleri_birey_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;

ALTER SEQUENCE public.ailebireyleri_birey_id_seq OWNED BY public.ailebireyleri.birey_id;

--
-- TOC entry 224 (class 1259 OID 17432)
-- Name: gorevatamalari; Type: TABLE; Schema: public
--

CREATE TABLE public.gorevatamalari (
    atama_id integer NOT NULL,
    gorev_id integer NOT NULL,
    birey_id integer NOT NULL,
    tarih timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    atama_notu text,
    durum public.gorev_durum_enum DEFAULT 'Beklemede'::public.gorev_durum_enum NOT NULL,
    tamamlanma_tarihi timestamp without time zone
);

--
-- TOC entry 223 (class 1259 OID 17413)
-- Name: gorevler; Type: TABLE; Schema: public
--

CREATE TABLE public.gorevler (
    gorev_id integer NOT NULL,
    baslik character varying(100) NOT NULL,
    aciklama text,
    puan_degeri integer NOT NULL,
    ceza_puani integer DEFAULT 0,
    tur public.gorev_tur_enum NOT NULL,
    siklik public.gorev_siklik_enum NOT NULL,
    kategori public.gorev_kategori_enum NOT NULL,
    aidiyet public.gorev_aidiyet_enum NOT NULL,
    olusturma_tarihi timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT gorevler_ceza_puani_check CHECK ((ceza_puani <= 0)),
    CONSTRAINT gorevler_puan_degeri_check CHECK ((puan_degeri >= 0))
);

--
-- TOC entry 229 (class 1259 OID 17507)
-- Name: aktif_gorevler; Type: VIEW; Schema: public
--

CREATE VIEW public.aktif_gorevler AS
 SELECT ga.atama_id,
    ga.gorev_id,
    g.baslik,
    ga.birey_id,
    ga.tarih,
    ga.durum,
    ga.tamamlanma_tarihi
   FROM (public.gorevatamalari ga
     JOIN public.gorevler g ON ((g.gorev_id = ga.gorev_id)))
  WHERE (ga.durum = ANY (ARRAY['Beklemede'::public.gorev_durum_enum, 'OnayBekliyor'::public.gorev_durum_enum, 'Reddedildi'::public.gorev_durum_enum]));

--
-- TOC entry 231 (class 1259 OID 17517)
-- Name: basarili_gorevler; Type: VIEW; Schema: public
--

CREATE VIEW public.basarili_gorevler AS
 SELECT ga.atama_id,
    ga.gorev_id,
    g.baslik,
    ga.birey_id,
    ga.tarih,
    ga.durum,
    ga.tamamlanma_tarihi
   FROM (public.gorevatamalari ga
     JOIN public.gorevler g ON ((g.gorev_id = ga.gorev_id)))
  WHERE (ga.durum = 'Yapildi'::public.gorev_durum_enum);

--
-- TOC entry 230 (class 1259 OID 17512)
-- Name: basarisiz_gorevler; Type: VIEW; Schema: public
--

CREATE VIEW public.basarisiz_gorevler AS
 SELECT ga.atama_id,
    ga.gorev_id,
    g.baslik,
    ga.birey_id,
    ga.tarih,
    ga.durum,
    ga.tamamlanma_tarihi
   FROM (public.gorevatamalari ga
     JOIN public.gorevler g ON ((g.gorev_id = ga.gorev_id)))
  WHERE (ga.durum = 'Yapilmadi'::public.gorev_durum_enum);

--
-- TOC entry 227 (class 1259 OID 17473)
-- Name: birey_rozetleri; Type: TABLE; Schema: public
--

CREATE TABLE public.birey_rozetleri (
    birey_id integer NOT NULL,
    rozet_id integer NOT NULL,
    kazanilma_tarihi timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);

--
-- TOC entry 232 (class 1259 OID 17525)
-- Name: gorev_son_atama; Type: TABLE; Schema: public
--

CREATE TABLE public.gorev_son_atama (
    gorev_id integer NOT NULL,
    son_atama_tarihi timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL
);

--
-- TOC entry 222 (class 1259 OID 17412)
-- Name: gorevler_gorev_id_seq; Type: SEQUENCE; Schema: public
--

CREATE SEQUENCE public.gorevler_gorev_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;

ALTER SEQUENCE public.gorevler_gorev_id_seq OWNED BY public.gorevler.gorev_id;

--
-- TOC entry 221 (class 1259 OID 17395)
-- Name: ozelbilgiler; Type: TABLE; Schema: public
--

CREATE TABLE public.ozelbilgiler (
    birey_id integer NOT NULL,
    email character varying(100) NOT NULL,
    sifre text NOT NULL,
    son_giris timestamp without time zone
);

--
-- TOC entry 226 (class 1259 OID 17459)
-- Name: rozetler; Type: TABLE; Schema: public
--

CREATE TABLE public.rozetler (
    rozet_id integer NOT NULL,
    rozet_adi character varying(50) NOT NULL,
    hedef_puan integer NOT NULL,
    aciklama text,
    CONSTRAINT rozetler_hedef_puan_check CHECK ((hedef_puan >= 0))
);

--
-- TOC entry 225 (class 1259 OID 17458)
-- Name: rozetler_rozet_id_seq; Type: SEQUENCE; Schema: public
--

CREATE SEQUENCE public.rozetler_rozet_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;

ALTER SEQUENCE public.rozetler_rozet_id_seq OWNED BY public.rozetler.rozet_id;

--
-- TOC entry 228 (class 1259 OID 17491)
-- Name: seq; Type: SEQUENCE; Schema: public
--

CREATE SEQUENCE public.seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    MAXVALUE 999999
    CACHE 1;

--
-- Name: ailebireyleri birey_id; Type: DEFAULT; Schema: public
--

ALTER TABLE ONLY public.ailebireyleri ALTER COLUMN birey_id SET DEFAULT nextval('public.ailebireyleri_birey_id_seq'::regclass);

--
-- Name: gorevler gorev_id; Type: DEFAULT; Schema: public
--

ALTER TABLE ONLY public.gorevler ALTER COLUMN gorev_id SET DEFAULT nextval('public.gorevler_gorev_id_seq'::regclass);

--
-- Name: rozetler rozet_id; Type: DEFAULT; Schema: public
--

ALTER TABLE ONLY public.rozetler ALTER COLUMN rozet_id SET DEFAULT nextval('public.rozetler_rozet_id_seq'::regclass);

-- ============================================
-- ÖRNEK VERİLER (INSERT kullanılarak)
-- ============================================

-- Rozetler
INSERT INTO public.rozetler (rozet_id, rozet_adi, hedef_puan, aciklama) VALUES
(1, 'Başlangıç', 0, 'İlk rozet'),
(2, 'Bronz', 100, '100 puan kazandınız'),
(3, 'Gümüş', 250, '250 puan kazandınız'),
(4, 'Altın', 500, '500 puan kazandınız'),
(5, 'Platin', 1000, '1000 puan kazandınız'),
(6, 'Elmas', 2500, '2500 puan kazandınız'),
(7, 'Baslangic', 0, 'Ilk rozet'),
(9, 'Gumus', 250, '250 puan kazandiniz'),
(10, 'Altin', 500, '500 puan kazandiniz');

-- Aile Bireyleri
INSERT INTO public.ailebireyleri (birey_id, ad, soyad, rol, dogum_tarihi, toplam_xp, kayit_tarihi, yetki_turu) VALUES
(1, 'Ayse', 'Yilmaz', 'Anne', '1985-05-15', 340, '2025-12-25 12:55:13.910213', 'Parent'),
(2, 'Mehmet', 'Yilmaz', 'Baba', '1983-08-20', 0, '2025-12-25 12:55:13.910213', 'Parent'),
(3, 'Zeynep', 'Yilmaz', 'Cocuk', '2010-03-10', 0, '2025-12-25 12:55:13.910213', 'Child'),
(4, 'Ali', 'Yilmaz', 'Cocuk', '2015-11-25', 130, '2025-12-25 12:55:13.910213', 'Child');

-- Özel Bilgiler
INSERT INTO public.ozelbilgiler (birey_id, email, sifre, son_giris) VALUES
(1, 'ayse@email.com', '$2b$12$.v3FAE6/MyLcL1aNuTQnduPcx0m99W69fsErHZf9vcqrpLCQqJPZC', NULL),
(2, 'mehmet@email.com', '$2b$12$UhYrsdWNnOtsxGN8xXN2V.ZoAsOUm5d4ZpdRIc0QVF.6ODfswgAPC', NULL),
(3, 'zeynep@email.com', '$2b$12$vuMTB27fMOKcBzYOwQB/ee1CtfzNrSRoEhf//dGuWOruC2SMcTTYm', NULL),
(4, 'ali@email.com', '$2b$12$399KLx5OM9DlhPYnOgd.ruHPvA3icab3lTPio558tLk/sSY061MNi', NULL);

-- Görevler
INSERT INTO public.gorevler (gorev_id, baslik, aciklama, puan_degeri, ceza_puani, tur, siklik, kategori, aidiyet, olusturma_tarihi) VALUES
(1, 'Bulaşık Yıkama', 'Akşam yemeğinden sonra bulaşıkları yıka', 50, -25, 'Rutin', 'Gunluk', 'Temizlik', 'Ortak', '2025-12-25 12:55:13.910213'),
(2, 'Oda Toplama', 'Kendi odanı topla ve düzenle', 30, -15, 'Rutin', 'Gunluk', 'Temizlik', 'Kisisel', '2025-12-25 12:55:13.910213'),
(3, 'Ödev Yapma', 'Günlük ödevlerini tamamla', 100, -50, 'Rutin', 'Gunluk', 'Egitim', 'Kisisel', '2025-12-25 12:55:13.910213'),
(4, 'Alışveriş', 'Haftalık market alışverişi', 150, -75, 'Ozel', 'Haftalik', 'Alisveris', 'Ortak', '2025-12-25 12:55:13.910213'),
(5, 'Çöp Atmak', 'Evdeki çöpleri dışarı at', 20, -10, 'Rutin', 'Gunluk', 'Temizlik', 'Ortak', '2025-12-25 12:55:13.910213'),
(8, 'Test Gorev', 'Test', 10, 0, 'Rutin', 'Gunluk', 'Temizlik', 'Kisisel', '2025-12-28 14:09:11.3398'),
(9, 'Su iç', 'Su', 10, -5, 'Rutin', 'Gunluk', 'Yemek', 'Kisisel', '2025-12-28 14:18:00.926675');

-- Birey Rozetleri
INSERT INTO public.birey_rozetleri (birey_id, rozet_id, kazanilma_tarihi) VALUES
(1, 7, '2025-12-25 12:55:13.910213'),
(2, 7, '2025-12-25 12:55:13.910213'),
(3, 7, '2025-12-25 12:55:13.910213'),
(4, 7, '2025-12-25 12:55:13.910213'),
(4, 2, '2025-12-28 13:47:03.232939'),
(1, 1, '2025-12-28 14:03:03.362308'),
(1, 2, '2025-12-28 15:32:42.123719'),
(1, 3, '2025-12-28 15:33:38.20926');

-- Görev Son Atama
INSERT INTO public.gorev_son_atama (gorev_id, son_atama_tarihi) VALUES
(4, '2025-12-25 12:56:21.917175'),
(1, '2025-12-28 13:42:16.37855'),
(2, '2025-12-28 13:42:16.37855'),
(3, '2025-12-28 13:42:16.37855'),
(5, '2025-12-28 13:42:16.37855');

-- Görev Atamaları
INSERT INTO public.gorevatamalari (atama_id, gorev_id, birey_id, tarih, atama_notu, durum, tamamlanma_tarihi) VALUES
(1, 1, 2, '2025-12-25 12:55:13.910213', 'Ortak görev atandı', 'Beklemede', NULL),
(3, 2, 2, '2025-12-25 12:55:13.910213', 'Kişisel görev atandı', 'Beklemede', NULL),
(4, 2, 3, '2025-12-25 12:55:13.910213', 'Kişisel görev atandı', 'Beklemede', NULL),
(7, 3, 2, '2025-12-25 12:55:13.910213', 'Kişisel görev atandı', 'Beklemede', NULL),
(8, 3, 3, '2025-12-25 12:55:13.910213', 'Kişisel görev atandı', 'Beklemede', NULL),
(9, 3, 4, '2025-12-25 12:55:13.910213', 'Kişisel görev atandı', 'OnayBekliyor', NULL),
(10, 4, 3, '2025-12-25 12:55:13.910213', 'Ortak görev atandı', 'Beklemede', NULL),
(12, 1, 2, '2025-12-25 12:56:21.917175', 'Ortak görev atandı', 'Beklemede', NULL),
(14, 2, 2, '2025-12-25 12:56:21.917175', 'Kişisel görev atandı', 'Beklemede', NULL),
(15, 2, 3, '2025-12-25 12:56:21.917175', 'Kişisel görev atandı', 'Beklemede', NULL),
(16, 2, 4, '2025-12-25 12:56:21.917175', 'Kişisel görev atandı', 'OnayBekliyor', NULL),
(17, 3, 1, '2025-12-25 12:56:21.917175', 'Kişisel görev atandı', 'Beklemede', NULL),
(18, 3, 2, '2025-12-25 12:56:21.917175', 'Kişisel görev atandı', 'Beklemede', NULL),
(19, 3, 3, '2025-12-25 12:56:21.917175', 'Kişisel görev atandı', 'Beklemede', NULL),
(21, 4, 3, '2025-12-25 12:56:21.917175', 'Ortak görev atandı', 'Beklemede', NULL),
(23, 1, 2, '2025-12-28 13:42:16.37855', 'Ortak görev atandı', 'Beklemede', NULL),
(25, 2, 2, '2025-12-28 13:42:16.37855', 'Kişisel görev atandı', 'Beklemede', NULL),
(26, 2, 3, '2025-12-28 13:42:16.37855', 'Kişisel görev atandı', 'Beklemede', NULL),
(27, 2, 4, '2025-12-28 13:42:16.37855', 'Kişisel görev atandı', 'OnayBekliyor', NULL),
(29, 3, 2, '2025-12-28 13:42:16.37855', 'Kişisel görev atandı', 'Beklemede', NULL),
(30, 3, 3, '2025-12-28 13:42:16.37855', 'Kişisel görev atandı', 'Beklemede', NULL),
(31, 3, 4, '2025-12-28 13:42:16.37855', 'Kişisel görev atandı', 'OnayBekliyor', NULL),
(32, 5, 3, '2025-12-28 13:42:16.37855', 'Ortak görev atandı', 'Beklemede', NULL),
(20, 3, 4, '2025-12-25 12:56:21.917175', 'Kişisel görev atandı', 'Yapildi', '2025-12-28 13:47:03.232939'),
(5, 2, 4, '2025-12-25 12:55:13.910213', 'Kişisel görev atandı', 'Yapildi', '2025-12-28 13:47:14.599362'),
(2, 2, 1, '2025-12-25 12:55:13.910213', 'Kişisel görev atandı', 'Yapildi', '2025-12-28 14:03:03.362308'),
(13, 2, 1, '2025-12-25 12:56:21.917175', 'Kişisel görev atandı', 'Yapildi', '2025-12-28 14:03:13.374629'),
(11, 5, 1, '2025-12-25 12:55:13.910213', 'Ortak görev atandı', 'Yapildi', '2025-12-28 14:03:17.14188'),
(33, 8, 2, '2025-12-28 14:09:11.3398', 'Kisisel gorev atandi', 'Beklemede', NULL),
(34, 8, 3, '2025-12-28 14:09:11.3398', 'Kisisel gorev atandi', 'Beklemede', NULL),
(35, 8, 4, '2025-12-28 14:09:11.3398', 'Kisisel gorev atandi', 'OnayBekliyor', NULL),
(36, 8, 1, '2025-12-28 14:09:11.3398', 'Kisisel gorev atandi', 'Beklemede', NULL),
(37, 9, 2, '2025-12-28 14:18:00.926675', 'Kisisel gorev atandi', 'Beklemede', NULL),
(38, 9, 3, '2025-12-28 14:18:00.926675', 'Kisisel gorev atandi', 'Beklemede', NULL),
(39, 9, 4, '2025-12-28 14:18:00.926675', 'Kisisel gorev atandi', 'OnayBekliyor', NULL),
(40, 9, 1, '2025-12-28 14:18:00.926675', 'Kisisel gorev atandi', 'Yapildi', '2025-12-28 14:18:32.322247'),
(22, 5, 1, '2025-12-25 12:56:21.917175', 'Ortak görev atandı', 'Yapildi', '2025-12-28 15:32:42.123719'),
(6, 3, 1, '2025-12-25 12:55:13.910213', 'Kişisel görev atandı', 'Yapildi', '2025-12-28 15:33:05.34668'),
(24, 2, 1, '2025-12-28 13:42:16.37855', 'Kişisel görev atandı', 'Yapildi', '2025-12-28 15:33:30.37804'),
(28, 3, 1, '2025-12-28 13:42:16.37855', 'Kişisel görev atandı', 'Yapildi', '2025-12-28 15:33:38.20926');

-- Sequence değerlerini güncelle
SELECT pg_catalog.setval('public.ailebireyleri_birey_id_seq', 6, true);
SELECT pg_catalog.setval('public.gorevler_gorev_id_seq', 10, true);
SELECT pg_catalog.setval('public.rozetler_rozet_id_seq', 12, true);
SELECT pg_catalog.setval('public.seq', 44, true);

-- ============================================
-- CONSTRAINTS
-- ============================================

ALTER TABLE ONLY public.ailebireyleri
    ADD CONSTRAINT ailebireyleri_pkey PRIMARY KEY (birey_id);

ALTER TABLE ONLY public.birey_rozetleri
    ADD CONSTRAINT birey_rozetleri_pkey PRIMARY KEY (birey_id, rozet_id);

ALTER TABLE ONLY public.gorev_son_atama
    ADD CONSTRAINT gorev_son_atama_pkey PRIMARY KEY (gorev_id);

ALTER TABLE ONLY public.gorevatamalari
    ADD CONSTRAINT gorevatamalari_gorev_id_birey_id_tarih_key UNIQUE (gorev_id, birey_id, tarih);

ALTER TABLE ONLY public.gorevatamalari
    ADD CONSTRAINT gorevatamalari_pkey PRIMARY KEY (atama_id);

ALTER TABLE ONLY public.gorevler
    ADD CONSTRAINT gorevler_pkey PRIMARY KEY (gorev_id);

ALTER TABLE ONLY public.ozelbilgiler
    ADD CONSTRAINT ozelbilgiler_email_key UNIQUE (email);

ALTER TABLE ONLY public.ozelbilgiler
    ADD CONSTRAINT ozelbilgiler_pkey PRIMARY KEY (birey_id);

ALTER TABLE ONLY public.rozetler
    ADD CONSTRAINT rozetler_pkey PRIMARY KEY (rozet_id);

ALTER TABLE ONLY public.rozetler
    ADD CONSTRAINT rozetler_rozet_adi_key UNIQUE (rozet_adi);

-- ============================================
-- INDEXES
-- ============================================

CREATE INDEX idx_gorevatamalari_birey ON public.gorevatamalari USING btree (birey_id);
CREATE INDEX idx_gorevatamalari_durum ON public.gorevatamalari USING btree (durum);
CREATE INDEX idx_gorevler_aidiyet ON public.gorevler USING btree (aidiyet);
CREATE INDEX idx_gorevler_siklik ON public.gorevler USING btree (siklik);

-- ============================================
-- FOREIGN KEYS
-- ============================================

ALTER TABLE ONLY public.birey_rozetleri
    ADD CONSTRAINT birey_rozetleri_birey_id_fkey FOREIGN KEY (birey_id) REFERENCES public.ailebireyleri(birey_id) ON DELETE CASCADE;

ALTER TABLE ONLY public.birey_rozetleri
    ADD CONSTRAINT birey_rozetleri_rozet_id_fkey FOREIGN KEY (rozet_id) REFERENCES public.rozetler(rozet_id) ON DELETE CASCADE;

ALTER TABLE ONLY public.gorev_son_atama
    ADD CONSTRAINT gorev_son_atama_gorev_id_fkey FOREIGN KEY (gorev_id) REFERENCES public.gorevler(gorev_id) ON DELETE CASCADE;

ALTER TABLE ONLY public.gorevatamalari
    ADD CONSTRAINT gorevatamalari_birey_id_fkey FOREIGN KEY (birey_id) REFERENCES public.ailebireyleri(birey_id) ON DELETE CASCADE;

ALTER TABLE ONLY public.gorevatamalari
    ADD CONSTRAINT gorevatamalari_gorev_id_fkey FOREIGN KEY (gorev_id) REFERENCES public.gorevler(gorev_id) ON DELETE CASCADE;

ALTER TABLE ONLY public.ozelbilgiler
    ADD CONSTRAINT ozelbilgiler_birey_id_fkey FOREIGN KEY (birey_id) REFERENCES public.ailebireyleri(birey_id) ON DELETE CASCADE;

-- ============================================
-- EK FONKSİYONLAR VE VİEWLER (Proje Gereksinimleri)
-- ============================================

-- 1. UNION KULLANILAN VIEW: Tüm görev durumlarını birleştirir
CREATE VIEW public.tum_gorev_kategorileri AS
    SELECT baslik, 'Aktif' as durum_grubu FROM public.aktif_gorevler
    UNION
    SELECT baslik, 'Tamamlanan' as durum_grubu FROM public.basarili_gorevler
    UNION
    SELECT baslik, 'Başarısız' as durum_grubu FROM public.basarisiz_gorevler;

-- 2. AGGREGATE + HAVING KULLANAN FONKSİYON: Kategori istatistikleri
CREATE FUNCTION public.kategori_istatistikleri(min_gorev_sayisi INTEGER DEFAULT 1)
RETURNS TABLE(kategori public.gorev_kategori_enum, toplam_gorev BIGINT, ortalama_puan NUMERIC)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT g.kategori, COUNT(*) as toplam, ROUND(AVG(g.puan_degeri)::NUMERIC, 2)
    FROM gorevler g
    GROUP BY g.kategori
    HAVING COUNT(*) >= min_gorev_sayisi
    ORDER BY toplam DESC;
END;
$$;

-- 3. CURSOR VE RECORD KULLANAN FONKSİYON: Detaylı birey raporu
CREATE FUNCTION public.birey_detayli_rapor(p_birey_id INTEGER)
RETURNS TABLE(rapor_satiri TEXT)
LANGUAGE plpgsql
AS $$
DECLARE
    birey_rec RECORD;
    gorev_cursor CURSOR FOR 
        SELECT g.baslik, ga.durum, ga.tarih
        FROM gorevatamalari ga
        JOIN gorevler g ON g.gorev_id = ga.gorev_id
        WHERE ga.birey_id = p_birey_id
        ORDER BY ga.tarih DESC
        LIMIT 20;
    gorev_rec RECORD;
    gorev_sayisi INTEGER := 0;
BEGIN
    -- Birey bilgilerini al (RECORD kullanımı)
    SELECT * INTO birey_rec FROM ailebireyleri WHERE birey_id = p_birey_id;
    
    IF NOT FOUND THEN
        rapor_satiri := 'HATA: Birey bulunamadı!';
        RETURN NEXT;
        RETURN;
    END IF;
    
    rapor_satiri := '========================================';
    RETURN NEXT;
    rapor_satiri := 'KULLANICI: ' || birey_rec.ad || ' ' || birey_rec.soyad;
    RETURN NEXT;
    rapor_satiri := '========================================';
    RETURN NEXT;
    rapor_satiri := 'Rol: ' || birey_rec.rol || ' | Yetki: ' || birey_rec.yetki_turu;
    RETURN NEXT;
    rapor_satiri := 'Toplam XP: ' || birey_rec.toplam_xp;
    RETURN NEXT;
    rapor_satiri := '----------------------------------------';
    RETURN NEXT;
    rapor_satiri := 'SON GÖREVLER:';
    RETURN NEXT;
    
    -- Cursor ile görevleri döndür
    OPEN gorev_cursor;
    LOOP
        FETCH gorev_cursor INTO gorev_rec;
        EXIT WHEN NOT FOUND;
        gorev_sayisi := gorev_sayisi + 1;
        rapor_satiri := gorev_sayisi || '. ' || gorev_rec.baslik || ' [' || gorev_rec.durum || '] - ' || TO_CHAR(gorev_rec.tarih, 'DD/MM/YYYY');
        RETURN NEXT;
    END LOOP;
    CLOSE gorev_cursor;
    
    IF gorev_sayisi = 0 THEN
        rapor_satiri := '(Henüz görev atanmamış)';
        RETURN NEXT;
    END IF;
    
    rapor_satiri := '========================================';
    RETURN NEXT;
END;
$$;

-- 4. Baslik üzerinde arama için INDEX (Parametre ile arama için)
CREATE INDEX idx_gorevler_baslik ON public.gorevler USING btree (baslik);

-- 5. INTERSECT kullanan fonksiyon: Hem tamamlanmış hem aktif görevi olan kullanıcılar
CREATE FUNCTION public.aktif_ve_basarili_bireyler()
RETURNS TABLE(birey_id INTEGER, ad VARCHAR, soyad VARCHAR)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT a.birey_id, a.ad, a.soyad FROM ailebireyleri a
    WHERE a.birey_id IN (
        SELECT ga.birey_id FROM gorevatamalari ga WHERE ga.durum = 'Yapildi'
        INTERSECT
        SELECT ga2.birey_id FROM gorevatamalari ga2 WHERE ga2.durum = 'Beklemede'
    );
END;
$$;

-- ============================================
-- EK ÖRNEK VERİLER (Her tabloda 10+ kayıt için)
-- ============================================

-- Ek Aile Bireyleri (mevcut 4, 6 daha ekleniyor = 10)
INSERT INTO public.ailebireyleri (birey_id, ad, soyad, rol, dogum_tarihi, toplam_xp, kayit_tarihi, yetki_turu) VALUES
(5, 'Fatma', 'Yilmaz', 'Diger', '1998-07-22', 50, '2025-12-28 16:00:00', 'Child'),
(6, 'Ahmet', 'Yilmaz', 'Cocuk', '2012-04-15', 75, '2025-12-28 16:00:00', 'Child'),
(7, 'Elif', 'Kaya', 'Anne', '1980-11-30', 200, '2025-12-28 16:00:00', 'Parent'),
(8, 'Murat', 'Kaya', 'Baba', '1978-03-18', 180, '2025-12-28 16:00:00', 'Parent'),
(9, 'Can', 'Kaya', 'Cocuk', '2013-09-05', 60, '2025-12-28 16:00:00', 'Child'),
(10, 'Selin', 'Kaya', 'Cocuk', '2016-01-20', 40, '2025-12-28 16:00:00', 'Child');

-- Ek Özel Bilgiler
INSERT INTO public.ozelbilgiler (birey_id, email, sifre, son_giris) VALUES
(5, 'fatma@email.com', '$2b$12$.v3FAE6/MyLcL1aNuTQnduPcx0m99W69fsErHZf9vcqrpLCQqJPZC', NULL),
(6, 'ahmet@email.com', '$2b$12$.v3FAE6/MyLcL1aNuTQnduPcx0m99W69fsErHZf9vcqrpLCQqJPZC', NULL),
(7, 'elif@email.com', '$2b$12$.v3FAE6/MyLcL1aNuTQnduPcx0m99W69fsErHZf9vcqrpLCQqJPZC', NULL),
(8, 'murat@email.com', '$2b$12$.v3FAE6/MyLcL1aNuTQnduPcx0m99W69fsErHZf9vcqrpLCQqJPZC', NULL),
(9, 'can@email.com', '$2b$12$.v3FAE6/MyLcL1aNuTQnduPcx0m99W69fsErHZf9vcqrpLCQqJPZC', NULL),
(10, 'selin@email.com', '$2b$12$.v3FAE6/MyLcL1aNuTQnduPcx0m99W69fsErHZf9vcqrpLCQqJPZC', NULL);

-- Ek Görevler (mevcut 7, 5 daha ekleniyor = 12)
INSERT INTO public.gorevler (gorev_id, baslik, aciklama, puan_degeri, ceza_puani, tur, siklik, kategori, aidiyet, olusturma_tarihi) VALUES
(10, 'Kitap Okuma', 'Günde en az 30 dakika kitap oku', 40, -20, 'Rutin', 'Gunluk', 'Egitim', 'Kisisel', '2025-12-28 16:00:00'),
(11, 'Spor Yapma', 'Günlük egzersiz yap', 35, -15, 'Rutin', 'Gunluk', 'Diger', 'Kisisel', '2025-12-28 16:00:00'),
(12, 'Bahçe Sulama', 'Bahçedeki bitkileri sula', 25, -10, 'Rutin', 'Gunluk', 'Diger', 'Ortak', '2025-12-28 16:00:00'),
(13, 'Yemek Hazırlama', 'Akşam yemeği hazırla', 60, -30, 'Rutin', 'Gunluk', 'Yemek', 'Ortak', '2025-12-28 16:00:00'),
(14, 'Fatura Ödeme', 'Aylık faturaları öde', 80, -40, 'Ozel', 'Aylik', 'Diger', 'Ortak', '2025-12-28 16:00:00');

-- Ek Rozetler (mevcut 9, 3 daha ekleniyor = 12)
INSERT INTO public.rozetler (rozet_id, rozet_adi, hedef_puan, aciklama) VALUES
(11, 'Usta', 5000, '5000 puan kazandınız'),
(12, 'Efsane', 10000, '10000 puan kazandınız'),
(13, 'Şampiyon', 7500, '7500 puan kazandınız');

-- Ek Birey Rozetleri
INSERT INTO public.birey_rozetleri (birey_id, rozet_id, kazanilma_tarihi) VALUES
(5, 1, '2025-12-28 16:00:00'),
(6, 1, '2025-12-28 16:00:00'),
(7, 1, '2025-12-28 16:00:00'),
(7, 2, '2025-12-28 16:00:00'),
(8, 1, '2025-12-28 16:00:00'),
(8, 2, '2025-12-28 16:00:00'),
(9, 1, '2025-12-28 16:00:00'),
(10, 1, '2025-12-28 16:00:00');

-- Ek Görev Atamaları (daha fazla kayıt için)
INSERT INTO public.gorevatamalari (atama_id, gorev_id, birey_id, tarih, atama_notu, durum, tamamlanma_tarihi) VALUES
(43, 10, 5, '2025-12-28 16:00:00', 'Kisisel gorev atandi', 'Beklemede', NULL),
(44, 10, 6, '2025-12-28 16:00:00', 'Kisisel gorev atandi', 'Yapildi', '2025-12-28 17:00:00'),
(45, 11, 7, '2025-12-28 16:00:00', 'Kisisel gorev atandi', 'Beklemede', NULL),
(46, 11, 8, '2025-12-28 16:00:00', 'Kisisel gorev atandi', 'Yapildi', '2025-12-28 17:30:00'),
(47, 12, 9, '2025-12-28 16:00:00', 'Ortak gorev atandi', 'OnayBekliyor', NULL),
(48, 12, 10, '2025-12-28 16:00:00', 'Ortak gorev atandi', 'OnayBekliyor', NULL),
(49, 13, 5, '2025-12-28 16:00:00', 'Ortak gorev atandi', 'Beklemede', NULL),
(50, 13, 6, '2025-12-28 16:00:00', 'Ortak gorev atandi', 'Yapilmadi', NULL),
(51, 14, 7, '2025-12-28 16:00:00', 'Ortak gorev atandi', 'Yapildi', '2025-12-28 18:00:00'),
(52, 14, 8, '2025-12-28 16:00:00', 'Ortak gorev atandi', 'Beklemede', NULL);

-- Sequence değerlerini güncelle
SELECT pg_catalog.setval('public.ailebireyleri_birey_id_seq', 12, true);
SELECT pg_catalog.setval('public.gorevler_gorev_id_seq', 16, true);
SELECT pg_catalog.setval('public.rozetler_rozet_id_seq', 15, true);
SELECT pg_catalog.setval('public.seq', 55, true);

-- ============================================
-- TRIGGERS (En sona taşındı - INSERT'lerden sonra)
-- ============================================

CREATE TRIGGER gorev_atama_trigger AFTER INSERT ON public.gorevler FOR EACH ROW EXECUTE FUNCTION public.taskmanager();
CREATE TRIGGER puan_trigger AFTER UPDATE ON public.gorevatamalari FOR EACH ROW EXECUTE FUNCTION public.updatepoint();

-- Completed on 2025-12-28 16:09:12

--
-- PostgreSQL database dump complete (pgAdmin Compatible)
--
