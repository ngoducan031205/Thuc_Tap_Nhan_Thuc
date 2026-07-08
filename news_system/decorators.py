"""
Decorators cho phân quyền
"""

from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def role_required(*roles):
    """Decorator kiểm tra vai trò người dùng"""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.warning(request, 'Vui lòng đăng nhập.')
                return redirect('dang_nhap')
            if request.user.vaiTro not in roles and not request.user.is_superuser:
                messages.error(request, 'Bạn không có quyền truy cập trang này.')
                return redirect('trang_chu')
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def phong_vien_required(view_func):
    return role_required('Phóng viên', 'Admin')(view_func)


def bien_tap_required(view_func):
    return role_required('Biên tập', 'Admin')(view_func)


def admin_required(view_func):
    return role_required('Admin')(view_func)
