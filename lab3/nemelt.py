"""
Лабораторийн ажил № 3 - Кластеринг
K-Means кластеринг ашиглан:
1. Зургийн өнгөний тоог багасгах
2. Зургийн чанарыг сайжруулах (Contrast ихэсгэх)
"""

import numpy as np
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from PIL import Image
import os

# ============================================================================
# 1. ӨНГӨНИЙ ТООГ БАГАСГАХ ФУНКЦ
# ============================================================================

def reduce_colors(image_array, n_colors=16):
    """
    K-Means кластеринг ашиглан зургийн өнгөний тоог багасгах
    
    Parameters:
    -----------
    image_array : numpy array
        Зургийн массив (height, width, 3)
    n_colors : int
        Үлдэх өнгөний тоо
    
    Returns:
    --------
    compressed_image : numpy array
        Өнгөний тоо багассан зураг
    """
    print(f"\n🎨 Өнгөний тоог {n_colors}-д багасгаж байна...")
    
    # Зургийн хэмжээ
    h, w, c = image_array.shape
    
    # Зургийг 2D массив болгох (n_pixels, 3)
    pixels = image_array.reshape(-1, 3)
    
    # K-Means кластеринг ашиглах
    print(f"   📊 K-Means кластеринг ({n_colors} кластер)...")
    kmeans = KMeans(n_clusters=n_colors, random_state=42, n_init=10)
    kmeans.fit(pixels)
    
    # Кластерийн төвүүдийг авах
    cluster_centers = kmeans.cluster_centers_
    
    # Пикселүүдийг хамгийн ойр кластерийн төвөөр солих
    labels = kmeans.labels_
    compressed_pixels = cluster_centers[labels]
    
    # Эх хэмжээнд буцаах
    compressed_image = compressed_pixels.reshape(h, w, c)
    
    print(f"   ✓ Өнгөний тоо: {len(np.unique(pixels, axis=0))} → {n_colors}")
    
    return compressed_image.astype(np.uint8)


# ============================================================================
# 2. CONTRAST ИХЭСГЭХ ФУНКЦ
# ============================================================================

def enhance_contrast(image_array, method='histogram'):
    """
    Зургийн contrast-ийг ихэсгэх
    
    Parameters:
    -----------
    image_array : numpy array
        Зургийн массив
    method : str
        'histogram' - Histogram equalization
        'stretch' - Contrast stretching
    
    Returns:
    --------
    enhanced_image : numpy array
        Contrast ихэссэн зураг
    """
    print(f"\n✨ Contrast ихэсгэж байна (арга: {method})...")
    
    if method == 'histogram':
        # Histogram Equalization
        enhanced = np.zeros_like(image_array)
        for i in range(3):  # RGB channel бүрт
            channel = image_array[:, :, i]
            
            # Histogram тооцоолох
            hist, bins = np.histogram(channel.flatten(), 256, [0, 256])
            
            # CDF (Cumulative Distribution Function) тооцоолох
            cdf = hist.cumsum()
            cdf_normalized = cdf * 255 / cdf[-1]
            
            # Equalization хийх
            enhanced[:, :, i] = np.interp(channel.flatten(), bins[:-1], cdf_normalized).reshape(channel.shape)
        
        print("   ✓ Histogram Equalization хийгдлээ")
        
    elif method == 'stretch':
        # Contrast Stretching
        enhanced = np.zeros_like(image_array, dtype=float)
        for i in range(3):
            channel = image_array[:, :, i]
            min_val = channel.min()
            max_val = channel.max()
            
            # Stretch хийх [min, max] → [0, 255]
            if max_val > min_val:
                enhanced[:, :, i] = 255 * (channel - min_val) / (max_val - min_val)
            else:
                enhanced[:, :, i] = channel
        
        print("   ✓ Contrast Stretching хийгдлээ")
    
    return enhanced.astype(np.uint8)


# ============================================================================
# 3. КЛАСТЕРИНГООР ӨНГӨНИЙ ГЭРЛИЙГ САЙЖРУУЛАХ
# ============================================================================

