from django.contrib.syndication.views import Feed
from .models import BaiViet

class LatestArticlesFeed(Feed):
    title = "Tin Tức Mới Nhất"
    link = "/rss/"
    description = "Cập nhật những bài viết mới nhất từ hệ thống tin tức."

    def items(self):
        return BaiViet.objects.filter(trangThai='Đã xuất bản').order_by('-ngayXuatBan')[:20]

    def item_title(self, item):
        return item.tieuDe

    def item_description(self, item):
        return item.tomTat
        
    def item_link(self, item):
        return f'/bai-viet/{item.slug}/'
