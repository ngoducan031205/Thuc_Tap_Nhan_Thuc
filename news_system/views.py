"""
Views cho Hệ thống Tin tức - Phần Public (Độc giả)
"""

import logging
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum, Count
from django.utils import timezone

from django.conf import settings
from datetime import datetime
from .vnpay import vnpay
from django.http import JsonResponse
import json
import google.generativeai as genai

from .models import (
    BaiViet, ChuyenMuc, BinhLuan, NguoiDung,
    TuLieuMedia, TheTag, NhatKyHeThong, BaiVietDaLuu, ThongBao,
    LichSuDoc, ChuyenMucTheoDoi
)
from .forms import (
    DangKyForm, DangNhapForm, HoSoForm, BaiVietForm,
    BinhLuanForm, ChuyenMucForm, KiemDuyetForm,
    MediaUploadForm, TimKiemForm, QuanLyNguoiDungForm
)
from .decorators import phong_vien_required, bien_tap_required, admin_required
from .utils import check_spam_content
from .tasks import add_watermark_task

logger = logging.getLogger(__name__)


def _published_articles():
    """Helper: queryset bài viết đã xuất bản"""
    return BaiViet.objects.filter(
        trangThai=BaiViet.TrangThaiChoices.DA_XUAT_BAN,
        ngayXuatBan__lte=timezone.now()
    ).select_related('chuyenMuc', 'phongVien')


def _log_action(user, action):
    """Helper: ghi nhật ký hệ thống"""
    if user and user.is_authenticated:
        NhatKyHeThong.objects.create(nguoiDung=user, hanhDong=action)


# ============================================================
# PHẦN CÔNG KHAI (Độc giả)
# ============================================================

def trang_chu(request):
    """Trang chủ - bài viết mới nhất & tin hot"""
    latest = _published_articles().order_by('-ngayXuatBan')[:10]
    hot = _published_articles().order_by('-luotXem')[:5]
    categories = ChuyenMuc.objects.all()
    
    # Bài viết theo chuyên mục
    cat_articles = {}
    for cat in categories:
        arts = _published_articles().filter(chuyenMuc=cat)[:4]
        if arts.exists():
            cat_articles[cat] = arts

    return render(request, 'public/trang_chu.html', {
        'latest': latest,
        'hot_articles': hot,
        'cat_articles': cat_articles,
    })


def chi_tiet_bai_viet(request, slug):
    """Chi tiết bài viết + bình luận"""
    article = get_object_or_404(BaiViet, slug=slug)
    
    # Chỉ cho xem bài đã xuất bản, trừ tác giả/biên tập
    if not article.is_published:
        if not request.user.is_authenticated:
            messages.error(request, 'Bài viết chưa được xuất bản.')
            return redirect('trang_chu')
        if request.user != article.phongVien and request.user.vaiTro not in ('Biên tập', 'Admin'):
            messages.error(request, 'Bài viết chưa được xuất bản.')
            return redirect('trang_chu')

    # Paywall check
    is_premium_access = True
    if article.is_premium:
        if not request.user.is_authenticated or getattr(request.user, 'is_premium_user', False) == False:
            is_premium_access = False

    # Tăng lượt xem
    if article.is_published:
        BaiViet.objects.filter(pk=article.pk).update(luotXem=article.luotXem + 1)

    comments = article.binh_luans.filter(daKiemDuyet=True, parent__isnull=True)
    media = article.media_files.all()
    
    # Gợi ý tin tức (Recommend System) theo chuyên mục và tags
    tag_ids = article.tags.values_list('maThe', flat=True)
    related = _published_articles().filter(
        Q(chuyenMuc=article.chuyenMuc) | Q(tags__in=tag_ids)
    ).exclude(pk=article.pk).distinct().order_by('-ngayXuatBan')[:4]
    
    comment_form = BinhLuanForm()
    
    is_saved = False
    if request.user.is_authenticated:
        is_saved = BaiVietDaLuu.objects.filter(nguoiDung=request.user, baiViet=article).exists()
        
        # Lưu lịch sử đọc
        lich_su, created = LichSuDoc.objects.get_or_create(nguoiDung=request.user, baiViet=article)
        if not created:
            lich_su.save() # Cập nhật thời gian


    return render(request, 'public/chi_tiet.html', {
        'article': article,
        'comments': comments,
        'media': media,
        'related': related,
        'comment_form': comment_form,
        'is_saved': is_saved,
        'is_premium_access': is_premium_access,
    })


