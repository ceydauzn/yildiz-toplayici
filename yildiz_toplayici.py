import math
import random
import pygame

# Pygame'i başlatıyoruz
pygame.init()

# Ekran boyutları ve başlık
GENISLIK = 600
YUKSEKLIK = 700
ekran = pygame.display.set_mode((GENISLIK, YUKSEKLIK))
pygame.display.set_caption("Yıldız Toplayıcı")

# Renkler (RGB)
UZAY_LACIVERT = (15, 20, 45)
BEYAZ = (255, 255, 255)
ALTIN_SARI = (255, 215, 0)
PARLAK_MAVI = (70, 190, 255)
METEOR_KIRMIZI = (235, 75, 75)
METEOR_TURUNCU = (255, 145, 60)

# Yazı tipleri ve FPS saati
yazi_tipi = pygame.font.SysFont("arial", 26, bold=True)
buyuk_yazi = pygame.font.SysFont("arial", 46, bold=True)
saat = pygame.time.Clock()

# Arka plandaki süs yıldızları
arka_yildizlar = [
    (random.randint(0, GENISLIK), random.randint(0, YUKSEKLIK), random.randint(1, 3))
    for _ in range(55)
]


def yildiz_ciz(yuzey, merkez_x, merkez_y, dis_yaricap, renk):
    """Ekrana 5 köşeli bir yıldız çizer."""
    noktalar = []
    ic_yaricap = dis_yaricap * 0.45
    for i in range(10):
        aci = math.radians(i * 36 - 90)
        yaricap = dis_yaricap if i % 2 == 0 else ic_yaricap
        x = merkez_x + yaricap * math.cos(aci)
        y = merkez_y + yaricap * math.sin(aci)
        noktalar.append((x, y))
    pygame.draw.polygon(yuzey, renk, noktalar)


def yeni_nesne_olustur(hiz_ekstra):
    """Ekranın üstünden düşecek yeni bir yıldız veya meteor kutusu üretir."""
    x = random.randint(25, GENISLIK - 55)
    kutu = pygame.Rect(x, -35, 30, 30)
    hiz = random.uniform(3.5, 5.5) + hiz_ekstra
    return {"kutu": kutu, "hiz": hiz}


def oyunu_sifirla():
    """Oyunu başlangıç değerlerine döndürür."""
    oyuncu = pygame.Rect(GENISLIK // 2 - 45, YUKSEKLIK - 65, 90, 20)
    return oyuncu, [], [], 0, 3, False


oyuncu, yildizlar, meteorlar, puan, can, oyun_bitti = oyunu_sifirla()
oyuncu_hizi = 8
sayac = 0
calisiyor = True

# --- ANA OYUN DÖNGÜSÜ ---
while calisiyor:
    saat.tick(60)  # Oyun saniyede 60 kare hızında çalışır

    # 1. Olayları (klavye, kapatma tuşu vb.) kontrol et
    for olay in pygame.event.get():
        if olay.type == pygame.QUIT:
            calisiyor = False
        if oyun_bitti and olay.type == pygame.KEYDOWN and olay.key == pygame.K_r:
            oyuncu, yildizlar, meteorlar, puan, can, oyun_bitti = oyunu_sifirla()

    # 2. Oyun devam ediyorsa hareket ve çarpışmaları güncelle
    if not oyun_bitti:
        tuslar = pygame.key.get_pressed()
        if (tuslar[pygame.K_LEFT] or tuslar[pygame.K_a]) and oyuncu.left > 0:
            oyuncu.x -= oyuncu_hizi
        if (tuslar[pygame.K_RIGHT] or tuslar[pygame.K_d]) and oyuncu.right < GENISLIK:
            oyuncu.x += oyuncu_hizi

        # Puan arttıkça oyun biraz hızlanır
        hiz_ekstra = puan // 100 * 0.5
        sayac += 1

        if sayac % 35 == 0:
            yildizlar.append(yeni_nesne_olustur(hiz_ekstra))
        if sayac % 65 == 0:
            meteorlar.append(yeni_nesne_olustur(hiz_ekstra))

        # Yıldızları aşağı indir ve yakalanıp yakalanmadığına bak
        for yildiz in yildizlar[:]:
            yildiz["kutu"].y += yildiz["hiz"]
            if oyuncu.colliderect(yildiz["kutu"]):
                puan += 10
                yildizlar.remove(yildiz)
            elif yildiz["kutu"].top > YUKSEKLIK:
                yildizlar.remove(yildiz)

        # Meteorları aşağı indir ve çarpışma kontrolü yap
        for meteor in meteorlar[:]:
            meteor["kutu"].y += meteor["hiz"]
            if oyuncu.colliderect(meteor["kutu"]):
                can -= 1
                meteorlar.remove(meteor)
                if can <= 0:
                    oyun_bitti = True
            elif meteor["kutu"].top > YUKSEKLIK:
                meteorlar.remove(meteor)

    # 3. Her şeyi ekrana çiz
    ekran.fill(UZAY_LACIVERT)

    for ax, ay, ar in arka_yildizlar:
        pygame.draw.circle(ekran, BEYAZ, (ax, ay), ar)

    # Oyuncu gemisini çiz
    pygame.draw.rect(ekran, PARLAK_MAVI, oyuncu, border_radius=10)

    # Yıldızları çiz
    for yildiz in yildizlar:
        k = yildiz["kutu"]
        yildiz_ciz(ekran, k.centerx, k.centery, 16, ALTIN_SARI)

    # Meteorları çiz
    for meteor in meteorlar:
        k = meteor["kutu"]
        pygame.draw.circle(ekran, METEOR_KIRMIZI, k.center, 15)
        pygame.draw.circle(ekran, METEOR_TURUNCU, (k.centerx - 4, k.centery - 4), 6)

    # Puan ve Can bilgisini yazdır
    puan_metni = yazi_tipi.render(f"Puan: {puan}", True, BEYAZ)
    can_metni = yazi_tipi.render(f"Can: {can}", True, BEYAZ)
    ekran.blit(puan_metni, (20, 18))
    ekran.blit(can_metni, (GENISLIK - 110, 18))

    # Oyun bittiyse bilgi ekranını göster
    if oyun_bitti:
        bitti_metni = buyuk_yazi.render("OYUN BİTTİ!", True, METEOR_KIRMIZI)
        tekrar_metni = yazi_tipi.render("Tekrar oynamak için R tuşuna bas", True, BEYAZ)
        ekran.blit(bitti_metni, bitti_metni.get_rect(center=(GENISLIK // 2, YUKSEKLIK // 2 - 25)))
        ekran.blit(tekrar_metni, tekrar_metni.get_rect(center=(GENISLIK // 2, YUKSEKLIK // 2 + 30)))

    pygame.display.flip()

pygame.quit()