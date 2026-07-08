"""
Models cho Hệ thống Tin tức & Tạp chí Điện tử
Chuyển đổi từ ERD và Sơ đồ Lược đồ CSDL
"""

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from ckeditor_uploader.fields import RichTextUploadingField
from simple_history.models import HistoricalRecords
from .utils import vi_slugify


class ChuyenMuc(models.Model):
    """Chuyên mục tin tức"""
    maChuyenMuc = models.AutoField(primary_key=True, verbose_name='Mã chuyên mục')
    tenChuyenMuc = models.CharField(max_length=100, verbose_name='Tên chuyên mục')
    moTa = models.TextField(max_length=500, blank=True, verbose_name='Mô tả')

    class Meta:
        verbose_name = 'Chuyên mục'
        verbose_name_plural = 'Chuyên mục'
        ordering = ['tenChuyenMuc']

    def __str__(self):
        return self.tenChuyenMuc


class NguoiDung(AbstractUser):
    """Người dùng hệ thống - Custom User Model"""
    
    class VaiTroChoices(models.TextChoices):
        DOC_GIA = 'Độc giả', 'Độc giả'
        PHONG_VIEN = 'Phóng viên', 'Phóng viên'
        BIEN_TAP = 'Biên tập', 'Biên tập'
        ADMIN = 'Admin', 'Admin'

    maNguoiDung = models.AutoField(primary_key=True, verbose_name='Mã người dùng')
    hoTen = models.CharField(max_length=100, verbose_name='Họ tên', blank=True)
    vaiTro = models.CharField(
        max_length=50,
        choices=VaiTroChoices.choices,
        default=VaiTroChoices.DOC_GIA,
        verbose_name='Vai trò'
    )
    is_premium_user = models.BooleanField(default=False, verbose_name='Tài khoản Premium')

    class Meta:
        verbose_name = 'Người dùng'
        verbose_name_plural = 'Người dùng'

    def __str__(self):
        return self.hoTen or self.username


class TheTag(models.Model):
    """Thẻ tag cho bài viết"""
    maThe = models.AutoField(primary_key=True, verbose_name='Mã thẻ')
    tenThe = models.CharField(max_length=50, verbose_name='Tên thẻ')

    class Meta:
        verbose_name = 'Thẻ Tag'
        verbose_name_plural = 'Thẻ Tag'

    def __str__(self):
        return self.tenThe


class BaiViet(models.Model):
    """Bài viết"""
    
    class TrangThaiChoices(models.TextChoices):
        SOAN_THAO = 'Soạn thảo', 'Soạn thảo'
        CHO_DUYET = 'Chờ duyệt', 'Chờ duyệt'
        DA_XUAT_BAN = 'Đã xuất bản', 'Đã xuất bản'

    maBaiViet = models.AutoField(primary_key=True, verbose_name='Mã bài viết')
    chuyenMuc = models.ForeignKey(
        ChuyenMuc,
        on_delete=models.CASCADE,
        db_column='maChuyenMuc',
        verbose_name='Chuyên mục',
        related_name='bai_viets'
    )
    tieuDe = models.CharField(max_length=255, verbose_name='Tiêu đề')
    slug = models.SlugField(max_length=255, unique=True, blank=True, null=True, verbose_name='Slug')
    noiDung = RichTextUploadingField(verbose_name='Nội dung')
    tomTat = models.TextField(max_length=500, blank=True, verbose_name='Tóm tắt')
    is_premium = models.BooleanField(default=False, verbose_name='Bài viết Premium')
    ngayTao = models.DateTimeField(auto_now_add=True, verbose_name='Ngày tạo')
    ngayXuatBan = models.DateTimeField(
        blank=True, null=True, verbose_name='Ngày xuất bản'
    )
    trangThai = models.CharField(
        max_length=50,
        choices=TrangThaiChoices.choices,
        default=TrangThaiChoices.SOAN_THAO,
        verbose_name='Trạng thái'
    )
    luotXem = models.IntegerField(default=0, verbose_name='Lượt xem')
    phongVien = models.ForeignKey(
        NguoiDung,
        on_delete=models.CASCADE,
        db_column='maNguoiDung_PV',
        verbose_name='Phóng viên',
        related_name='bai_viet_phong_vien'
    )
    bienTapVien = models.ForeignKey(
        NguoiDung,
        on_delete=models.SET_NULL,
        blank=True, null=True,
        db_column='maNguoiDung_BT',
        verbose_name='Biên tập viên',
        related_name='bai_viet_bien_tap'
    )
    tags = models.ManyToManyField(TheTag, blank=True, verbose_name='Thẻ tag', related_name='bai_viets')
    anhDaiDien = models.ImageField(
        upload_to='articles/', blank=True, null=True,
        verbose_name='Ảnh đại diện'
    )
    history = HistoricalRecords()

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = vi_slugify(self.tieuDe)
            slug = base_slug
            counter = 1
            while BaiViet.objects.filter(slug=slug).exists():
                slug = f'{base_slug}-{counter}'
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = 'Bài viết'
        verbose_name_plural = 'Bài viết'
        ordering = ['-ngayTao']

    def __str__(self):
        return self.tieuDe

    @property
    def is_published(self):
        """Kiểm tra bài viết đã được xuất bản và hiển thị công khai"""
        if self.trangThai != self.TrangThaiChoices.DA_XUAT_BAN:
            return False
        if self.ngayXuatBan and self.ngayXuatBan > timezone.now():
            return False
        return True