def danh_muc(request, pk):
    """Danh sách bài viết theo chuyên mục"""
    cat = get_object_or_404(ChuyenMuc, pk=pk)
    articles = _published_articles().filter(chuyenMuc=cat).order_by('-ngayXuatBan')
    return render(request, 'public/danh_muc.html', {
        'category': cat,
        'articles': articles,
    })


def tim_kiem(request):
    """Tìm kiếm bài viết"""
    query = request.GET.get('q', '')
    results = []
    if query:
        results = _published_articles().filter(
            Q(tieuDe__icontains=query) | Q(noiDung__icontains=query)
        )
    return render(request, 'public/tim_kiem.html', {
        'query': query,
        'results': results,
    })


@login_required
def gui_binh_luan(request, slug):
    """Gửi bình luận cho bài viết"""
    article = get_object_or_404(BaiViet, slug=slug)
    if request.method == 'POST':
        form = BinhLuanForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            
            # Auto-moderation check
            if check_spam_content(comment.noiDung):
                messages.error(request, 'Bình luận chứa nội dung không phù hợp.')
                return redirect('chi_tiet_bai_viet', slug=slug)
                
            comment.baiViet = article
            comment.nguoiDung = request.user
            
            # Xử lý parent_id nếu có
            parent_id = request.POST.get('parent_id')
            if parent_id:
                try:
                    parent_comment = BinhLuan.objects.get(pk=parent_id, baiViet=article)
                    comment.parent = parent_comment
                except BinhLuan.DoesNotExist:
                    pass
            
            comment.daKiemDuyet = False
            comment.save()
            _log_action(request.user, f'Bình luận bài viết: {article.tieuDe}')
            messages.success(request, 'Bình luận đã được gửi, chờ kiểm duyệt.')
    return redirect('chi_tiet_bai_viet', slug=slug)


@login_required
def luu_bai_viet(request, slug):
    """Lưu hoặc bỏ lưu bài viết"""
    article = get_object_or_404(BaiViet, slug=slug)
    saved, created = BaiVietDaLuu.objects.get_or_create(nguoiDung=request.user, baiViet=article)
    if not created:
        saved.delete()
        messages.info(request, 'Đã bỏ lưu bài viết.')
    else:
        messages.success(request, 'Đã lưu bài viết vào danh sách yêu thích.')
    return redirect('chi_tiet_bai_viet', slug=slug)


@login_required
def danh_sach_luu(request):
    """Danh sách bài viết đã lưu"""
    saved_articles = BaiVietDaLuu.objects.filter(nguoiDung=request.user).select_related('baiViet')
    return render(request, 'public/danh_sach_luu.html', {
        'saved_articles': saved_articles,
    })


@login_required
def doc_thong_bao(request, pk):
    """Đánh dấu thông báo đã đọc và chuyển hướng"""
    tb = get_object_or_404(ThongBao, pk=pk, nguoiDung=request.user)
    tb.daDoc = True
    tb.save()
    if tb.link:
        return redirect(tb.link)
    return redirect('trang_chu')


# ============================================================
# XÁC THỰC
# ============================================================

def dang_ky(request):
    """Đăng ký tài khoản"""
    if request.user.is_authenticated:
        return redirect('trang_chu')
    if request.method == 'POST':
        form = DangKyForm(request.POST)
        if form.is_valid():
            user = form.save()
            _log_action(user, 'Đăng ký tài khoản mới')
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, 'Đăng ký thành công!')
            return redirect('trang_chu')
    else:
        form = DangKyForm()
    return render(request, 'auth/dang_ky.html', {'form': form})


