# ==============================================================================
#                      SAHNE GEOMETRİSİ VE KOORDİNAT VERİSİ (MESH DATA)
# ==============================================================================
# Bu modül, sahnedeki statik geometrik şekillerin köşe verilerini barındırır.
# Çok parçalı binalar ve modeller artık gerçekçi OBJ formatından yüklendiği için,
# bu dosya sadece zemin düzlemi (büyük çimenlik meydan) için veri üretir.
#
# VERİ YAPISI (Vertex Format):
# ------------------------------------------------------------------------------
# Her bir köşe (Vertex) için ardışık 8 adet ondalıklı sayı (float) saklanır:
# * [0, 1, 2] : Pozisyon Bilgisi (X, Y, Z Koordinatları)
# * [3, 4, 5] : Yüzey Normali (NX, NY, NZ Yönü) - Güneş ve lamba ışığının çarpma hesabı için.
# * [6, 7]    : Doku Koordinatı (U, V) - Resim dokusunun hangi pikselinin nereye geleceği için.
# ==============================================================================

import numpy as np

def get_plane_data():
    """
    Sahnenin çimenlik zeminini oluşturmak için devasa bir yatay düzlem verisi döner.
    Düzlem y=0 seviyesinde bulunur ve yüzeyi gökyüzüne bakmaktadır (Normal Y=+1).
    """
    # X, Y, Z (Pozisyon) | NX, NY, NZ (Normal Vektörü) | U, V (Doku Eşleme Oranı)
    # Doku oranını (10.0, 10.0) yaparak çimen resminin zemin üzerinde 10'ar kez
    # tekrarlanmasını ve piksellenme yerine sık ve kaliteli durmasını sağlıyoruz.
    data = [
        -10.0, 0.0, -10.0,   0.0, 1.0, 0.0,   0.0, 10.0,
         10.0, 0.0, -10.0,   0.0, 1.0, 0.0,  10.0, 10.0,
         10.0, 0.0,  10.0,   0.0, 1.0, 0.0,  10.0, 0.0,
         10.0, 0.0,  10.0,   0.0, 1.0, 0.0,  10.0, 0.0,
        -10.0, 0.0,  10.0,   0.0, 1.0, 0.0,   0.0, 0.0,
        -10.0, 0.0, -10.0,   0.0, 1.0, 0.0,   0.0, 10.0,
    ]
    return np.array(data, dtype=np.float32) #Zeminin köşe verilerini döndürür.
