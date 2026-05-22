# ==============================================================================
#                      GÖRÜNTÜ/DOKU YÜKLEYİCİ MODÜLÜ (TEXTURE LOADER)
# ==============================================================================
# Bu modül, .jpg/.png vb. formatlardaki resim dosyalarını Pillow kütüphanesi
# yardımıyla okur ve OpenGL ekran kartı hafızasında (GPU) 2B dokuya (Texture) dönüştürür.
#
# ÇALIŞMA PRENSİBİ:
# ------------------------------------------------------------------------------
# * glGenTextures: GPU'da yeni bir boş doku kimliği (ID) oluşturur.
# * glBindTexture: Dokuyu 2D doku hattına bağlar (bind).
# * glTexParameteri: Dokunun ekran kartında nasıl süzüleceğini (min/mag filtre)
#   ve yüzey dışına taştığında nasıl tekrarlanacağını (wrap) yapılandırır.
# * Pillow (PIL): Resmi piksellerine ayırıp dikey olarak aynalar ve ham bayt
#   verisi olarak OpenGL'e (`glTexImage2D`) besler.
# * Fallback Renk: Resim bulunamaz veya yüklenemezse uygulamanın çökmemesi için
#   belirtilen renkten 1x1 piksellik bir yedek doku oluşturarak çalışmayı sürdürür.
# ==============================================================================

from OpenGL.GL import *
from PIL import Image
import os

def load_texture(path, fallback_color=(255, 255, 255), show_warning=True):
    """
    Belirtilen yoldaki resmi yükleyip bir OpenGL dokusuna dönüştürür.
    Resim bulunamazsa yedek (fallback) bir tek renkli doku oluşturur.
    """
    # 1. GPU üzerinde benzersiz bir Doku (Texture) ID'si oluşturuyoruz
    texture = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, texture)
    
    # 2. Dokunun sarma (Wrapping) ayarlarını tekrarlı (Repeat) olarak yapılandırıyoruz
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT) # Yatayda tekrarla
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT) # Dikeyde tekrarla
    
    # 3. Dokunun filtreleme (Filtering) ayarlarını pürüzsüz doğrusal (Linear) yapıyoruz
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR) # Trilinear süzgeç (Mipmap ile yumuşatma)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)               # Yakınlaşınca süzgeç
    
    try:
        # 4. Pillow kütüphanesi ile resmi diskten açıyoruz
        image = Image.open(path)
        
        # OpenGL doku koordinat sistema (0,0 sol alt) ile resim koordinatları (sol üst)
        # çelişmesin diye resmi dikey eksende takla attırıyoruz (Mirror Flip).
        image = image.transpose(Image.FLIP_TOP_BOTTOM)
        
        # Pikselleri RGBA (Kırmızı, Yeşil, Mavi, Alfa/Şeffaflık) ve ham bayt serisine döküyoruz
        img_data = image.convert("RGBA").tobytes()
        width, height = image.width, image.height
        
        # 5. Ham piksel verilerini ekran kartı belleğine (GPU) gönderiyoruz
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)
        glGenerateMipmap(GL_TEXTURE_2D) # Mipmap seviyelerini otomatik oluştur (Uzakta bozulmayı önler)
        print(f"[BAŞARILI] Doku yüklendi: {path}")
        
    except Exception as e:
        # 6. Hata Yönetimi: Resim bulunamazsa yedek tek renkli bir piksel oluştur
        if show_warning:
            print(f"[UYARI] '{path}' bulunamadı! Lütfen internetten gerçek bir resim (jpg/png) indirip bu yola koyun.")
        
        # Yedek rengin Alfa/Şeffaflık kanalı dahil 4 kanallı olup olmadığını kontrol ediyoruz
        if len(fallback_color) == 4:
            img_data = bytes([fallback_color[0], fallback_color[1], fallback_color[2], fallback_color[3]])
        else:
            img_data = bytes([fallback_color[0], fallback_color[1], fallback_color[2], 255])
            
        # 1x1 piksellik küçük bir doku oluşturarak çizimlerin çökmesini engelliyoruz
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, 1, 1, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)
        glGenerateMipmap(GL_TEXTURE_2D)
        
    return texture