def dang_nhap(request):
    """Đăng nhập"""
    if request.user.is_authenticated:
        return redirect('trang_chu')
    if request.method == 'POST':
        form = DangNhapForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            _log_action(user, 'Đăng nhập')
            messages.success(request, f'Xin chào, {user.hoTen or user.username}!')
            # Redirect theo vai trò
            if user.vaiTro == 'Phóng viên':
                return redirect('pv_dashboard')
            elif user.vaiTro == 'Biên tập':
                return redirect('bt_dashboard')
            elif user.vaiTro == 'Admin':
                return redirect('admin_dashboard')
            return redirect('trang_chu')
    else:
        form = DangNhapForm()
    return render(request, 'auth/dang_nhap.html', {'form': form})


def dang_xuat(request):
    """Đăng xuất"""
    _log_action(request.user, 'Đăng xuất')
    logout(request)
    messages.info(request, 'Đã đăng xuất.')
    return redirect('trang_chu')


@login_required
def ho_so(request):
    """Cập nhật hồ sơ cá nhân"""
    if request.method == 'POST':
        form = HoSoForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cập nhật hồ sơ thành công!')
            return redirect('ho_so')
    else:
        form = HoSoForm(instance=request.user)
    return render(request, 'auth/ho_so.html', {'form': form})


# ============================================================
# PHÓNG VIÊN
# ============================================================

@phong_vien_required
def pv_dashboard(request):
    """Dashboard phóng viên"""
    articles = BaiViet.objects.filter(phongVien=request.user).order_by('-ngayTao')
    stats = {
        'total': articles.count(),
        'draft': articles.filter(trangThai='Soạn thảo').count(),
        'pending': articles.filter(trangThai='Chờ duyệt').count(),
        'published': articles.filter(trangThai='Đã xuất bản').count(),
        'views': articles.aggregate(Sum('luotXem'))['luotXem__sum'] or 0
    }
    return render(request, 'journalist/dashboard.html', {
        'articles': articles,
        'stats': stats,
    })


@phong_vien_required
def pv_tao_bai_viet(request):
    """Tạo bài viết mới"""
    if request.method == 'POST':
        form = BaiVietForm(request.POST)
        media_form = MediaUploadForm(request.POST, request.FILES)
        if form.is_valid():
            article = form.save(commit=False)
            article.phongVien = request.user
            article.trangThai = BaiViet.TrangThaiChoices.SOAN_THAO
            article.save()
            
            # Xử lý tags
            tags_text = form.cleaned_data.get('tags_text', '')
            if tags_text:
                for tag_name in tags_text.split(','):
                    tag_name = tag_name.strip()
                    if tag_name:
                        tag, _ = TheTag.objects.get_or_create(tenThe=tag_name)
                        article.tags.add(tag)
            
            # Thêm watermark cho ảnh đại diện
            if 'anhDaiDien' in request.FILES and article.anhDaiDien:
                try:
                    add_watermark_task.delay(article.anhDaiDien.name)
                except Exception as e:
                    logger.error(f'Redis/Celery error: {e}')

            # Xử lý media upload
            if request.FILES.get('duongDan'):
                if media_form.is_valid():
                    media = media_form.save(commit=False)
                    media.baiViet = article
                    media.save()
                    if media.loaiFile == 'image':
                        try:
                            add_watermark_task.delay(media.duongDan.name)
                        except Exception as e:
                            logger.error(f'Redis/Celery error: {e}')

            _log_action(request.user, f'Tạo bài viết: {article.tieuDe}')
            messages.success(request, 'Tạo bài viết thành công!')
            return redirect('pv_dashboard')
    else:
        form = BaiVietForm()
        media_form = MediaUploadForm()
    return render(request, 'journalist/tao_bai_viet.html', {
        'form': form,
        'media_form': media_form,
    })


