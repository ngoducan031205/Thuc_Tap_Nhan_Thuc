import os
import re
import requests
import json
import time
from bs4 import BeautifulSoup
from io import BytesIO
from urllib.parse import urlparse
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from django.conf import settings
import google.generativeai as genai

from news_system.models import BaiViet, ChuyenMuc, NguoiDung

class Command(BaseCommand):
    help = 'RPA Bot: Crawl tin tức từ RSS VnExpress và tạo bản nháp'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('Khởi động RPA Crawler Bot...'))
        
        # 1. Khởi tạo Bot User
        bot_user, created = NguoiDung.objects.get_or_create(
            username='bot_rpa',
            defaults={
                'first_name': 'RPA',
                'last_name': 'Bot',
                'email': 'bot@news.local',
                'vaiTro': 'Phóng viên',
                'is_active': True
            }
        )
        if created:
            bot_user.set_password('bot123')
            bot_user.save()
            self.stdout.write(f"Tạo tài khoản Bot thành công: {bot_user.username}")

        # Lấy hoặc tạo chuyên mục Mặc định
        chuyen_muc, _ = ChuyenMuc.objects.get_or_create(tenChuyenMuc='Tin Tức Tổng Hợp', defaults={'moTa': 'Tin tổng hợp từ RPA'})

        rss_url = "https://vnexpress.net/rss/tin-moi-nhat.rss"
        try:
            response = requests.get(rss_url, timeout=10)
            soup = BeautifulSoup(response.content, 'xml')
            items = soup.find_all('item')
            
            count = 0
            # Giới hạn chỉ cào 3 bài mới nhất mỗi lần chạy để test
            for item in items[:3]:
                title = item.title.text.strip()
                link = item.link.text.strip()
                
                # Bỏ qua nếu đã tồn tại
                if BaiViet.objects.filter(tieuDe=title).exists():
                    self.stdout.write(f"Bỏ qua (Đã tồn tại): {title}")
                    continue
                    
                self.stdout.write(f"Đang cào bài: {title}")
                
                # Lấy nội dung chi tiết
                article_html = requests.get(link, timeout=10).text
                article_soup = BeautifulSoup(article_html, 'html.parser')
                
                # Tìm phần tử chứa nội dung (VnExpress thường dùng fck_detail)
                content_div = article_soup.find('article', class_='fck_detail')
                if not content_div:
                    self.stdout.write(self.style.WARNING(" Không tìm thấy nội dung, bỏ qua."))
                    continue
                    
                # Xóa các script, style, quảng cáo
                for element in content_div(['script', 'style', 'iframe', 'div']):
                    element.decompose()
                    
                raw_text = content_div.get_text(separator='\n', strip=True)
                html_content = str(content_div) # Lấy HTML để chèn vào Editor
                
                # Tìm ảnh bìa
                image_url = None
                
                # Ưu tiên lấy ảnh từ thẻ meta og:image (chắc chắn là ảnh thật, chất lượng cao)
                og_image = article_soup.find('meta', property='og:image')
                if og_image:
                    image_url = og_image.get('content')
                
                # Nếu không có og:image thì mới tìm trong thẻ img
                if not image_url:
                    img_tag = article_soup.find('picture')
                    if img_tag and img_tag.find('img'):
                        # Thử lấy data-src trước (dành cho lazy-load)
                        image_url = img_tag.find('img').get('data-src') or img_tag.find('img').get('src')
                    elif article_soup.find('img', class_='w-100'):
                        img = article_soup.find('img', class_='w-100')
                        image_url = img.get('data-src') or img.get('src')

                # Sinh Tóm tắt & Tags bằng Gemini
                summary = ""
                tags = ""
                if settings.GEMINI_API_KEY != 'YOUR_GEMINI_API_KEY_HERE':
                    try:
                        genai.configure(api_key=settings.GEMINI_API_KEY)
                        model = genai.GenerativeModel('gemini-1.5-flash')
                        prompt = f"""Tóm tắt nội dung bài báo sau thành 2 câu ngắn gọn. Trích xuất 3 thẻ tag cách nhau bằng dấu phẩy.
                        Trả về đúng định dạng JSON: {{"summary": "...", "tags": "..."}}
                        ---
                        {raw_text[:2000]}
                        """
                        ai_resp = model.generate_content(prompt).text.strip()
                        if ai_resp.startswith('```json'): ai_resp = ai_resp[7:]
                        if ai_resp.startswith('```'): ai_resp = ai_resp[3:]
                        if ai_resp.endswith('```'): ai_resp = ai_resp[:-3]
                        
                        js = json.loads(ai_resp.strip())
                        summary = js.get('summary', '')
                        tags = js.get('tags', '')
                    except Exception as e:
                        self.stdout.write(self.style.WARNING(f" Lỗi AI: {e}"))
                else:
                    summary = "Tóm tắt tự động bởi RPA."
                    
                # Tạo bản nháp
                bai_viet = BaiViet(
                    tieuDe=title,
                    tomTat=summary,
                    noiDung=html_content + f"<p><em>(Nguồn: VnExpress - {link})</em></p>",
                    chuyenMuc=chuyen_muc,
                    phongVien=bot_user,
                    trangThai='Chờ duyệt',
                    slug=slugify(title)
                )
                
                # Tải và lưu ảnh
                if image_url:
                    try:
                        img_resp = requests.get(image_url, timeout=10)
                        if img_resp.status_code == 200:
                            file_name = f"rpa_{int(time.time())}.jpg"
                            bai_viet.anhDaiDien.save(file_name, ContentFile(img_resp.content), save=False)
                    except Exception as e:
                        self.stdout.write(self.style.WARNING(f" Lỗi tải ảnh: {e}"))
                
                bai_viet.save()
                
                # Xử lý tags
                if tags:
                    tag_list = [t.strip() for t in tags.split(',') if t.strip()]
                    for t_name in tag_list:
                        from news_system.models import TheTag
                        t_obj, _ = TheTag.objects.get_or_create(tenThe=t_name[:50])
                        bai_viet.tags.add(t_obj)
                
                count += 1
                self.stdout.write(self.style.SUCCESS(f" Đã lưu bản nháp: {title}"))
                time.sleep(2) # Nghỉ để tránh bị chặn IP
                
            self.stdout.write(self.style.SUCCESS(f'RPA hoàn tất. Đã cào {count} bài viết mới.'))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Lỗi khi chạy RPA: {e}'))
