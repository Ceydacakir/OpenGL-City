# ==============================================================================
#                      GPU SHADER DERLEYİCİ MODÜLÜ (SHADER LOADER)
# ==============================================================================
# Bu modül, grafik kartı (GPU) üzerinde çalışacak olan gölgelendirici (Shader)
# programlarını (.vert ve .frag dosyalarını) yükler, derler ve birbirine bağlar.
#
# ÇALIŞMA PRENSİBİ:
# ------------------------------------------------------------------------------
# * Vertex Shader: Nesne köşelerinin 3D konumlarını alıp ekran koordinatlarına
#   dönüştürür (basic.vert).
# * Fragment Shader: Ekrana çizilecek olan piksellerin nihai renklerini ışık,
#   doku ve gölge hesaplamalarıyla belirler (basic.frag).
# * PyOpenGL program bağlama: Bu iki derlenmiş gölgelendiriciyi bir araya getirerek
#   çizimde kullanılacak "Shader Program" nesnesini oluşturur.
# ==============================================================================

from OpenGL.GL import *
from OpenGL.GL.shaders import compileProgram, compileShader

def load_shaders(vertex_path, fragment_path):
    """
    Belirtilen Vertex ve Fragment shader kaynak dosyalarını okur,
    GPU üzerinde derler, birleştirir ve kullanıma hazır program ID'sini döner.
    """
    # 1. Gölgelendirici dosyalarının içeriklerini düz metin (string) olarak okuyoruz
    with open(vertex_path, 'r', encoding='utf-8') as f:
        vertex_src = f.read()
    with open(fragment_path, 'r', encoding='utf-8') as f:
        fragment_src = f.read()

    # 2. Kodları GPU üzerinde derliyoruz
    try:
        # compileProgram fonksiyonu derlenen shaderları tek bir yürütülebilir
        # GPU programında (Pipeline) birleştirir (Link).
        shader_program = compileProgram(
            compileShader(vertex_src, GL_VERTEX_SHADER),   # Vertex Shader derleme
            compileShader(fragment_src, GL_FRAGMENT_SHADER) # Fragment Shader derleme
        )
        return shader_program
    except Exception as e:
        # Derleme veya Link esnasında hata çıkarsa hata konsola yazdırılır
        print("Shader Derleme Hatası! Lütfen GLSL kodunu kontrol et.")
        print(e)
        return None
