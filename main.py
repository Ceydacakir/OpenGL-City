# ==============================================================================
#                      KÜÇÜK ŞEHİR MEYDANI - 3D BİLGİSAYAR GRAFİĞİ PROJESİ
# ==============================================================================
# Bu proje, Pygame ve PyOpenGL kütüphaneleri kullanılarak geliştirilmiş,
# modern 3D grafik programlama tekniklerini barındıran etkileşimli bir şehir meydanıdır.
#
# PROJE MİMARİSİ VE DOSYA İŞLEVLERİ:
# ------------------------------------------------------------------------------
# 1. main.py          : Uygulamanın ana giriş noktasıdır. Pencere yönetimi, ana döngü,
#                       klavye/fare etkileşimleri, ışıklandırma matrisleri ve çizim
#                       çağrıları bu dosyada koordine edilir.
# 2. camera.py        : Kameranın 3D uzaydaki konumunu (View Matrix), W-A-S-D ve Mouse
#                       girişlerine göre güncelleyen birinci şahıs (FPS) kamera sınıfını barındırır.
# 3. shader.py        : GPU üzerinde çalışan Vertex ve Fragment Shader dosyalarını okuyarak
#                       OpenGL programı olarak derleyen ve aktif hale getiren yardımcıdır.
# 4. mesh_data.py     : Sahnedeki düzlem (zemin) için köşe (position, normal, UV) verilerini
#                       üreten ve NumPy dizisi formatında sunan modüldür.
# 5. obj_loader.py    : Blender vb. 3D tasarım araçlarından ihraç edilmiş gelişmiş OBJ/MTL
#                       modellerini çoklu malzeme (multi-material), renk ve doku eşleşmeleriyle
#                       birlikte parse eden ve VAO uyumlu hale getiren yükleyicidir.
# 6. texture_loader.py: Sahnedeki nesneler için .jpg/.png uzantılı resim dosyalarını okuyarak
#                       OpenGL dokusuna (GPU Texture) çeviren ve bağlayan doku yükleyicidir.
#
# IŞIKLANDIRMA MODELİ:
# ------------------------------------------------------------------------------
# * GÜNEŞ IŞIĞI (Directional Light): Tüm sahneyi aydınlatan, yönü ok tuşlarıyla değiştirilebilen,
#   Ambient + Diffuse + Specular bileşenlerinden oluşan dinamik sonsuz ışık kaynağı.
# * SOKAK LAMBASI (Spotlight / Projektör): Sokak lambasından aşağıya doğru koni şeklinde yayılan,
#   kenarları yumuşatılmış (inner/outer cutoff), açılıp kapatılabilen odaklanmış ışık kaynağı.

import pygame
from pygame.locals import *
from OpenGL.GL import *
import numpy as np
import math
import sys

# Kendi yazdığımız modüllerimiz
from shader import load_shaders
from camera import Camera
import mesh_data
from obj_loader import load_obj, load_house_model, load_cat_model, load_fountain_model
from texture_loader import load_texture
from scene_object import create_object, ModelMesh

# ----------------- PYGLM TABANLI MATRİS YARDIMCILARI -----------------
import glm

def perspective(fov_deg, aspect, near, far):
    """PyGLM kullanarak perspektif projeksiyon matrisi oluşturur."""
    return glm.perspective(glm.radians(fov_deg), aspect, near, far)

def translate(x, y, z):
    """PyGLM kullanarak öteleme (Translation) matrisi oluşturur."""
    return glm.translate(glm.mat4(1.0), glm.vec3(x, y, z))

def scale(sx, sy, sz):
    """PyGLM kullanarak ölçekleme (Scale) matrisi oluşturur."""
    return glm.scale(glm.mat4(1.0), glm.vec3(sx, sy, sz))

def rotate_y(angle_deg):
    """PyGLM kullanarak Y ekseninde döndürme (Rotation) matrisi oluşturur."""
    return glm.rotate(glm.mat4(1.0), glm.radians(angle_deg), glm.vec3(0.0, 1.0, 0.0))