@phong_vien_required
def pv_sua_bai_viet(request, pk):
    """Sửa bài viết (chỉ Soạn thảo)"""
    article = get_object_or_404(BaiViet, pk=pk, phongVien=request.user)
    if article.trangThai != 'Soạn thảo':
        messages.error(request, 'Không thể sửa bài viết ở trạng thái này.')
        return redirect('pv_dashboard')

    if request.method == 'POST':
        form = BaiVietForm(request.POST, instance=article)
        media_form = MediaUploadForm(request.POST, request.FILES)
        if form.is_valid():
            article = form.save(commit=False)
            article.trangThai = BaiViet.TrangThaiChoices.SOAN_THAO
            article.save()
            
            # Cập nhật tags
            tags_text = form.cleaned_data.get('tags_text', '')
            article.tags.clear()
            if tags_text:
                for tag_name in tags_text.split(','):
                    tag_name = tag_name.strip()
                    if tag_name:
                        tag, _ = TheTag.objects.get_or_create(tenThe=tag_name)
                        article.tags.add(tag)
            
            # Thêm watermark cho ảnh đại diện
            if 'anhDaiDien' in request.FILES and article.anhDaiDien:
                try:
                    add_watermark_task.delay(article.anhDaiDien.name)
                except Exception as e:
                    logger.error(f'Redis/Celery error: {e}')

            # Xử lý media upload
            if request.FILES.get('duongDan'):
                if media_form.is_valid():
                    media = media_form.save(commit=False)
                    media.baiViet = article
                    media.save()
                    if media.loaiFile == 'image':
                        try:
                            add_watermark_task.delay(media.duongDan.name)
                        except Exception as e:
                            logger.error(f'Redis/Celery error: {e}')

            _log_action(request.user, f'Sửa bài viết: {article.tieuDe}')
            messages.success(request, 'Cập nhật bài viết thành công!')
            return redirect('pv_dashboard')
    else:
        initial_tags = ', '.join(article.tags.values_list('tenThe', flat=True))
        form = BaiVietForm(instance=article, initial={'tags_text': initial_tags})
        media_form = MediaUploadForm()
    
    media_files = article.media_files.all()
    return render(request, 'journalist/sua_bai_viet.html', {
        'form': form,
        'media_form': media_form,
        'article': article,
        'media_files': media_files,
    })


@phong_vien_required
def pv_gui_duyet(request, pk):
    """Phóng viên gửi duyệt bài viết"""
    article = get_object_or_404(BaiViet, pk=pk, phongVien=request.user)
    if article.trangThai == 'Soạn thảo':
        article.trangThai = BaiViet.TrangThaiChoices.CHO_DUYET
        article.save()
        _log_action(request.user, f'Gửi duyệt bài viết: {article.tieuDe}')
        messages.success(request, 'Đã gửi bài viết chờ duyệt!')
    else:
        messages.error(request, 'Không thể gửi duyệt bài viết ở trạng thái này.')
    return redirect('pv_dashboard')


@phong_vien_required
def pv_xoa_media(request, pk):
    """Xoá media đính kèm"""
    media = get_object_or_404(TuLieuMedia, pk=pk)
    article = media.baiViet
    if article.phongVien != request.user:
        messages.error(request, 'Bạn không có quyền.')
        return redirect('pv_dashboard')
    media.duongDan.delete(save=False)
    media.delete()
    messages.success(request, 'Đã xoá media.')
    return redirect('pv_sua_bai_viet', pk=article.pk)


# ============================================================
# BIÊN TẬP VIÊN
# ============================================================

@bien_tap_required
def bt_dashboard(request):
    """Dashboard biên tập viên"""
    pending_articles = BaiViet.objects.filter(trangThai='Chờ duyệt')
    pending_comments = BinhLuan.objects.filter(daKiemDuyet=False)

    return render(request, 'editor/dashboard.html', {
        'pending_articles': pending_articles,
        'pending_comments': pending_comments,
    })


