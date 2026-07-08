"""
Forms cho Hệ thống Tin tức
"""

from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from ckeditor_uploader.widgets import CKEditorUploadingWidget
from .models import NguoiDung, BaiViet, BinhLuan, ChuyenMuc, TuLieuMedia, TheTag


class DangKyForm(UserCreationForm):
    """Form đăng ký tài khoản mới"""
    
    class Meta:
        model = NguoiDung
        fields = ['username', 'email', 'hoTen']
        labels = {
            'username': 'Tên đăng nhập',
            'email': 'Email',
            'hoTen': 'Họ tên',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
            field.widget.attrs['placeholder'] = field.label or field_name

    def save(self, commit=True):
        user = super().save(commit=False)
        user.vaiTro = NguoiDung.VaiTroChoices.DOC_GIA
        if commit:
            user.save()
        return user


class DangNhapForm(AuthenticationForm):
    """Form đăng nhập"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Tên đăng nhập'
        })
        self.fields['password'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Mật khẩu'
        })


class HoSoForm(forms.ModelForm):
    """Form cập nhật hồ sơ cá nhân"""
    
    class Meta:
        model = NguoiDung
        fields = ['hoTen', 'email']
        labels = {
            'hoTen': 'Họ tên',
            'email': 'Email',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class BaiVietForm(forms.ModelForm):
    """Form tạo/sửa bài viết (Phóng viên)"""
    
    tags_text = forms.CharField(
        required=False,
        label='Thẻ tag',
        help_text='Nhập các tag, cách nhau bởi dấu phẩy',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'VD: Công nghệ, AI, Khoa học'
        })
    )

    class Meta:
        model = BaiViet
        fields = ['chuyenMuc', 'tieuDe', 'tomTat', 'noiDung', 'anhDaiDien']
        labels = {
            'chuyenMuc': 'Chuyên mục',
            'tieuDe': 'Tiêu đề',
            'tomTat': 'Tóm tắt',
            'noiDung': 'Nội dung',
            'anhDaiDien': 'Ảnh đại diện',
        }
        widgets = {
            'chuyenMuc': forms.Select(attrs={'class': 'form-select'}),
            'tieuDe': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nhập tiêu đề bài viết'}),
            'tomTat': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Tóm tắt ngắn gọn'}),
            'noiDung': CKEditorUploadingWidget(),
            'anhDaiDien': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }


class MediaUploadForm(forms.ModelForm):
    """Form upload tư liệu media"""
    
    class Meta:
        model = TuLieuMedia
        fields = ['tenFile', 'loaiFile', 'duongDan']
        labels = {
            'tenFile': 'Tên file',
            'loaiFile': 'Loại file',
            'duongDan': 'Chọn file',
        }
        widgets = {
            'tenFile': forms.TextInput(attrs={'class': 'form-control'}),
            'loaiFile': forms.Select(attrs={'class': 'form-select'}, choices=[
                ('image', 'Hình ảnh'),
                ('video', 'Video'),
                ('document', 'Tài liệu'),
                ('other', 'Khác'),
            ]),
            'duongDan': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }


class BinhLuanForm(forms.ModelForm):
    """Form viết bình luận"""
    
    class Meta:
        model = BinhLuan
        fields = ['noiDung']
        labels = {
            'noiDung': '',
        }
        widgets = {
            'noiDung': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Viết bình luận của bạn...'
            })
        }


class ChuyenMucForm(forms.ModelForm):
    """Form CRUD chuyên mục (Biên tập viên)"""
    
    class Meta:
        model = ChuyenMuc
        fields = ['tenChuyenMuc', 'moTa']
        labels = {
            'tenChuyenMuc': 'Tên chuyên mục',
            'moTa': 'Mô tả',
        }
        widgets = {
            'tenChuyenMuc': forms.TextInput(attrs={'class': 'form-control'}),
            'moTa': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class KiemDuyetForm(forms.Form):
    """Form kiểm duyệt bài viết (Biên tập viên)"""
    
    HANH_DONG_CHOICES = [
        ('xuat_ban', 'Xuất bản ngay'),
        ('len_lich', 'Lên lịch xuất bản'),
    ]
    
    hanhDong = forms.ChoiceField(
        choices=HANH_DONG_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        label='Hành động'
    )
    ngayXuatBan = forms.DateTimeField(
        required=False,
        label='Ngày xuất bản (nếu lên lịch)',
        widget=forms.DateTimeInput(attrs={
            'class': 'form-control',
            'type': 'datetime-local'
        })
    )
    ghiChu = forms.CharField(
        required=False,
        label='Ghi chú',
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3})
    )


class TimKiemForm(forms.Form):
    """Form tìm kiếm bài viết"""
    q = forms.CharField(
        label='',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Tìm kiếm bài viết...',
        })
    )


class QuanLyNguoiDungForm(forms.ModelForm):
    """Form quản lý người dùng (Admin)"""
    
    class Meta:
        model = NguoiDung
        fields = ['username', 'email', 'hoTen', 'vaiTro', 'is_active']
        labels = {
            'username': 'Tên đăng nhập',
            'email': 'Email',
            'hoTen': 'Họ tên',
            'vaiTro': 'Vai trò',
            'is_active': 'Kích hoạt',
        }
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'hoTen': forms.TextInput(attrs={'class': 'form-control'}),
            'vaiTro': forms.Select(attrs={'class': 'form-select'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
