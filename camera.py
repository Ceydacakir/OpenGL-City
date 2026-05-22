# ==============================================================================
#                      BİRİNCİ ŞAHIS (FPS) KAMERA MODÜLÜ (CAMERA CLASS)
# ==============================================================================
# Bu modül, kullanıcının 3D uzayda özgürce dolaşmasını, klavye girişiyle hareket
# etmesini (W, A, S, D, Space, LShift) ve fareyle etrafa bakmasını sağlar.
#
# MATRİS İŞLEMLERİ (PyGLM):
# ------------------------------------------------------------------------------
# * Proje teknik gereksinimlerine uygun olarak NumPy yerine PyGLM kullanılmıştır.
# * glm.lookAt: Kameranın konumundan bakış hedefine doğru bir "Görünüm Matrisi" (View Matrix) üretir.
# * Euler Açıları (Yaw & Pitch): Farenin sağa-sola (Yaw) ve yukarı-aşağı (Pitch)
#   hareketlerine göre kameranın bakış yönünü günceller.
# * Kamera Yön Vektörleri (Front, Right, Up): glm.normalize ve glm.cross yardımıyla
#   kameranın her an ileriye, sağa ve yukarıya hangi yön vektörüyle baktığını hesaplar.
# ==============================================================================

import glm
import math
import pygame

class Camera:
    """
    3 Boyutlu uzayda gezinmeyi ve bakış matrisini PyGLM ile güncellemeyi koordine eden sınıf.
    """
    def __init__(self, position=None, up=None, yaw=-90.0, pitch=0.0):
        # Kameranın 3D uzaydaki konumi (Varsayılan: X=0, Y=1.5, Z=8)
        self.position = glm.vec3(0.0, 1.5, 8.0) if position is None else glm.vec3(position[0], position[1], position[2])
        # Dünyanın yukarı yön vektörü (Genelde Y ekseni: +1)
        self.world_up = glm.vec3(0.0, 1.0, 0.0) if up is None else glm.vec3(up[0], up[1], up[2])

        # Bakış açıları (Yaw: Sağa/Sola dönme, Pitch: Yukarı/Aşağı bakma)
        self.yaw = yaw
        self.pitch = pitch

        # Kameranın kendi yön vektörleri (PyGLM Vektörleri)
        self.front = glm.vec3(0.0, 0.0, -1.0) # İleri bakan vektör
        self.right = glm.vec3(0.0)             # Sağa bakan vektör
        self.up = glm.vec3(0.0)                # Yukarı bakan vektör

        # Hareket ve bakış hassasiyeti ayarları
        self.movement_speed = 5.0      # Hareket hızı (Kademeli değişebilir)
        self.mouse_sensitivity = 0.1   # Fare hassasiyeti
        self.zoom = 45.0               # Görüş Alanı (FOV) açısı

        # Vektörleri ilk kez hesaplıyoruz
        self.update_vectors()

    def get_view_matrix(self): #Görünüm matrisini döndürür.
        """Kameranın o anki bakış matrisini PyGLM lookAt fonksiyonu ile döner."""
        return glm.lookAt(self.position, self.position + self.front, self.up)

    def process_keyboard(self, keys, delta_time): #Klavye tuşlarına göre kamera konumunu günceller.
        """Klavye tuşlarına (W, A, S, D, Space, LShift) göre kamera konumunu günceller."""
        velocity = self.movement_speed * delta_time #Klavye tuşlarına göre kamera hızını ayarlar.
        
        # [W] - İleri git 
        if keys[pygame.K_w]:
            self.position += self.front * velocity
        # [S] - Geri git
        if keys[pygame.K_s]:
            self.position -= self.front * velocity
        # [A] - Sola git
        if keys[pygame.K_a]:
            self.position -= self.right * velocity
        # [D] - Sağa git
        if keys[pygame.K_d]:
            self.position += self.right * velocity
        # [SPACE] - Yukarı uçuş
        if keys[pygame.K_SPACE]:
            self.position += self.world_up * velocity
        # [LSHIFT] - Aşağı iniş
        if keys[pygame.K_LSHIFT]:
            self.position -= self.world_up * velocity

    def process_mouse_movement(self, xoffset, yoffset, constrain_pitch=True):
        """Farenin hareket mesafesine göre bakış açılarını (Yaw & Pitch) günceller."""
        xoffset *= self.mouse_sensitivity # Fare hassasiyetini arttır   
        yoffset *= self.mouse_sensitivity # Fare hassasiyetini arttır

        self.yaw += xoffset # Y ekseninde döndür
        self.pitch += yoffset # X ekseninde döndür

        # Kameranın kafa üstü takla atmasını engellemek için yukarı-aşağı bakışı kısıtlıyoruz
        if constrain_pitch:
            self.pitch = max(-89.0, min(89.0, self.pitch)) # Yukarı ve aşağı bakışı kısıtla

        # Yön vektörlerini yeni açılara göre yeniden hesaplıyoruz
        self.update_vectors()

    def update_vectors(self):
        """Kameranın Euler açılarına göre yön vektörlerini PyGLM ile hesaplar."""
        front = glm.vec3()
        front.x = math.cos(math.radians(self.yaw)) * math.cos(math.radians(self.pitch))
        front.y = math.sin(math.radians(self.pitch))
        front.z = math.sin(math.radians(self.yaw)) * math.cos(math.radians(self.pitch))

        self.front = glm.normalize(front)
        # Kamera sağı, ileri vektörü ile dünyanın yukarısının vektörel çarpımıdır (Cross Product)
        self.right = glm.normalize(glm.cross(self.front, self.world_up))
        # Kamera yukarısı ise sağ ve ileri vektörlerinin vektörel çarpımıdır
        self.up = glm.normalize(glm.cross(self.right, self.front))