@bien_tap_required
def bt_kiem_duyet(request, pk):
    """Kiểm duyệt bài viết"""
    article = get_object_or_404(BaiViet, pk=pk)
    
    if request.method == 'POST':
        form = KiemDuyetForm(request.POST)
        if form.is_valid():
            action = form.cleaned_data['hanhDong']
            article.bienTapVien = request.user
            
            if action == 'xuat_ban':
                article.trangThai = BaiViet.TrangThaiChoices.DA_XUAT_BAN
                article.ngayXuatBan = timezone.now()
                _log_action(request.user, f'Xuất bản bài viết: {article.tieuDe}')
                ThongBao.objects.create(
                    nguoiDung=article.phongVien,
                    noiDung=f'Bài viết "{article.tieuDe}" của bạn đã được xuất bản.',
                    link=f'/bai-viet/{article.maBaiViet}/'
                )
                messages.success(request, 'Đã xuất bản bài viết!')
            elif action == 'len_lich':
                ngay = form.cleaned_data.get('ngayXuatBan')
                if ngay:
                    article.trangThai = BaiViet.TrangThaiChoices.DA_XUAT_BAN
                    article.ngayXuatBan = ngay
                    _log_action(request.user, f'Lên lịch xuất bản: {article.tieuDe}')
                    ThongBao.objects.create(
                        nguoiDung=article.phongVien,
                        noiDung=f'Bài viết "{article.tieuDe}" của bạn đã được lên lịch xuất bản vào {ngay.strftime("%d/%m/%Y %H:%M")}.',
                        link=f'/bai-viet/{article.maBaiViet}/'
                    )
                    messages.success(request, 'Đã lên lịch xuất bản bài viết.')
                else:
                    messages.error(request, 'Vui lòng chọn ngày xuất bản.')
                    return redirect('bt_kiem_duyet', pk=pk)
            
            article.save()
            return redirect('bt_dashboard')
    else:
        form = KiemDuyetForm()
    
    media = article.media_files.all()
    return render(request, 'editor/kiem_duyet.html', {
        'article': article,
        'form': form,
        'media': media,
    })


@bien_tap_required
def bt_chuyen_muc_list(request):
    """Quản lý chuyên mục - Danh sách"""
    categories = ChuyenMuc.objects.all()
    return render(request, 'editor/chuyen_muc_list.html', {'categories': categories})


@bien_tap_required
def bt_chuyen_muc_form(request, pk=None):
    """Thêm/Sửa chuyên mục"""
    instance = get_object_or_404(ChuyenMuc, pk=pk) if pk else None
    if request.method == 'POST':
        form = ChuyenMucForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            action = 'Cập nhật' if pk else 'Tạo mới'
            _log_action(request.user, f'{action} chuyên mục: {form.cleaned_data["tenChuyenMuc"]}')
            messages.success(request, f'{action} chuyên mục thành công!')
            return redirect('bt_chuyen_muc_list')
    else:
        form = ChuyenMucForm(instance=instance)
    return render(request, 'editor/chuyen_muc_form.html', {'form': form, 'editing': pk is not None})


@bien_tap_required
def bt_chuyen_muc_xoa(request, pk):
    """Xoá chuyên mục"""
    cat = get_object_or_404(ChuyenMuc, pk=pk)
    if request.method == 'POST':
        name = cat.tenChuyenMuc
        cat.delete()
        _log_action(request.user, f'Xoá chuyên mục: {name}')
        messages.success(request, 'Đã xoá chuyên mục.')
    return redirect('bt_chuyen_muc_list')


@bien_tap_required
def bt_binh_luan(request):
    """Quản lý bình luận"""
    comments = BinhLuan.objects.select_related('baiViet', 'nguoiDung').order_by('-thoiGian')
    return render(request, 'editor/binh_luan.html', {'comments': comments})


