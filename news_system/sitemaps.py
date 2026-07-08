from django.contrib.sitemaps import Sitemap
from .models import BaiViet

class BaiVietSitemap(Sitemap):
    changefreq = "hourly"
    priority = 0.9

    def items(self):
        return BaiViet.objects.filter(trangThai='Đã xuất bản')

    def lastmod(self, obj):
        return obj.ngayXuatBan
        
    def location(self, item):
        return f'/bai-viet/{item.slug}/'
