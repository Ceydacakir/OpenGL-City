#version 330 core

in vec3 FragPos;
in vec3 Normal;
in vec2 TexCoord;

out vec4 FragColor;

// Python'dan gönderilecek Işık, Kamera ve Doku değişkenleri
uniform vec3 lightDir;       
uniform vec3 viewPos;        
uniform sampler2D texture1;  
uniform vec3 materialColor = vec3(1.0); // Malzeme rengi (Kd)

// Işık ayarları
uniform vec3 lightColor;     
uniform float ambientStrength;

// Materyal Özellikleri
uniform float specularIntensity; 
uniform float shininess;         

// Spotlight (Sokak Lambası)
uniform vec3 spotPos;        
uniform vec3 spotDir;        
uniform float cutOff;        
uniform float outerCutOff;   
uniform float spotIntensity = 1.0; // Açma / Kapatma için şiddet çarpanı

void main()
{
    vec3 norm = normalize(Normal);
    vec3 viewDir = normalize(viewPos - FragPos);  //Kamera yönünü hesaplar.  

    // 1. AMBIENT (Ortam Işığı)
    vec3 ambient = ambientStrength * lightColor; //Ortam ışığını hesaplar.
  	
    // 2. SUN LIGHT (Directional) 
    vec3 lightDirNormalized = normalize(-lightDir);    //Güneş ışığının yönünü hesaplar. 
    // Diffuse
    float diff = max(dot(norm, lightDirNormalized), 0.0); //Güneş ışığının diffuse ışığını hesaplar. 
    vec3 diffuse = diff * lightColor; //Güneş ışığının diffuse rengini hesaplar. 
    // Specular
    vec3 reflectDir = reflect(-lightDirNormalized, norm); //Güneş ışığının yansıma açısını hesaplar. 
    float spec = pow(max(dot(viewDir, reflectDir), 0.0), shininess);
    vec3 specular = specularIntensity * spec * lightColor;  

    // 3. SPOTLIGHT (Sokak Lambası)
    vec3 lightDirSpot = normalize(spotPos - FragPos);  //Sokak lambasının ışık yönünü hesaplar.
    float theta = dot(lightDirSpot, normalize(-spotDir)); //Sokak lambasının açısını hesaplar.
    float epsilon = cutOff - outerCutOff; //Sokak lambasının iç ve dış açılarının farkını hesaplar.
    float intensity = clamp((theta - outerCutOff) / epsilon, 0.0, 1.0); //Sokak lambasının yoğunluğunu hesaplar.
    
    // Spot Diffuse
    float diffSpot = max(dot(norm, lightDirSpot), 0.0); //Sokak lambasının diffuse ışığını hesaplar.
    vec3 diffuseSpot = diffSpot * vec3(1.0, 0.9, 0.7) * intensity * spotIntensity;
    
    // Spot Specular (Bonus: Lambanın camda parlaması için)
    vec3 reflectDirSpot = reflect(-lightDirSpot, norm); //Sokak lambasının yansıma açısını hesaplar.
    float specSpot = pow(max(dot(viewDir, reflectDirSpot), 0.0), shininess); //Sokak lambasının specular ışığını hesaplar.
    vec3 specularSpot = specularIntensity * specSpot * vec3(1.0, 0.9, 0.7) * intensity * spotIntensity;

    // Dokudan pikselin asıl rengini oku ve malzeme rengi ile çarp
    vec4 texColor = texture(texture1, TexCoord) * vec4(materialColor, 1.0);  
    
    // Tüm ışık bileşenlerini topla ve doku rengi ile çarp
    vec3 result = (ambient + diffuse + specular + diffuseSpot + specularSpot) * vec3(texColor);
    
    FragColor = vec4(result, texColor.a);           
}
