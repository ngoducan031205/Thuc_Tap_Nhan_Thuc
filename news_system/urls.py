"""URLs cho app news_system"""

from django.urls import path
from django.contrib.sitemaps.views import sitemap
from . import views
from .sitemaps import BaiVietSitemap
from .feeds import LatestArticlesFeed

sitemaps = {
    'articles': BaiVietSitemap,
}

urlpatterns = [
    # Public
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='django.contrib.sitemaps.views.sitemap'),
    path('rss/', LatestArticlesFeed(), name='article_rss'),
    path('', views.trang_chu, name='trang_chu'),
    path('bai-viet/<slug:slug>/', views.chi_tiet_bai_viet, name='chi_tiet_bai_viet'),
    path('chuyen-muc/<int:pk>/', views.danh_muc, name='danh_muc'),
    path('tim-kiem/', views.tim_kiem, name='tim_kiem'),
    path('bai-viet/<slug:slug>/binh-luan/', views.gui_binh_luan, name='gui_binh_luan'),
    path('bai-viet/<slug:slug>/luu/', views.luu_bai_viet, name='luu_bai_viet'),

    # Auth
    path('dang-ky/', views.dang_ky, name='dang_ky'),
    path('dang-nhap/', views.dang_nhap, name='dang_nhap'),
    path('dang-xuat/', views.dang_xuat, name='dang_xuat'),
    path('ho-so/', views.ho_so, name='ho_so'),
    path('ho-so/bai-viet-da-luu/', views.danh_sach_luu, name='danh_sach_luu'),
    path('thong-bao/<int:pk>/', views.doc_thong_bao, name='doc_thong_bao'),
    
    # VNPay
    path('nang-cap-premium/', views.nang_cap_premium, name='nang_cap_premium'),
    path('nang-cap-premium/vnpay/', views.thanh_toan_vnpay, name='thanh_toan_vnpay'),
    path('vnpay_return/', views.vnpay_return, name='vnpay_return'),

    # Phóng viên
    path('phong-vien/', views.pv_dashboard, name='pv_dashboard'),
    path('phong-vien/tao-bai-viet/', views.pv_tao_bai_viet, name='pv_tao_bai_viet'),
    path('phong-vien/sua-bai-viet/<int:pk>/', views.pv_sua_bai_viet, name='pv_sua_bai_viet'),
    path('phong-vien/gui-duyet/<int:pk>/', views.pv_gui_duyet, name='pv_gui_duyet'),
    path('phong-vien/xoa-media/<int:pk>/', views.pv_xoa_media, name='pv_xoa_media'),


    # Biên tập viên
    path('bien-tap/', views.bt_dashboard, name='bt_dashboard'),
    path('bien-tap/kiem-duyet/<int:pk>/', views.bt_kiem_duyet, name='bt_kiem_duyet'),
    path('bien-tap/chuyen-muc/', views.bt_chuyen_muc_list, name='bt_chuyen_muc_list'),
    path('bien-tap/chuyen-muc/them/', views.bt_chuyen_muc_form, name='bt_chuyen_muc_them'),
    path('bien-tap/chuyen-muc/sua/<int:pk>/', views.bt_chuyen_muc_form, name='bt_chuyen_muc_sua'),
    path('bien-tap/chuyen-muc/xoa/<int:pk>/', views.bt_chuyen_muc_xoa, name='bt_chuyen_muc_xoa'),
    path('bien-tap/binh-luan/', views.bt_binh_luan, name='bt_binh_luan'),
    path('bien-tap/rpa/', views.kich_hoat_rpa, name='kich_hoat_rpa'),
    path('bien-tap/duyet-binh-luan/<int:pk>/', views.bt_duyet_binh_luan, name='bt_duyet_binh_luan'),
    path('bien-tap/tu-choi-binh-luan/<int:pk>/', views.bt_tu_choi_binh_luan, name='bt_tu_choi_binh_luan'),

    # Admin
    path('quan-tri/', views.admin_dashboard, name='admin_dashboard'),
    path('quan-tri/bai-viet/', views.admin_bai_viet_list, name='admin_bai_viet_list'),
    path('quan-tri/bai-viet/xoa/<int:pk>/', views.admin_xoa_bai_viet, name='admin_xoa_bai_viet'),
    path('quan-tri/nguoi-dung/', views.admin_nguoi_dung_list, name='admin_nguoi_dung_list'),
    path('quan-tri/nguoi-dung/<int:pk>/', views.admin_nguoi_dung_edit, name='admin_nguoi_dung_edit'),
    path('quan-tri/nhat-ky/', views.admin_nhat_ky, name='admin_nhat_ky'),
    path('quan-tri/nhuan-but/', views.admin_nhuan_but, name='admin_nhuan_but'),
]