class BinhLuan(models.Model):
    """Bình luận bài viết"""
    maBinhLuan = models.AutoField(primary_key=True, verbose_name='Mã bình luận')
    parent = models.ForeignKey(
        'self', null=True, blank=True, on_delete=models.CASCADE,
        related_name='replies', verbose_name='Bình luận cha'
    )
    baiViet = models.ForeignKey(
        BaiViet,
        on_delete=models.CASCADE,
        db_column='maBaiViet',
        verbose_name='Bài viết',
        related_name='binh_luans'
    )
    nguoiDung = models.ForeignKey(
        NguoiDung,
        on_delete=models.CASCADE,
        db_column='maNguoiDung',
        verbose_name='Người dùng',
        related_name='binh_luans'
    )
    noiDung = models.TextField(verbose_name='Nội dung')
    thoiGian = models.DateTimeField(auto_now_add=True, verbose_name='Thời gian')
    daKiemDuyet = models.BooleanField(default=False, verbose_name='Đã kiểm duyệt')

    class Meta:
        verbose_name = 'Bình luận'
        verbose_name_plural = 'Bình luận'
        ordering = ['-thoiGian']

    def __str__(self):
        return f'Bình luận #{self.maBinhLuan} - {self.baiViet.tieuDe[:30]}'


class TuLieuMedia(models.Model):
    """Tư liệu media đính kèm bài viết"""
    maMedia = models.AutoField(primary_key=True, verbose_name='Mã media')
    baiViet = models.ForeignKey(
        BaiViet,
        on_delete=models.CASCADE,
        db_column='maBaiViet',
        verbose_name='Bài viết',
        related_name='media_files'
    )
    tenFile = models.CharField(max_length=255, verbose_name='Tên file')
    loaiFile = models.CharField(max_length=50, verbose_name='Loại file')
    duongDan = models.FileField(upload_to='media_uploads/%Y/%m/', verbose_name='File đính kèm')

    class Meta:
        verbose_name = 'Tư liệu Media'
        verbose_name_plural = 'Tư liệu Media'

    def __str__(self):
        return self.tenFile


class NhatKyHeThong(models.Model):
    """Nhật ký hệ thống"""
    maLog = models.AutoField(primary_key=True, verbose_name='Mã log')
    nguoiDung = models.ForeignKey(
        NguoiDung,
        on_delete=models.CASCADE,
        db_column='maNguoiDung',
        verbose_name='Người dùng',
        related_name='nhat_ky_logs'
    )
    hanhDong = models.CharField(max_length=255, verbose_name='Hành động')
    thoiGian = models.DateTimeField(auto_now_add=True, verbose_name='Thời gian')

    class Meta:
        verbose_name = 'Nhật ký hệ thống'
        verbose_name_plural = 'Nhật ký hệ thống'
        ordering = ['-thoiGian']

    def __str__(self):
        return f'{self.nguoiDung} - {self.hanhDong}'


class BaiVietDaLuu(models.Model):
    """Bài viết đã lưu (Bookmark)"""
    maLuu = models.AutoField(primary_key=True, verbose_name='Mã lưu')
    nguoiDung = models.ForeignKey(NguoiDung, on_delete=models.CASCADE, related_name='bai_viet_da_luu', verbose_name='Người dùng')
    baiViet = models.ForeignKey(BaiViet, on_delete=models.CASCADE, related_name='nguoi_luu', verbose_name='Bài viết')
    thoiGian = models.DateTimeField(auto_now_add=True, verbose_name='Thời gian lưu')

    class Meta:
        verbose_name = 'Bài viết đã lưu'
        verbose_name_plural = 'Bài viết đã lưu'
        unique_together = ('nguoiDung', 'baiViet')
        ordering = ['-thoiGian']