@bien_tap_required
def bt_duyet_binh_luan(request, pk):
    """Duyệt bình luận"""
    comment = get_object_or_404(BinhLuan, pk=pk)
    comment.daKiemDuyet = True
    comment.save()
    _log_action(request.user, f'Duyệt bình luận #{pk}')
    messages.success(request, 'Đã duyệt bình luận.')
    return redirect('bt_binh_luan')


@bien_tap_required
def bt_tu_choi_binh_luan(request, pk):
    """Từ chối (xoá) bình luận"""
    comment = get_object_or_404(BinhLuan, pk=pk)
    comment.delete()
    _log_action(request.user, f'Từ chối bình luận #{pk}')
    messages.success(request, 'Đã từ chối bình luận.')
    return redirect('bt_binh_luan')


# ============================================================
# ADMIN
# ============================================================

@admin_required
def admin_bai_viet_list(request):
    """Quản lý toàn bộ bài viết (Admin)"""
    articles = BaiViet.objects.select_related('phongVien', 'chuyenMuc').order_by('-ngayTao')
    return render(request, 'admin_panel/bai_viet_list.html', {'articles': articles})


@admin_required
def admin_xoa_bai_viet(request, pk):
    """Xóa bài viết (Admin)"""
    article = get_object_or_404(BaiViet, pk=pk)
    tieu_de = article.tieuDe
    article.delete()
    _log_action(request.user, f'Admin xóa bài viết: {tieu_de}')
    messages.success(request, f'Đã xóa bài viết "{tieu_de}".')
    return redirect('admin_bai_viet_list')


@admin_required
def admin_dashboard(request):
    """Dashboard admin - thống kê"""
    total_articles = BaiViet.objects.count()
    published = BaiViet.objects.filter(trangThai='Đã xuất bản').count()
    total_views = BaiViet.objects.aggregate(total=Sum('luotXem'))['total'] or 0
    total_users = NguoiDung.objects.count()
    total_comments = BinhLuan.objects.count()
    pending_comments = BinhLuan.objects.filter(daKiemDuyet=False).count()
    pending_articles = BaiViet.objects.filter(trangThai='Chờ duyệt').count()
    
    recent_logs = NhatKyHeThong.objects.select_related('nguoiDung').order_by('-thoiGian')[:20]
    recent_articles = BaiViet.objects.select_related('phongVien', 'chuyenMuc').order_by('-ngayTao')[:10]

    # Thống kê theo vai trò
    role_stats = {}
    for role_choice in NguoiDung.VaiTroChoices:
        role_stats[role_choice.label] = NguoiDung.objects.filter(vaiTro=role_choice.value).count()

    # Thống kê bài viết theo chuyên mục (cho Chart.js)
    category_stats_labels = []
    category_stats_data = []
    cats = ChuyenMuc.objects.annotate(so_bai=Count('bai_viets'))
    for c in cats:
        category_stats_labels.append(c.tenChuyenMuc)
        category_stats_data.append(c.so_bai)

    # Top 5 bài viết nhiều lượt xem nhất (cho Chart.js)
    top_articles = BaiViet.objects.order_by('-luotXem')[:5]
    top_articles_labels = [a.tieuDe[:20] + '...' if len(a.tieuDe) > 20 else a.tieuDe for a in top_articles]
    top_articles_data = [a.luotXem for a in top_articles]

    return render(request, 'admin_panel/dashboard.html', {
        'total_articles': total_articles,
        'published': published,
        'total_views': total_views,
        'total_users': total_users,
        'total_comments': total_comments,
        'pending_comments': pending_comments,
        'pending_articles': pending_articles,
        'recent_logs': recent_logs,
        'recent_articles': recent_articles,
        'role_stats': role_stats,
        'category_stats_labels': category_stats_labels,
        'category_stats_data': category_stats_data,
        'top_articles_labels': top_articles_labels,
        'top_articles_data': top_articles_data,
    })


