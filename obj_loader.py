# ==============================================================================
#                      3D MODEL YÜKLEYİCİ MODÜLÜ (OBJ & MTL LOADER)
# ==============================================================================
# Bu modül, Blender vb. 3D editörlerden ihraç edilen .obj (Mesh Geometrisi)
# ve .mtl (Malzeme/Materyal) dosyalarını okuyarak OpenGL ortamına aktarır.
#
# ÇALIŞMA PRENSİBİ:
# ------------------------------------------------------------------------------
# * Model dosyalarından Köşeler (Vertex - v), Dokular (UV - vt), Normaller (vn)
#   ve Yüzey tanımları (Face - f) satır satır okunur.
# * non-triangle (dörtgen veya çokgen) yüzeyler otomatik olarak üçgene çevrilir (Triangulation).
# * Modeller otomatik olarak merkeze hizalanır ve Y=0 seviyesine oturtulur (Grounding).
# * Çoklu materyal yapısına sahip modeller (ev, kedi, çeşme) parçalanarak, her
#   parçanın kendine ait renk (Kd) ve doku dosyasıyla (map_Kd) eşleşmesi sağlanır.
# ==============================================================================

import numpy as np
import os

def load_obj(filename):
    """
    Tek dokulu ve tek parçalı basit 3D modelleri (.obj) yüklemek için kullanılır.
    (Örn: Sokak lambası)
    """
    vertices = []   # Köşe koordinatları (X, Y, Z)
    normals = []    # Yüzey normalleri (NX, NY, NZ) - Işıklandırma için
    texcoords = []  # Doku koordinatları (U, V) - Kaplama/Texture için
    faces = []      # Yüzey tanımları (Üçgen oluşturmak için köşe indeksleri)

    # 1. OBJ dosyasını satır satır oku
    with open(filename, 'r') as f:#
        for line in f:
            # Köşe pozisyonu okuma
            if line.startswith('v '):
                vertices.append(list(map(float, line.split()[1:4]))) # 1. eleman x, 2. eleman y, 3. eleman z
            # Yüzey normali okuma
            elif line.startswith('vn '):
                normals.append(list(map(float, line.split()[1:4]))) # 1. ve 2. eleman x, 3. eleman y, 4. eleman z
            # Doku (UV) koordinatı okuma
            elif line.startswith('vt '):
                texcoords.append(list(map(float, line.split()[1:3]))) # 1. eleman u, 2. eleman v
            # Yüzey (Face) indeksi okuma
            elif line.startswith('f '):
                face = []
                for v in line.split()[1:]:
                    w = v.split('/')
                    v_idx = int(w[0]) - 1  # 1-tabanlı indeksleri 0-tabanlı yapıyoruz
                    t_idx = int(w[1]) - 1 if len(w) > 1 and w[1] != '' else -1
                    n_idx = int(w[2]) - 1 if len(w) > 2 and w[2] != '' else -1
                    face.append((v_idx, t_idx, n_idx))
                # Çokgen yüzeyleri üçgenlere bölüyoruz (Triangulation)
                for i in range(1, len(face) - 1):
                    faces.append([face[0], face[i], face[i+1]])

    # 2. Otomatik Merkeze Alma ve Yere Oturtma (Auto-Centering & Grounding)
    verts_np = np.array(vertices)
    if len(verts_np) > 0:
        min_v = np.min(verts_np, axis=0)
        max_v = np.max(verts_np, axis=0)
        center = (min_v + max_v) / 2.0
        
        # X ve Z ekseninde modeli 0'a ortala, Y ekseninde ise en alt noktayı 0 yap (Yere basmasını sağla)
        for i in range(len(vertices)):
            vertices[i][0] -= center[0] # X merkezleme
            vertices[i][1] -= min_v[1]  # Y tabana çekme (Min Y artık 0.0)
            vertices[i][2] -= center[2] # Z merkezleme

    # 3. Verileri OpenGL formatına dönüştür (Interleaved Array: V-N-T)
    data = []
    for face in faces:
        for v_idx, t_idx, n_idx in face:
            # Köşe Pozisyonu
            data.extend(vertices[v_idx])
            # Normal Vektörü (Işık için) - Yoksa varsayılan yukarı bakan normal ekle
            if n_idx != -1:
                data.extend(normals[n_idx])
            else:
                data.extend([0.0, 1.0, 0.0])
            # Doku Koordinatı (Texture için) - Yoksa varsayılan 0,0 ekle
            if t_idx != -1:
                data.extend(texcoords[t_idx])
            else:
                data.extend([0.0, 0.0])

    return np.array(data, dtype=np.float32)

