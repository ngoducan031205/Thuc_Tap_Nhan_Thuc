import os
import django
import random
import uuid
from django.utils import timezone

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "news_project.settings")
django.setup()

from news_system.models import BaiViet, ChuyenMuc, NguoiDung
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Danh sách hình ảnh mẫu có sẵn trong thư mục media/articles/
AVAILABLE_IMAGES = [
    'articles/ai_journalism.png',
    'articles/apple-ra-mat-macbook-air-m3-su.jpg',
    'articles/blockchain_tech.png',
    'articles/canh-bao-lua-ao-truc-tuyen-ban.jpg',
    'articles/education_exam.png',
    'articles/kham-pha-xu-huong-thoi-trang-m.jpg',
    'articles/music_festival.png',
    'articles/ngan-hang-nha-nuoc-tiep-tuc-gi.jpg',
    'articles/stock_market.png',
    'articles/vietnam_football.png',
    'articles/vinfast-cong-bo-mau-xe-ien-min.jpg'
]

# 1. Cập nhật ảnh cho TẤT CẢ các bài viết bị thiếu ảnh
empty_articles = BaiViet.objects.filter(anhDaiDien='')
for article in empty_articles:
    article.anhDaiDien = random.choice(AVAILABLE_IMAGES)
    article.save()

# 2. Đảm bảo mỗi chuyên mục có ít nhất 5 bài viết
admin_user = NguoiDung.objects.first()
categories = ChuyenMuc.objects.all()

titles = [
    "Khám phá xu hướng mới trong lĩnh vực {cat} năm 2026",
    "Góc nhìn sâu sắc về tương lai của {cat}",
    "Những thách thức và cơ hội hiện tại trong {cat}",
    "Tại sao {cat} lại trở thành tâm điểm chú ý?",
    "Tổng hợp những điểm nổi bật nhất về {cat} tuần qua",
    "Phân tích chuyên sâu: Tác động của {cat} tới đời sống",
    "Gợi ý những giải pháp tốt nhất cho {cat}"
]

for cat in categories:
    current_count = BaiViet.objects.filter(chuyenMuc=cat).count()
    needed = 5 - current_count
    
    if needed > 0:
        for i in range(needed):
            title_template = random.choice(titles)
            title = title_template.format(cat=cat.tenChuyenMuc) + f" ({uuid.uuid4().hex[:4]})"
            slug = f"bai-viet-mau-{cat.maChuyenMuc}-{uuid.uuid4().hex[:8]}"
            content = f"<p>Đây là nội dung chi tiết của bài viết '{title}'. Mục tiêu của bài viết là cung cấp thông tin hữu ích và đa chiều về lĩnh vực <strong>{cat.tenChuyenMuc}</strong>. Nội dung được sinh tự động để lấp đầy giao diện.</p>" * 3
            
            BaiViet.objects.create(
                tieuDe=title,
                slug=slug,
                tomTat=f"Tóm tắt ngắn gọn nội dung của bài viết '{title}'...",
                noiDung=content,
                chuyenMuc=cat,
                phongVien=admin_user,
                trangThai='Đã xuất bản',
                ngayTao=timezone.now(),
                ngayXuatBan=timezone.now(),
                luotXem=random.randint(10, 1000),
                anhDaiDien=random.choice(AVAILABLE_IMAGES)
            )

print("Hoàn tất: Đã sửa ảnh cho các bài cũ và bổ sung đủ bài mới!")
