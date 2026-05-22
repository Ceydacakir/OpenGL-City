#version 330 core

// Giriş değişkenleri (mesh_data.py içindeki sıralamaya uygun)
layout (location = 0) in vec3 aPos;
layout (location = 1) in vec3 aNormal;
layout (location = 2) in vec2 aTexCoord;

// Fragment (Piksel) shader'a gönderilecek değişkenler
out vec3 FragPos;
out vec3 Normal;
out vec2 TexCoord;

// CPU'dan (Python kodundan) gönderilen dönüşüm matrisleri
uniform mat4 model;      // Nesnenin konumu, boyutu, açısı
uniform mat4 view;       // Kameranın konumu
uniform mat4 projection; // 3D perspektifi 2D ekrana çeviren matris

void main()
{
    // Noktanın dünyadaki gerçek pozisyonu
    FragPos = vec3(model * vec4(aPos, 1.0));
    
    // Normal vektörünü dünya koordinatına çevirir (Işık hesabında bozulmaması için)
    Normal = mat3(transpose(inverse(model))) * aNormal;  
    
    TexCoord = aTexCoord;
    
    // Noktanın ekrandaki kesin yeri (Tüm matrislerle çarpımı)
    gl_Position = projection * view * vec4(FragPos, 1.0);
}
