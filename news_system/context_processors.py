"""
Context processors cho toàn bộ hệ thống
"""

from .models import ChuyenMuc


def global_context(request):
    """Cung cấp dữ liệu chung cho tất cả template"""
    context = {
        'all_chuyen_mucs': ChuyenMuc.objects.all(),
    }
    if request.user.is_authenticated:
        from .models import ThongBao
        context['unread_notifications_count'] = ThongBao.objects.filter(nguoiDung=request.user, daDoc=False).count()
        context['recent_notifications'] = ThongBao.objects.filter(nguoiDung=request.user)[:5]
    return context