def enhance_with_clustering(image_array, n_clusters=8, brightness_boost=1.2):
    """
    K-Means кластеринг ашиглан өнгөний гэрлийг нэмэх
    
    Parameters:
    -----------
    image_array : numpy array
        Зургийн массив
    n_clusters : int
        Кластерийн тоо
    brightness_boost : float
        Гэрлийн нэмэгдүүлэлт (1.0 = өөрчлөлтгүй)
    
    Returns:
    --------
    enhanced_image : numpy array
        Сайжруулсан зураг
    """
    print(f"\n💡 Кластерингоор гэрлийг сайжруулж байна...")
    
    h, w, c = image_array.shape
    pixels = image_array.reshape(-1, 3)
    
    # K-Means кластеринг
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    kmeans.fit(pixels)
    
    # Кластерийн төвүүдэд гэрэл нэмэх
    cluster_centers = kmeans.cluster_centers_
    brightened_centers = np.clip(cluster_centers * brightness_boost, 0, 255)
    
    # Пикселүүдийг солих
    labels = kmeans.labels_
    enhanced_pixels = brightened_centers[labels]
    
    enhanced_image = enhanced_pixels.reshape(h, w, c)
    
    print(f"   ✓ Гэрэл {brightness_boost}x нэмэгдлээ")
    
    return enhanced_image.astype(np.uint8)


# ============================================================================
# 4. ШУУГИАН УСГАХ
# ============================================================================

def denoise_with_clustering(image_array, n_clusters=32):
    """
    K-Means кластеринг ашиглан шуугиан усгах
    
    Parameters:
    -----------
    image_array : numpy array
        Зургийн массив
    n_clusters : int
        Кластерийн тоо (их байх тусам нарийвчлалтай)
    
    Returns:
    --------
    denoised_image : numpy array
        Шуугиан усгасан зураг
    """
    print(f"\n🔇 Шуугиан усгаж байна...")
    
    h, w, c = image_array.shape
    pixels = image_array.reshape(-1, 3)
    
    # K-Means кластеринг
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    kmeans.fit(pixels)
    
    # Кластерийн дундаж өнгөөр пикселүүдийг солих
    labels = kmeans.labels_
    cluster_centers = kmeans.cluster_centers_
    denoised_pixels = cluster_centers[labels]
    
    denoised_image = denoised_pixels.reshape(h, w, c)
    
    print(f"   ✓ Шуугиан усгагдлаа")
    
    return denoised_image.astype(np.uint8)


# ============================================================================
# 5. ЖИШЭЭ ЗУРАГ ҮҮСГЭХ
# ============================================================================

def create_sample_image(width=300, height=300):
    """Жишээ зураг үүсгэх"""
    print("\n🖼️ Жишээ зураг үүсгэж байна...")
    
    # Gradient зураг үүсгэх
    image = np.zeros((height, width, 3), dtype=np.uint8)
    
    for i in range(height):
        for j in range(width):
            # Gradient өнгө
            r = int(255 * i / height)
            g = int(255 * j / width)
            b = int(255 * (i + j) / (height + width))
            image[i, j] = [r, g, b]
    
    # Санамсаргүй шуугиан нэмэх
    noise = np.random.randint(-30, 30, (height, width, 3))
    image = np.clip(image + noise, 0, 255).astype(np.uint8)
    
    print("   ✓ Жишээ зураг үүсгэгдлээ")
    
    return image


# ============================================================================
# 6. ЗУРГУУДЫГ ХАРУУЛАХ
# ============================================================================

def display_results(original, processed_images, titles):
    """Зургуудыг харьцуулж харуулах"""
    
    n_images = len(processed_images) + 1
    fig, axes = plt.subplots(1, n_images, figsize=(5*n_images, 5))
    
    # Эх зураг
    axes[0].imshow(original)
    axes[0].set_title('Эх зураг', fontsize=12, fontweight='bold')
    axes[0].axis('off')
    
    # Боловсруулсан зургууд
    for i, (img, title) in enumerate(zip(processed_images, titles), 1):
        axes[i].imshow(img)
        axes[i].set_title(title, fontsize=12, fontweight='bold')
        axes[i].axis('off')
    
    plt.tight_layout()
    plt.savefig('clustering_results.png', dpi=150, bbox_inches='tight')
    print("\n💾 Үр дүн 'clustering_results.png' файлд хадгалагдлаа")
    plt.show()


# ============================================================================
# ҮНДСЭН ПРОГРАМ
# ============================================================================

