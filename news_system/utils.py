import re
import unicodedata
import os
from django.conf import settings
from PIL import Image, ImageDraw, ImageFont

def vi_slugify(text):
    """
    Tạo slug từ chuỗi tiếng Việt có dấu.
    """
    if not text:
        return ''
    
    text = text.lower()
    
    # Thay thế các ký tự tiếng Việt có dấu thành không dấu
    text = re.sub(r'[àáạảãâầấậẩẫăằắặẳẵ]', 'a', text)
    text = re.sub(r'[èéẹẻẽêềếệểễ]', 'e', text)
    text = re.sub(r'[ìíịỉĩ]', 'i', text)
    text = re.sub(r'[òóọỏõôồốộổỗơờớợởỡ]', 'o', text)
    text = re.sub(r'[ùúụủũưừứựửữ]', 'u', text)
    text = re.sub(r'[ỳýỵỷỹ]', 'y', text)
    text = re.sub(r'đ', 'd', text)
    
    # Loại bỏ các ký tự dấu (diacritics) còn sót lại
    text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode('ascii')
    
    # Thay thế các ký tự không phải chữ cái và số bằng dấu gạch ngang
    text = re.sub(r'[^a-z0-9\-]+', '-', text)
    
    # Xoá dấu gạch ngang thừa
    text = re.sub(r'\-+', '-', text)
    
    # Cắt bỏ dấu gạch ngang ở 2 đầu
    return text.strip('-')

def add_watermark(image_path, text="TIN TỨC 24H"):
    """
    Thêm watermark vào ảnh bằng Pillow.
    """
    try:
        full_path = os.path.join(settings.MEDIA_ROOT, image_path)
        if not os.path.exists(full_path):
            return
            
        img = Image.open(full_path)
        # Chỉ xử lý ảnh RGB hoặc RGBA
        if img.mode not in ('RGB', 'RGBA'):
            img = img.convert('RGBA')
            
        # Tạo lớp mờ cho watermark
        watermark = Image.new('RGBA', img.size, (255, 255, 255, 0))
        draw = ImageDraw.Draw(watermark)
        
        # Cố gắng tính toán kích thước font
        width, height = img.size
        # Vị trí góc dưới cùng bên phải
        x = width - 120
        y = height - 30
        
        # Vẽ chữ với độ mờ
        draw.text((x, y), text, fill=(255, 255, 255, 180))
        
        # Kết hợp ảnh gốc và watermark
        out = Image.alpha_composite(img.convert('RGBA'), watermark)
        out = out.convert('RGB') # Convert back to RGB for JPEG save
        out.save(full_path, optimize=True, quality=85)
    except Exception as e:
        print(f"Error adding watermark: {e}")

def check_spam_content(text):
    """
    Kiểm tra từ ngữ vi phạm (Auto-moderation).
    """
    bad_words = ['đụ', 'địt', 'chó', 'lồn', 'cặc', 'ngu', 'vkl', 'đm']
    text_lower = text.lower()
    for word in bad_words:
        # Check exact word match
        if re.search(r'\b' + word + r'\b', text_lower):
            return True
    return False