def load_obj_with_materials(filename):
    """
    Çoklu malzeme (Multi-Material) desteğine sahip karmaşık modelleri yükler.
    Modelin .mtl dosyasındaki renk ve doku eşleşmelerini çözümleyerek parçalı bir yapı döner.
    """
    vertices = []
    normals = []
    texcoords = []
    materials = {}  # Malzemelerin renk ve kaplama dosyası eşleşmeleri
    
    # 1. MTL Dosya Adını Çözümle (mtllib araması)
    mtllib = None
    with open(filename, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            if line.startswith('mtllib '):
                mtllib = line.strip().split()[1]
                break
                
    # 2. MTL Dosyasını Oku ve Malzeme Tanımlarını Parse Et
    if mtllib:
        mtl_path = os.path.join(os.path.dirname(filename), mtllib)
        if os.path.exists(mtl_path):
            with open(mtl_path, 'r', encoding='utf-8', errors='ignore') as f:
                c_mat = None
                for line in f:
                    parts = line.strip().split()
                    if not parts: continue
                    # Yeni malzeme başlangıcı
                    if parts[0] == 'newmtl':
                        c_mat = parts[1]
                        materials[c_mat] = {'Kd': (1.0, 1.0, 1.0), 'map_Kd': None}
                    # Malzemenin difüz yansıma rengi (RGB)
                    elif parts[0] == 'Kd' and c_mat:
                        materials[c_mat]['Kd'] = tuple(map(float, parts[1:4]))
                    # Malzemenin doku resmi (.jpg/.png) dosya adı
                    elif parts[0] == 'map_Kd' and c_mat:
                        materials[c_mat]['map_Kd'] = parts[1]

    # 3. Yüzeyleri Malzemelerine Göre Grupla (usemtl)
    faces_by_mat = {}
    default_mat = 'default'
    faces_by_mat[default_mat] = []
    current_mat = default_mat
    
    # Kedi modeli ters durduğu için kediye özel eksen dönüşümü (Y-Z swap) kontrolü
    is_cat = "cat.obj" in filename.lower()
    
    # 4. OBJ Dosyasındaki Köşe, Normal, Doku ve Yüzeyleri Oku
    with open(filename, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            parts = line.split()
            if not parts: continue
            # Köşe okuma
            if parts[0] == 'v':
                if is_cat:
                    # Kedi modelinin dik durması için eksenleri dönüştürüyoruz
                    x, y, z = float(parts[1]), float(parts[2]), float(parts[3])
                    vertices.append([x, z, -y])
                else:
                    vertices.append(list(map(float, parts[1:4])))
            # Yüzey Normali okuma
            elif parts[0] == 'vn':
                if is_cat:
                    nx, ny, nz = float(parts[1]), float(parts[2]), float(parts[3])
                    normals.append([nx, nz, -ny])
                else:
                    normals.append(list(map(float, parts[1:4])))
            # Doku Koordinatı okuma
            elif parts[0] == 'vt':
                texcoords.append(list(map(float, parts[1:3])))
            # Aktif Malzeme Değişimi
            elif parts[0] == 'usemtl':
                current_mat = line.split(' ', 1)[1].strip()
                if current_mat not in faces_by_mat:
                    faces_by_mat[current_mat] = []
            # Yüzey tanımlama
            elif parts[0] == 'f':
                face = []
                for v in parts[1:]:
                    w = v.split('/')
                    v_idx = int(w[0]) - 1
                    t_idx = int(w[1]) - 1 if len(w) > 1 and w[1] != '' else -1
                    n_idx = int(w[2]) - 1 if len(w) > 2 and w[2] != '' else -1
                    face.append((v_idx, t_idx, n_idx))
                # Çokgenleri üçgenlere bölüyoruz
                for i in range(1, len(face) - 1):
                    faces_by_mat[current_mat].append([face[0], face[i], face[i+1]])

    # 5. Otomatik Hizalama ve Yere Oturtma (Auto-Centering & Grounding)
    verts_np = np.array(vertices)
    if len(verts_np) > 0:
        min_v = np.min(verts_np, axis=0)
        max_v = np.max(verts_np, axis=0)
        center = (min_v + max_v) / 2.0
        for i in range(len(vertices)):
            vertices[i][0] -= center[0]
            vertices[i][1] -= min_v[1]
            vertices[i][2] -= center[2]

    # 6. Her Malzeme Grubunu Ayrı Birer Çizilebilir Nesne Parçası Olarak Paketle
    result = []
    for mat_name, faces in faces_by_mat.items():
        if not faces: continue
        data = []
        for face in faces:
            for v_idx, t_idx, n_idx in face:
                data.extend(vertices[v_idx])
                if n_idx != -1: data.extend(normals[n_idx])
                else: data.extend([0.0, 1.0, 0.0])
                if t_idx != -1: data.extend(texcoords[t_idx])
                else: data.extend([0.0, 0.0])
        
        mat_info = materials.get(mat_name, {'Kd': (1.0, 1.0, 1.0), 'map_Kd': None})
        kd_color = mat_info['Kd']
        
        # Eğer parçanın kendi doku resmi varsa, rengin koyulaşmaması için malzeme rengini beyaz yapıyoruz
        # Çatı parçaları (kiremitler vb.) için aşırı beyazlığı kırıp zengin bir kiremit kızılı rengi veriyoruz
        is_roof = any(roof_id in mat_name for roof_id in ['phong7SG', 'phong25SG', 'phong26SG', 'phong28SG', 'phong29SG'])
        if is_roof:
            kd_color = (0.85, 0.45, 0.35) # Canlı kiremit kızılı/kiremit tonu
        elif mat_info['map_Kd'] is not None:
            kd_color = (1.0, 1.0, 1.0)
            
        result.append({
            'name': mat_name,
            'vertices': np.array(data, dtype=np.float32),
            'Kd': kd_color,
            'map_Kd': mat_info['map_Kd']
        })
    return result

# ----------------- HIZLI MODEL YÜKLEME WRAPPERLARI -----------------

def load_house_model():
    """Meydandaki ev modelini (.obj) yükler."""
    return load_obj_with_materials("models/house.obj")

def load_cat_model():
    """Meydandaki kedi modelini (.obj) yükler."""
    return load_obj_with_materials("models/cat.obj")

def load_fountain_model():
    """Meydandaki 3D mermer çeşme modelini (.obj) yükler."""
    return load_obj_with_materials("models/fountain.obj")