@admin_required
def admin_nguoi_dung_list(request):
    """Quản lý người dùng"""
    users = NguoiDung.objects.all().order_by('-date_joined')
    return render(request, 'admin_panel/nguoi_dung_list.html', {'users': users})


@admin_required
def admin_nguoi_dung_edit(request, pk):
    """Chỉnh sửa người dùng"""
    user_obj = get_object_or_404(NguoiDung, pk=pk)
    if request.method == 'POST':
        form = QuanLyNguoiDungForm(request.POST, instance=user_obj)
        if form.is_valid():
            form.save()
            _log_action(request.user, f'Cập nhật người dùng: {user_obj.username}')
            messages.success(request, 'Cập nhật người dùng thành công!')
            return redirect('admin_nguoi_dung_list')
    else:
        form = QuanLyNguoiDungForm(instance=user_obj)
    return render(request, 'admin_panel/nguoi_dung_edit.html', {'form': form, 'user_obj': user_obj})


@admin_required
def admin_nhat_ky(request):
    """Nhật ký hệ thống"""
    logs = NhatKyHeThong.objects.select_related('nguoiDung').order_by('-thoiGian')[:100]
    return render(request, 'admin_panel/nhat_ky.html', {'logs': logs})


@admin_required
def admin_nhuan_but(request):
    """Báo cáo nhuận bút cho phóng viên"""
    phong_viens = NguoiDung.objects.filter(vaiTro='Phóng viên')
    data = []
    
    DON_GIA_BAI = 100000  # 100,000đ / bài xuất bản
    DON_GIA_VIEW = 50     # 50đ / view
    
    for pv in phong_viens:
        articles = BaiViet.objects.filter(phongVien=pv, trangThai='Đã xuất bản')
        so_bai = articles.count()
        tong_view = articles.aggregate(total=Sum('luotXem'))['total'] or 0
        
        tien_bai = so_bai * DON_GIA_BAI
        tien_view = tong_view * DON_GIA_VIEW
        tong_tien = tien_bai + tien_view
        
        data.append({
            'phong_vien': pv,
            'so_bai': so_bai,
            'tong_view': tong_view,
            'tien_bai': tien_bai,
            'tien_view': tien_view,
            'tong_tien': tong_tien
        })
        
    data.sort(key=lambda x: x['tong_tien'], reverse=True)
    
    return render(request, 'admin_panel/nhuan_but.html', {
        'data': data,
        'DON_GIA_BAI': DON_GIA_BAI,
        'DON_GIA_VIEW': DON_GIA_VIEW,
    })


# ============================================================
# VNPAY PAYMENT
# ============================================================

@login_required
def nang_cap_premium(request):
    """Trang thông tin nâng cấp gói Premium"""
    if request.user.is_premium_user:
        messages.info(request, "Tài khoản của bạn đã là Premium.")
        return redirect('ho_so')
    return render(request, 'public/nang_cap.html')


@login_required
def thanh_toan_vnpay(request):
    """Tạo URL thanh toán VNPay"""
    order_id = datetime.now().strftime('%Y%m%d%H%M%S')
    amount = 100000  # 100k VND
    
    # Save transaction
    from .models import LichSuGiaoDich
    LichSuGiaoDich.objects.create(
        maGiaoDich=order_id,
        nguoiDung=request.user,
        soTien=amount
    )

    ipaddr = request.META.get('REMOTE_ADDR', '127.0.0.1')
    
    vnp = vnpay()
    vnp.requestData['vnp_Version'] = '2.1.0'
    vnp.requestData['vnp_Command'] = 'pay'
    vnp.requestData['vnp_TmnCode'] = settings.VNPAY_TMN_CODE
    vnp.requestData['vnp_Amount'] = str(amount * 100)
    vnp.requestData['vnp_CurrCode'] = 'VND'
    vnp.requestData['vnp_TxnRef'] = order_id
    vnp.requestData['vnp_OrderInfo'] = f'Nang cap Premium cho {request.user.username}'
    vnp.requestData['vnp_OrderType'] = 'billpayment'
    vnp.requestData['vnp_Locale'] = 'vn'
    vnp.requestData['vnp_CreateDate'] = datetime.now().strftime('%Y%m%d%H%M%S')
    vnp.requestData['vnp_IpAddr'] = ipaddr
    vnp.requestData['vnp_ReturnUrl'] = settings.VNPAY_RETURN_URL
    
    vnpay_payment_url = vnp.get_payment_url(settings.VNPAY_PAYMENT_URL, settings.VNPAY_HASH_SECRET_KEY)
    return redirect(vnpay_payment_url)