def main():
    print("="*70)
    print("🎨 КЛАСТЕРИНГООР ЗУРГИЙН БОЛОВСРУУЛАЛТ")
    print("="*70)
    
    # Хэрэглэгчийн сонголт
    print("\n📂 Зураг сонгох:")
    print("1 - Жишээ зураг үүсгэх")
    print("2 - Файлаас зураг уншиж")
    
    choice = input("\nСонголт (1 эсвэл 2): ").strip() or "1"
    
    if choice == "2":
        image_path = input("Зургийн файлын нэр оруулна уу: ").strip()
        try:
            img = Image.open(image_path)
            original_image = np.array(img)
            print(f"✓ Зураг уншигдлаа: {image_path}")
        except Exception as e:
            print(f"✗ Алдаа: {e}")
            print("Жишээ зураг үүсгэж байна...")
            original_image = create_sample_image()
    else:
        original_image = create_sample_image()
    
    print(f"\nЗургийн хэмжээ: {original_image.shape}")
    
    # Боловсруулалтын сонголтууд
    print("\n" + "="*70)
    print("🔧 БОЛОВСРУУЛАЛТ")
    print("="*70)
    
    processed_images = []
    titles = []
    
    # 1. Өнгөний тоог багасгах
    print("\n1️⃣ Өнгөний тоог багасгах")
    n_colors = int(input("   Өнгөний тоо (жишээ: 16): ").strip() or "16")
    reduced = reduce_colors(original_image, n_colors=n_colors)
    processed_images.append(reduced)
    titles.append(f'Өнгө: {n_colors}')
    
    # 2. Contrast ихэсгэх
    print("\n2️⃣ Contrast ихэсгэх")
    print("   1 - Histogram Equalization")
    print("   2 - Contrast Stretching")
    contrast_choice = input("   Сонголт (1 эсвэл 2): ").strip() or "1"
    method = 'histogram' if contrast_choice == "1" else 'stretch'
    enhanced = enhance_contrast(original_image, method=method)
    processed_images.append(enhanced)
    titles.append('Contrast ихэссэн')
    
    # 3. Гэрлийг нэмэх
    print("\n3️⃣ Гэрлийг нэмэх")
    brightness = float(input("   Гэрлийн нэмэгдүүлэлт (жишээ: 1.3): ").strip() or "1.3")
    brightened = enhance_with_clustering(original_image, brightness_boost=brightness)
    processed_images.append(brightened)
    titles.append(f'Гэрэл +{int((brightness-1)*100)}%')
    
    # 4. Шуугиан усгах
    print("\n4️⃣ Шуугиан усгах")
    n_clusters = int(input("   Кластерийн тоо (жишээ: 32): ").strip() or "32")
    denoised = denoise_with_clustering(original_image, n_clusters=n_clusters)
    processed_images.append(denoised)
    titles.append('Шуугиангүй')
    
    # Үр дүн харуулах
    print("\n" + "="*70)
    print("📊 ҮР ДҮН ХАРУУЛЖ БАЙНА")
    print("="*70)
    
    display_results(original_image, processed_images, titles)
    
    # Хадгалах
    print("\n" + "="*70)
    print("💾 ЗУРГУУДЫГ ХАДГАЛАХ")
    print("="*70)
    
    save_choice = input("\nЗургуудыг хадгалах уу? (y/n): ").strip().lower()
    if save_choice == 'y':
        Image.fromarray(reduced).save('reduced_colors.png')
        print("✓ reduced_colors.png хадгалагдлаа")
        
        Image.fromarray(enhanced).save('enhanced_contrast.png')
        print("✓ enhanced_contrast.png хадгалагдлаа")
        
        Image.fromarray(brightened).save('brightened.png')
        print("✓ brightened.png хадгалагдлаа")
        
        Image.fromarray(denoised).save('denoised.png')
        print("✓ denoised.png хадгалагдлаа")
    
    print("\n" + "="*70)
    print("📝 ДҮГНЭЛТ")
    print("="*70)
    print("""
    ✓ K-Means Кластеринг:
      - Өнгөний тоог багасгах (файлын хэмжээ багасна)
      - Шуугиан усгах (зураг илүү тод болно)
      - Гэрлийг сайжруулах (цэгцтэй болно)
    
    ✓ Contrast Enhancement:
      - Histogram Equalization (тод өнгө)
      - Contrast Stretching (өнгөний хүрээ өргөссөн)
    
    💡 Хэрэглээ:
      - Шуугиантай зургийг цэвэрлэх
      - Файлын хэмжээг багасгах
      - Зургийн чанарыг сайжруулах
    """)
    print("="*70)


if __name__ == "__main__":
    main()
