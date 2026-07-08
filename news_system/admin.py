"""
Django Admin configuration cho Hệ thống Tin tức
"""

from django.contrib import admin
from .models import (
    ChuyenMuc, NguoiDung, BaiViet, BinhLuan,
    TuLieuMedia, TheTag, NhatKyHeThong
)


@admin.register(ChuyenMuc)
class ChuyenMucAdmin(admin.ModelAdmin):
    list_display = ['maChuyenMuc', 'tenChuyenMuc', 'moTa']
    search_fields = ['tenChuyenMuc']


@admin.register(NguoiDung)
class NguoiDungAdmin(admin.ModelAdmin):
    list_display = ['maNguoiDung', 'username', 'hoTen', 'email', 'vaiTro', 'is_active']
    list_filter = ['vaiTro', 'is_active']
    search_fields = ['username', 'hoTen', 'email']
    list_editable = ['vaiTro', 'is_active']


class TuLieuMediaInline(admin.TabularInline):
    model = TuLieuMedia
    extra = 1


@admin.register(BaiViet)
class BaiVietAdmin(admin.ModelAdmin):
    list_display = ['maBaiViet', 'tieuDe', 'chuyenMuc', 'phongVien', 'trangThai', 'ngayTao', 'luotXem']
    list_filter = ['trangThai', 'chuyenMuc', 'ngayTao']
    search_fields = ['tieuDe', 'noiDung']
    list_editable = ['trangThai']
    inlines = [TuLieuMediaInline]
    filter_horizontal = ['tags']


@admin.register(BinhLuan)
class BinhLuanAdmin(admin.ModelAdmin):
    list_display = ['maBinhLuan', 'baiViet', 'nguoiDung', 'thoiGian', 'daKiemDuyet']
    list_filter = ['daKiemDuyet', 'thoiGian']
    list_editable = ['daKiemDuyet']


@admin.register(TuLieuMedia)
class TuLieuMediaAdmin(admin.ModelAdmin):
    list_display = ['maMedia', 'baiViet', 'tenFile', 'loaiFile']
    list_filter = ['loaiFile']


@admin.register(TheTag)
class TheTagAdmin(admin.ModelAdmin):
    list_display = ['maThe', 'tenThe']
    search_fields = ['tenThe']


@admin.register(NhatKyHeThong)
class NhatKyHeThongAdmin(admin.ModelAdmin):
    list_display = ['maLog', 'nguoiDung', 'hanhDong', 'thoiGian']
    list_filter = ['thoiGian']
    search_fields = ['hanhDong']
    readonly_fields = ['nguoiDung', 'hanhDong', 'thoiGian']


admin.site.site_header = 'Hệ thống Tin tức - Quản trị'
admin.site.site_title = 'News System Admin'
admin.site.index_title = 'Quản trị Hệ thống'