@login_required
def vnpay_return(request):
    """Xử lý kết quả trả về từ VNPay"""
    inputData = request.GET
    if inputData:
        vnp = vnpay()
        vnp.responseData = inputData.dict()
        order_id = inputData.get('vnp_TxnRef')
        amount = int(inputData.get('vnp_Amount', 0)) / 100
        vnp_TransactionNo = inputData.get('vnp_TransactionNo')
        vnp_ResponseCode = inputData.get('vnp_ResponseCode')

        if vnp.validate_response(settings.VNPAY_HASH_SECRET_KEY):
            from .models import LichSuGiaoDich
            try:
                txn = LichSuGiaoDich.objects.get(maGiaoDich=order_id)
                if vnp_ResponseCode == "00":
                    txn.trangThai = LichSuGiaoDich.TrangThaiChoices.THANH_CONG
                    txn.maGD_VNPay = vnp_TransactionNo
                    txn.save()
                    
                    request.user.is_premium_user = True
                    request.user.save()
                    
                    messages.success(request, 'Thanh toán thành công! Chào mừng bạn đến với Gói Premium.')
                    return render(request, 'public/vnpay_result.html', {'title': "Kết quả thanh toán", 'result': "Thành công", 'order_id': order_id, 'amount': amount})
                else:
                    txn.trangThai = LichSuGiaoDich.TrangThaiChoices.THAT_BAI
                    txn.save()
                    messages.error(request, 'Thanh toán bị hủy hoặc không thành công.')
                    return render(request, 'public/vnpay_result.html', {'title': "Kết quả thanh toán", 'result': "Thất bại", 'order_id': order_id, 'amount': amount})
            except LichSuGiaoDich.DoesNotExist:
                messages.error(request, 'Không tìm thấy giao dịch.')
                return redirect('nang_cap_premium')
        else:
            messages.error(request, 'Sai chữ ký xác thực VNPay (Invalid Signature).')
            return redirect('nang_cap_premium')
    else:
        messages.error(request, 'Không có dữ liệu trả về.')
        return redirect('nang_cap_premium')



@bien_tap_required
def kich_hoat_rpa(request):
    """View cho phép Biên tập viên kích hoạt Bot cào tin tức thủ công"""
    import threading
    from django.core.management import call_command
    import io
    
    def run_rpa_safe():
        # Redirect stdout/stderr để tránh lỗi UnicodeEncodeError (CP1252) trên Windows khi chạy ngầm
        out = io.StringIO()
        try:
            call_command('run_rpa', stdout=out, stderr=out)
        except Exception as e:
            pass # Có thể log lỗi vào file nếu cần thiết

    try:
        # Sử dụng threading để chạy ngầm dưới nền thay vì Celery
        thread = threading.Thread(target=run_rpa_safe)
        thread.daemon = True
        thread.start()
        
        messages.success(request, 'Đã ra lệnh cho RPA Bot bắt đầu lấy tin tức mới nhất ở chế độ chạy ngầm. Giao diện sẽ không bị đơ nữa! Vui lòng đợi 1-2 phút và tải lại trang để xem bản nháp mới.')
    except Exception as e:
        messages.error(request, f'Lỗi khi khởi động RPA: {e}')
    
    return redirect('bt_dashboard')