def rotate_x(angle_deg):
    """PyGLM kullanarak X ekseninde döndürme (Rotation) matrisi oluşturur."""
    return glm.rotate(glm.mat4(1.0), glm.radians(angle_deg), glm.vec3(1.0, 0.0, 0.0))

# Uniform yardımcıları (PyGLM Uyumlu)
def set_mat4(program, name, mat):
    """PyGLM matrisini GPU'daki shader uniform değişkenine gönderir."""
    location = glGetUniformLocation(program, name)
    glUniformMatrix4fv(location, 1, GL_FALSE, glm.value_ptr(mat))

def set_vec3(program, name, x, y, z):
    """3'lü float koordinatlarını shader uniform vec3 değişkenine gönderir."""
    location = glGetUniformLocation(program, name)
    glUniform3f(location, x, y, z)

def set_float(program, name, val):
    """Float değerini shader uniform float değişkenine gönderir."""
    location = glGetUniformLocation(program, name)
    glUniform1f(location, val)


def main():
    pygame.init()
    display = (800, 600)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Küçük Şehir Meydanı")

    pygame.mouse.set_visible(False)
    pygame.event.set_grab(True)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    shader = load_shaders("shaders/basic.vert", "shaders/basic.frag")
    glUseProgram(shader)

    # Doku birimi 0'ı (GL_TEXTURE0) shader'daki texture1 değişkenine bağlıyoruz
    glUniform1i(glGetUniformLocation(shader, "texture1"), 0)

    plane_vao, plane_count = create_object(mesh_data.get_plane_data())
    tex_ground = load_texture("textures/zemin.jpg", fallback_color=(100, 150, 100))
    # --- OBJ Modellerini Yükleme ---
    lamp_vao, lamp_count = create_object(load_obj("models/street_lamp.obj"))
    tex_street_lamp = load_texture("textures/street_lamp.jpg", fallback_color=(50, 50, 50))
    

    import os
    try:
        house_mesh = ModelMesh(load_house_model())  # Ev modelini yükle 
        cat_mesh = ModelMesh(load_cat_model())    # Kedi modelini yükle
        fountain_mesh = ModelMesh(load_fountain_model())  # Çeşme modelini yükle
        models_loaded = True
    except Exception as e:
        print("HATA: Ev/Kedi/Çeşme modelleri yüklenemedi:", e)
        models_loaded = False

    camera = Camera(position=glm.vec3(0.0, 1.5, 8.0)) # Kamera başlangıç konumu
    proj_mat = perspective(45.0, display[0] / display[1], 0.1, 100.0) # Perspektif projeksiyon matrisi
    set_mat4(shader, "projection", proj_mat) # Projeksiyon matrisini shader'a gönder

    light_dir = glm.vec3(-0.2, -1.0, -0.3)
    light_color = glm.vec3(0.85, 0.85, 0.85) # Güneş ışığı rengini hafifçe kısarak aşırı parlamayı ve beyazlaşmayı engelledik
    
    rotate_cat = False  # Kedi başlangıçta dönmüyor
    cat_angle = 0.0  # Kedi başlangıç açısı
    spotlight_on = True  # Sokak lambası başlangıçta açık
    wireframe_mode = False  # Tel kafes modu başlangıçta kapalı
    clock = pygame.time.Clock()  # Saat
    running = True  # Döngü başlangıçta açık

    while running:
        delta_time = clock.tick(60) / 1000.0  # 60 fps
        glClearColor(0.5, 0.7, 0.9, 1.0)  # Gökyüzü rengi
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)  # Ekranı temizle

        keys = pygame.key.get_pressed()  # Tuşlara basıldı mı kontrol et
        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False  # Pencereyi kapat
            if event.type == pygame.KEYDOWN:  # Tuşa basıldıysa
                if event.key == pygame.K_ESCAPE: running = False  # Esc tuşuyla kapat
                if event.key == pygame.K_r: rotate_cat = not rotate_cat  # Kedi dönsün mü?
                if event.key == pygame.K_l: spotlight_on = not spotlight_on  # Sokak lambası yansın mı?
                if event.key == pygame.K_1: camera.movement_speed = 2.0  # Yavaş hız
                if event.key == pygame.K_2: camera.movement_speed = 5.0  # Orta hız
                if event.key == pygame.K_3: camera.movement_speed = 10.0  # Hızlı hız
                if event.key == pygame.K_t:
                    wireframe_mode = not wireframe_mode  # Tel kafes modu
                    glPolygonMode(GL_FRONT_AND_BACK, GL_LINE if wireframe_mode else GL_FILL)
            if event.type == pygame.MOUSEMOTION:  # Fare hareketi
                xrel, yrel = event.rel
                camera.process_mouse_movement(float(xrel), float(-yrel))

        camera.process_keyboard(keys, delta_time)  # Fare hareketi
        
        # Işık Kontrolleri
        if keys[pygame.K_LEFT]:  light_dir[0] -= 0.05  # Sola git
        if keys[pygame.K_RIGHT]: light_dir[0] += 0.05  # Sağa git
        if keys[pygame.K_UP]:    light_dir[2] -= 0.05  # Yukarı git
        if keys[pygame.K_DOWN]:  light_dir[2] += 0.05  # Aşağı git
        if keys[pygame.K_PAGEUP]:   light_dir[1] = min(light_dir[1] + 0.05, -0.1) # Güneşi yükselt
        if keys[pygame.K_PAGEDOWN]: light_dir[1] = max(light_dir[1] - 0.05, -1.0) # Güneşi alçalt

        # Kedi R ile dönecek 
        if rotate_cat: cat_angle += 60.0 * delta_time  # Kedi açısını artır

        # Etkileşim durumunu başlıkta göster
        pygame.display.set_caption(f"Kucuk Sehir Meydani | Kamera Hizi (1/2/3): {camera.movement_speed} | Lamba (L): {'ACIK' if spotlight_on else 'KAPALI'} | Kedi (R): {'DONUYOR' if rotate_cat else 'SABIT'}")

        set_vec3(shader, "lightDir", light_dir.x, light_dir.y, light_dir.z)  # Işık yönünü shader'a gönder
        set_vec3(shader, "lightColor", light_color.x, light_color.y, light_color.z) # Işık rengini shader'a gönder
        set_float(shader, "ambientStrength", 0.22) # Ortam ışığı miktarını ayarla
        
        # SPOTLIGHT AYARLARI (Sokak Lambası)
        # Lambayı (-4, -2) konumuna koyacağız, boyu yaklaşık 2.75 birim olacak.
        spot_pos = glm.vec3(-4.0, 2.75, -2.0) # Sokak lambası konumunu shader'a gönder
        spot_dir = glm.vec3(0.0, -1.0, 0.0)  
        set_vec3(shader, "spotPos", spot_pos.x, spot_pos.y, spot_pos.z) # Sokak lambası konumunu shader'a gönder
        set_vec3(shader, "spotDir", spot_dir.x, spot_dir.y, spot_dir.z) # Sokak lambası yönünü shader'a gönder
        set_float(shader, "cutOff", math.cos(math.radians(25.5))) # Sokak lambası kesme açısını shader'a gönder
        set_float(shader, "outerCutOff", math.cos(math.radians(40.5))) # Sokak lambası dış kesme açısını shader'a gönder
        set_float(shader, "spotIntensity", 1.0 if spotlight_on else 0.0) # Sokak lambası parlaklığını shader'a gönder

        set_mat4(shader, "view", camera.get_view_matrix()) # Kameranın bakış açısını shader'a gönder
        set_vec3(shader, "viewPos", camera.position.x, camera.position.y, camera.position.z) # Kameranın konumunu shader'a gönder
        set_vec3(shader, "materialColor", 1.0, 1.0, 1.0) # Her karede diğer objelerin rengini beyaza sıfırla

        # --- A. ZEMİN (Mat) ---
        glBindTexture(GL_TEXTURE_2D, tex_ground) # Zeminin dokusunu shader'a gönder
        set_float(shader, "specularIntensity", 0.1) # Zeminin parlaklığını shader'a gönder
        set_float(shader, "shininess", 8.0) # Zeminin parlaklık katsayısını shader'a gönder
        set_mat4(shader, "model", glm.mat4(1.0)) # Model matrisini shader'a gönder
        glBindVertexArray(plane_vao) # Zemin VAO'yu bağla
        glDrawArrays(GL_TRIANGLES, 0, plane_count) # Zemin çiz

        # --- B. YENİ 3D ÇEŞME MODELİ (OBJ) ---
        if models_loaded:
            set_float(shader, "specularIntensity", 0.6) # Çeşmenin parlaklığını shader'a gönder
            set_float(shader, "shininess", 64.0) # Çeşmenin parlaklık katsayısını shader'a gönder
            # Çeşmeyi sabit ve dik bir şekilde sahnede çizer
            m_fountain = translate(0.0, 0.0, 0.0) @ scale(1.5, 1.5, 1.5)
            fountain_mesh.draw(shader, m_fountain)

        # --- C. YENİ OBJ MODELLERİ (Bonus: OBJ Yükleme) ---
        
        # 1. Sokak Lambası (OBJ)
        glBindTexture(GL_TEXTURE_2D, tex_street_lamp)
        set_float(shader, "specularIntensity", 0.5) # Sokak lambasının parlaklığını shader'a gönder
        set_float(shader, "shininess", 32.0) # Sokak lambasının parlaklık katsayısını shader'a gönder
        m_lamp_obj = translate(-4.0, 0.0, -2.0) @ scale(0.18, 0.18, 0.18) 
        set_mat4(shader, "model", m_lamp_obj)
        glBindVertexArray(lamp_vao)
        glDrawArrays(GL_TRIANGLES, 0, lamp_count)

        # --- D. 4 EV (house.obj) ---
        if models_loaded:
            set_float(shader, "specularIntensity", 0.0)  # Evler ve kiremitler tamamen mat olduğu için parlamayı sıfırlıyoruz 
            set_float(shader, "shininess", 1.0)          # Speküler yansıma tamamen kapatıldı

            # Orijinal konumlar çeşmeye (0, 0) göre Z ekseninde +3.0 ötelendi
            evler = [
                # Sol Taraf (Doğuya/Çeşmeye bakıyorlar)
                ((-4.0, 0.0, -6.0), -60),
                ((-7.0, 0.0, 0.0), 0),
                ((-4.0, 0.0, 6.0), 60),
                # Sağ Taraf (Batıya/Çeşmeye bakıyorlar)
                ((4.0, 0.0, -6.0), -120),
                ((7.0, 0.0, 0.0), 180),
                ((4.0, 0.0, 6.0), 120)
            ]

            for ((bx, by, bz), aci) in evler:
                m_house = translate(bx, by, bz) @ rotate_y(aci) @ scale(0.21, 0.21, 0.21)
                house_mesh.draw(shader, m_house) # Evlerin modelini çiz
        else:
            pass # Model yüklenemediyse boş geç

        # --- E. KEDİ (3D Model) ---
        if models_loaded:
            set_float(shader, "specularIntensity", 0.2) # Kedinin parlaklığını shader'a gönder
            set_float(shader, "shininess", 16.0) # Kedinin parlaklık katsayısını shader'a gönder
            # R tuşuna basıldığında kedinin dönme animasyonu çalışır
            m_cat = translate(3.0, 0.0, 2.0) @ rotate_y(45.0 + cat_angle) @ scale(0.015, 0.015, 0.015)
            cat_mesh.draw(shader, m_cat) # Kedinin modelini çiz

        pygame.display.flip() # Ekranı güncelle

    pygame.quit() # Pygame'i kapat

if __name__ == '__main__':
    main()