class ThongBao(models.Model):
    """Thông báo cho người dùng"""
    maThongBao = models.AutoField(primary_key=True, verbose_name='Mã thông báo')
    nguoiDung = models.ForeignKey(NguoiDung, on_delete=models.CASCADE, related_name='thong_bao', verbose_name='Người nhận')
    noiDung = models.TextField(verbose_name='Nội dung thông báo')
    link = models.CharField(max_length=255, blank=True, verbose_name='Đường dẫn (URL)')
    daDoc = models.BooleanField(default=False, verbose_name='Đã đọc')
    thoiGian = models.DateTimeField(auto_now_add=True, verbose_name='Thời gian')

    class Meta:
        verbose_name = 'Thông báo'
        verbose_name_plural = 'Thông báo'
        ordering = ['-thoiGian']


class QuangCao(models.Model):
    """Quản lý Quảng cáo"""
    class ViTriChoices(models.TextChoices):
        HEADER = 'Header', 'Header'
        SIDEBAR = 'Sidebar', 'Sidebar'
        IN_ARTICLE = 'In-Article', 'Trong bài viết'

    tenChienDich = models.CharField(max_length=100, verbose_name='Tên chiến dịch')
    hinhAnh = models.ImageField(upload_to='ads/', verbose_name='Hình ảnh quảng cáo')
    link = models.URLField(verbose_name='Đường dẫn (URL)')
    viTri = models.CharField(max_length=50, choices=ViTriChoices.choices, verbose_name='Vị trí hiển thị')
    dangHoatDong = models.BooleanField(default=True, verbose_name='Đang hoạt động')
    ngayBatDau = models.DateTimeField(verbose_name='Ngày bắt đầu')
    ngayKetThuc = models.DateTimeField(verbose_name='Ngày kết thúc')

    class Meta:
        verbose_name = 'Quảng cáo'
        verbose_name_plural = 'Quảng cáo'
        ordering = ['-ngayBatDau']

    def __str__(self):
        return self.tenChienDich

class LichSuDoc(models.Model):
    """Lịch sử đọc bài viết"""
    nguoiDung = models.ForeignKey(NguoiDung, on_delete=models.CASCADE, related_name='lich_su_doc')
    baiViet = models.ForeignKey(BaiViet, on_delete=models.CASCADE, related_name='luot_doc_chi_tiet')
    thoiGian = models.DateTimeField(auto_now=True, verbose_name='Lần đọc cuối')

    class Meta:
        verbose_name = 'Lịch sử đọc'
        verbose_name_plural = 'Lịch sử đọc'
        unique_together = ('nguoiDung', 'baiViet')
        ordering = ['-thoiGian']

class ChuyenMucTheoDoi(models.Model):
    """Chuyên mục được người dùng theo dõi"""
    nguoiDung = models.ForeignKey(NguoiDung, on_delete=models.CASCADE, related_name='chuyen_muc_theo_doi')
    chuyenMuc = models.ForeignKey(ChuyenMuc, on_delete=models.CASCADE, related_name='nguoi_theo_doi')
    thoiGian = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Chuyên mục theo dõi'
        verbose_name_plural = 'Chuyên mục theo dõi'
        unique_together = ('nguoiDung', 'chuyenMuc')

class LichSuGiaoDich(models.Model):
    """Lịch sử thanh toán VNPay nâng cấp Premium"""
    class TrangThaiChoices(models.TextChoices):
        DANG_XU_LY = 'Đang xử lý', 'Đang xử lý'
        THANH_CONG = 'Thành công', 'Thành công'
        THAT_BAI = 'Thất bại', 'Thất bại'

    maGiaoDich = models.CharField(max_length=100, unique=True, verbose_name='Mã giao dịch (TxnRef)')
    nguoiDung = models.ForeignKey(NguoiDung, on_delete=models.CASCADE, related_name='giao_dich_vnpay')
    soTien = models.IntegerField(verbose_name='Số tiền (VND)')
    trangThai = models.CharField(max_length=50, choices=TrangThaiChoices.choices, default=TrangThaiChoices.DANG_XU_LY, verbose_name='Trạng thái')
    ngayGiaoDich = models.DateTimeField(auto_now_add=True, verbose_name='Ngày giao dịch')
    maGD_VNPay = models.CharField(max_length=100, blank=True, null=True, verbose_name='Mã GD trên VNPay')

    class Meta:
        verbose_name = 'Lịch sử Giao dịch'
        verbose_name_plural = 'Lịch sử Giao dịch'
        ordering = ['-ngayGiaoDich']

    def __str__(self):
        return f"{self.maGiaoDich} - {self.nguoiDung.username} - {self.trangThai}"
