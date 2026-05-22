# Küçük Şehir Meydanı (3B OpenGL Projesi)

![Küçük Şehir Meydanı Proje Ekran Görüntüsü](screenshot.png)

Bu proje, Python ve PyOpenGL kullanılarak geliştirilmiş, etkileşimli bir 3 boyutlu grafik sahnesidir. Projede yönlü ışık (Directional Light), objeler üzerinde doku kaplama (Texture Mapping), kamera hareketleri (View Matrix) ve temel matris işlemleri uygulanmıştır.

## Özellikler
* **Kamera Sistemi:** Fare (Mouse) ile etrafa serbestçe bakabilir, W, A, S, D tuşları ile 3B sahne içerisinde FPS oyunu gibi gezinebilirsiniz (LearnOpenGL standardı).
* **Yönlü Işık (Directional Light):** Klavye ok tuşları ile sahnedeki ışığın geliş yönünü (Güneş simülasyonu) değiştirebilirsiniz.
* **Phong Yansıma Modeli:** Obje yüzeylerindeki ortam ışığı (ambient), dağılım (diffuse) ve parlama (specular) hesaplanmaktadır.
* **Animasyon:** 'R' tuşuna basılarak meydandaki çeşmenin tepesindeki dekor kendi etrafında döndürülebilir.
* **Doku (Texture):** Pillow kütüphanesi yardımıyla resim dosyaları yüzeylere giydirilmiştir. (Resim bulunamazsa güvenli bir şekilde yedek renkler oluşturulur).
* **Matematik Modeli:** LearnOpenGL standartlarına uygun olarak tüm dönüşüm işlemleri, kameralar ve perspektif hesaplamaları **PyGLM** kütüphanesi ile yapılmıştır.

## Gereksinimler ve Kurulum

Projeyi çalıştırmadan önce sisteminizde Python'ın yüklü olduğundan emin olun. Gerekli kütüphaneleri indirmek için terminal veya komut satırını (cmd/powershell) projenin bulunduğu klasörde açıp aşağıdaki komutu çalıştırın:

```bash
pip install PyOpenGL PyOpenGL_accelerate pygame-ce numpy Pillow PyGLM
```

## Nasıl Çalıştırılır?

Gerekli kurulumları yaptıktan sonra, terminal ekranında (proje dizini altındayken) aşağıdaki komutu yazarak ana programı başlatabilirsiniz:

```bash
python main.py
```

## Kontroller (Etkileşimler)

Projede en az **üç farklı kullanıcı etkileşimi** (ve fazlası!) aktif olarak desteklenmektedir. Penceremizin başlık çubuğundan (Caption) tüm bu durumlar hakkında anlık geri bildirim alabilirsiniz:

* **[Fare]** - Etrafa bakma (Mouse Look)
* **[W] / [S] / [A] / [D]** - Kamerayı hareket ettirme
* **[1] / [2] / [3]** - Kamera hareket hızını kademeli değiştirme (1: Yavaş, 2: Normal, 3: Hızlı)
* **[L]** - Sokak lambasının (Spotlight) ışığını açma / kapatma
* **[R]** - Kedinin kendi etrafında dönme animasyonunu Başlat / Durdur
* **[T]** - Tel Kafes (Wireframe) görünümünü Aç / Kapat
* **[ESC]** - Programdan çıkış yap (Fare pencereye kilitli olduğu için)
* **[Yukarı / Aşağı / Sağ / Sol Ok Tuşları]** - Güneş ışığının yönünü gerçek zamanlı değiştirme

## Proje Klasör Yapısı

* `main.py` : Projenin ana döngüsünü ve pencereyi barındırır. Projeyi buradan başlatırsınız.
* `camera.py` : Klavye girişlerine göre görüntü (View) matrisini günceller.
* `mesh_data.py` : Küp, düzlem ve piramit nesnelerinin köşe (vertex), normal ve UV verilerini tutar.
* `shader.py` : Ekran kartı kodlarını derleyip hazırlayan yardımcı sınıftır.
* `texture_loader.py` : Resim dosyalarını okuyarak GPU'ya gönderir ve doku oluşturur.
* `shaders/basic.vert` : Ekran kartındaki Vertex (Nokta) işlemlerini yapan kod.
* `shaders/basic.frag` : Ekran kartındaki Piksel (Işık ve Renk) işlemlerini yapan kod.
