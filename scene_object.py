# ==============================================================================
#                      NESNE VE GEOMETRİ YÖNETİM MODÜLÜ (SCENE OBJECT)
# ==============================================================================
# Bu modül, sahnedeki nesnelerin OpenGL VBO/VAO buffer işlemlerini, 3D çizim
# çağrılarını ve çoklu malzeme (multi-material) doku eşleştirmelerini koordine eder.
#
# ÇALIŞMA PRENSİBİ:
# ------------------------------------------------------------------------------
# * create_object: Ham köşe verilerini alır, GPU üzerinde VBO ve VAO oluşturur.
# * ModelMesh: Çoklu malzemeye sahip (farklı renk ve doku kaplaması içeren) 3D 
#   modelleri parçalı VAO'lar ve doku ID'leri halinde bellekte tutar ve çizer.
# ==============================================================================

import os
import ctypes
import numpy as np
from OpenGL.GL import *
import glm
from texture_loader import load_texture

# Shader Uniform yardımcıları (PyGLM Uyumlu)
def set_mat4(program, name, mat): # Matris değişkenlerini shader'a gönderir
    """PyGLM matrisini GPU'daki shader uniform değişkenine gönderir."""
    location = glGetUniformLocation(program, name) # Shader'daki değişkenin yerini bul
    glUniformMatrix4fv(location, 1, GL_FALSE, glm.value_ptr(mat)) # Matrisin değerini güncelle

def set_vec3(program, name, x, y, z): # Vektör değişkenlerini shader'a gönderir
    """3'lü float koordinatlarını shader uniform vec3 değişkenine gönderir."""
    location = glGetUniformLocation(program, name) # Shader'daki değişkenin yerini bul
    glUniform3f(location, x, y, z) # Değişkenin değerini güncelle

def create_object(vertices): # 
    """
    Ham vertex verilerini alarak GPU üzerinde VAO (Vertex Array Object) 
    ve VBO (Vertex Buffer Object) yapılarını oluşturur.
    """
    VAO = glGenVertexArrays(1) # Vertex array objesi oluştur
    VBO = glGenBuffers(1) # Vertex buffer objesi oluştur

    glBindVertexArray(VAO) # Vertex array objesini bağla
    glBindBuffer(GL_ARRAY_BUFFER, VBO) # Vertex buffer objesini bağla
    glBufferData(GL_ARRAY_BUFFER, vertices.nbytes, vertices, GL_STATIC_DRAW) # Vertex buffer objesine verileri kopyala

    # 1. Pozisyon Bilgisi (layout location = 0)
    glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 8 * 4, ctypes.c_void_p(0)) # Pozisyon bilgilerini bağla
    glEnableVertexAttribArray(0)
    
    # 2. Normal Vektörü (layout location = 1) - Işıklandırma için
    glVertexAttribPointer(1, 3, GL_FLOAT, GL_FALSE, 8 * 4, ctypes.c_void_p(12))
    glEnableVertexAttribArray(1)
    
    # 3. Doku (UV) Koordinatı (layout location = 2) - Kaplama için
    glVertexAttribPointer(2, 2, GL_FLOAT, GL_FALSE, 8 * 4, ctypes.c_void_p(24))
    glEnableVertexAttribArray(2)

    glBindBuffer(GL_ARRAY_BUFFER, 0)
    glBindVertexArray(0)
    return VAO, len(vertices) // 8

class ModelMesh:
    """
    Çoklu malzeme (Multi-Material) ve doku desteği sağlayan genel 3D Nesne Çizim Sınıfı.
    """
    def __init__(self, data_list, default_texture=None):
        self.parts = []
        for part in data_list:
            vao, count = create_object(part['vertices'])
            tex = None  # Dokuyu başlangıçta None olarak ayarla
            if part['map_Kd']:
                tex_path = os.path.join("models", part['map_Kd'])
                if os.path.exists(tex_path):
                    tex = load_texture(tex_path)    # Doku dosyasını yükle
            if not tex and default_texture:
                if os.path.exists(default_texture):
                    tex = load_texture(default_texture) # Varsayılan dokuyu yükle
            if not tex:
                # Doku bulunamazsa düz renk göstermek için sessizce yapay bir doku yedeği oluşturur
                tex = load_texture("models/dummy_white.jpg", fallback_color=(255, 255, 255), show_warning=False)
            
            self.parts.append({   # Her parça için vertex array objesi (VAO), köşe sayısı, doku ve renk bilgilerini saklar
                'vao': vao,
                'count': count,
                'tex': tex,
                'Kd': part['Kd']
            })

    def draw(self, shader, model_matrix): 
        """Modelin tüm parçalarını sırasıyla dokularını bağlayarak çizer."""
        for part in self.parts:
            glBindTexture(GL_TEXTURE_2D, part['tex'])
            set_vec3(shader, "materialColor", part['Kd'][0], part['Kd'][1], part['Kd'][2])
            set_mat4(shader, "model", model_matrix)
            glBindVertexArray(part['vao'])
            glDrawArrays(GL_TRIANGLES, 0, part['count'])
