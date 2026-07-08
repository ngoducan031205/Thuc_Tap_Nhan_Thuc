"""
Management command: Tạo dữ liệu demo cho hệ thống
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from news_system.models import (
    NguoiDung, ChuyenMuc, BaiViet, BinhLuan, TheTag, NhatKyHeThong
)


class Command(BaseCommand):
    help = 'Tạo dữ liệu demo cho hệ thống tin tức'

    def handle(self, *args, **options):
        self.stdout.write('Đang tạo dữ liệu demo...')

        # Tạo users
        admin_user, _ = NguoiDung.objects.get_or_create(
            username='admin', defaults={
                'hoTen': 'Quản trị viên', 'email': 'admin@tintuc24h.vn',
                'vaiTro': 'Admin', 'is_staff': True, 'is_superuser': True
            })
        admin_user.set_password('admin123')
        admin_user.save()

        editor, _ = NguoiDung.objects.get_or_create(
            username='bientap', defaults={
                'hoTen': 'Nguyễn Biên Tập', 'email': 'bientap@tintuc24h.vn',
                'vaiTro': 'Biên tập'
            })
        editor.set_password('bientap123')
        editor.save()

        journalist, _ = NguoiDung.objects.get_or_create(
            username='phongvien', defaults={
                'hoTen': 'Trần Phóng Viên', 'email': 'phongvien@tintuc24h.vn',
                'vaiTro': 'Phóng viên'
            })
        journalist.set_password('phongvien123')
        journalist.save()

        reader, _ = NguoiDung.objects.get_or_create(
            username='docgia', defaults={
                'hoTen': 'Lê Độc Giả', 'email': 'docgia@tintuc24h.vn',
                'vaiTro': 'Độc giả'
            })
        reader.set_password('docgia123')
        reader.save()

        # Chuyên mục
        cats_data = [
            ('Thời sự', 'Tin tức thời sự trong nước và quốc tế'),
            ('Công nghệ', 'Tin tức công nghệ, khoa học và đổi mới sáng tạo'),
            ('Kinh tế', 'Tin tức kinh tế, tài chính và thị trường'),
            ('Thể thao', 'Tin tức thể thao trong nước và quốc tế'),
            ('Giải trí', 'Tin tức giải trí, showbiz và văn hóa'),
            ('Giáo dục', 'Tin tức giáo dục, tuyển sinh và đào tạo'),
        ]
        cats = {}
        for name, desc in cats_data:
            cat, _ = ChuyenMuc.objects.get_or_create(tenChuyenMuc=name, defaults={'moTa': desc})
            cats[name] = cat

        # Tags
        tags_data = ['AI', 'Blockchain', 'StartUp', 'Chính trị', 'Bóng đá', 'Âm nhạc', 'Tuyển sinh', 'Chứng khoán']
        tags = {}
        for t in tags_data:
            tag, _ = TheTag.objects.get_or_create(tenThe=t)
            tags[t] = tag

        # Bài viết mẫu
        articles_data = [
            {
                'tieuDe': 'Trí tuệ nhân tạo và tương lai của ngành báo chí',
                'tomTat': 'AI đang thay đổi cách chúng ta sản xuất và tiêu thụ tin tức.',
                'noiDung': 'Trí tuệ nhân tạo (AI) đang tạo ra một cuộc cách mạng trong ngành báo chí và truyền thông. Từ việc tự động hóa quy trình sản xuất tin tức đến việc cá nhân hóa nội dung cho từng độc giả, AI đang mở ra những khả năng mới chưa từng có.\n\nCác tòa soạn lớn trên thế giới đã bắt đầu ứng dụng AI vào quy trình làm việc hàng ngày. Từ việc phân tích dữ liệu, kiểm tra thông tin đến việc viết các bản tin ngắn, AI đang giúp các nhà báo làm việc hiệu quả hơn.\n\nTuy nhiên, bên cạnh những cơ hội, AI cũng đặt ra nhiều thách thức. Vấn đề đạo đức, quyền riêng tư và vai trò của con người trong quy trình sản xuất tin tức là những câu hỏi cần được giải đáp.',
                'chuyenMuc': 'Công nghệ', 'trangThai': 'Đã xuất bản', 'luotXem': 1520,
                'tags': ['AI'],
            },
            {
                'tieuDe': 'Thị trường chứng khoán Việt Nam bùng nổ trong quý I/2026',
                'tomTat': 'VN-Index vượt mốc 1.500 điểm lần đầu tiên trong lịch sử.',
                'noiDung': 'Thị trường chứng khoán Việt Nam đã có một khởi đầu ấn tượng trong năm 2026. VN-Index liên tục thiết lập các mức đỉnh mới, vượt qua ngưỡng tâm lý 1.500 điểm.\n\nTheo các chuyên gia phân tích, đà tăng trưởng được hỗ trợ bởi nhiều yếu tố tích cực bao gồm tăng trưởng GDP mạnh mẽ, dòng vốn ngoại quay trở lại và các chính sách hỗ trợ kinh tế từ Chính phủ.\n\nCác nhóm cổ phiếu dẫn dắt thị trường bao gồm ngân hàng, bất động sản và công nghệ. Nhiều doanh nghiệp công bố kết quả kinh doanh vượt kỳ vọng.',
                'chuyenMuc': 'Kinh tế', 'trangThai': 'Đã xuất bản', 'luotXem': 2340,
                'tags': ['Chứng khoán'],
            },
            {
                'tieuDe': 'Đội tuyển Việt Nam giành vé dự World Cup 2026',
                'tomTat': 'Chiến thắng lịch sử giúp bóng đá Việt Nam lần đầu góp mặt tại sân chơi lớn nhất.',
                'noiDung': 'Đội tuyển bóng đá Việt Nam đã làm nên lịch sử khi chính thức giành vé tham dự Vòng chung kết World Cup 2026. Đây là lần đầu tiên trong lịch sử bóng đá nước nhà đạt được thành tích này.\n\nHàng triệu người hâm mộ đã đổ ra đường ăn mừng chiến thắng. Huấn luyện viên và các cầu thủ đã nhận được sự chúc mừng nồng nhiệt từ lãnh đạo Đảng, Nhà nước.\n\nĐội tuyển sẽ nằm ở bảng đấu cùng với các đối thủ mạnh, nhưng tinh thần và quyết tâm của toàn đội hứa hẹn sẽ mang đến những trận đấu hấp dẫn.',
                'chuyenMuc': 'Thể thao', 'trangThai': 'Đã xuất bản', 'luotXem': 5600,
                'tags': ['Bóng đá'],
            },
            {
                'tieuDe': 'Kỳ thi tuyển sinh đại học 2026: Những điểm mới cần lưu ý',
                'tomTat': 'Bộ GD&ĐT công bố nhiều thay đổi quan trọng trong kỳ thi năm nay.',
                'noiDung': 'Kỳ thi tuyển sinh đại học năm 2026 sẽ có nhiều điểm mới quan trọng. Bộ Giáo dục và Đào tạo đã chính thức công bố phương án thi và xét tuyển.\n\nCác thí sinh cần lưu ý đặc biệt về thời gian đăng ký, cách thức nộp hồ sơ trực tuyến và các phương thức xét tuyển mới.',
                'chuyenMuc': 'Giáo dục', 'trangThai': 'Đã xuất bản', 'luotXem': 890,
                'tags': ['Tuyển sinh'],
            },
            {
                'tieuDe': 'Festival âm nhạc quốc tế Hà Nội 2026',
                'tomTat': 'Sự kiện âm nhạc lớn nhất trong năm quy tụ nhiều nghệ sĩ hàng đầu.',
                'noiDung': 'Festival âm nhạc quốc tế Hà Nội 2026 sẽ diễn ra vào tháng 6 tới tại Khu đô thị mới Thủ Thiêm. Sự kiện quy tụ hơn 50 nghệ sĩ trong nước và quốc tế.',
                'chuyenMuc': 'Giải trí', 'trangThai': 'Chờ duyệt', 'luotXem': 0,
                'tags': ['Âm nhạc'],
            },
            {
                'tieuDe': 'Blockchain và ứng dụng trong quản lý chuỗi cung ứng',
                'tomTat': 'Công nghệ blockchain đang được áp dụng rộng rãi trong nhiều lĩnh vực.',
                'noiDung': 'Blockchain không chỉ dừng lại ở lĩnh vực tiền điện tử. Công nghệ này đang được ứng dụng mạnh mẽ trong quản lý chuỗi cung ứng, y tế và giáo dục.\n\nNhiều doanh nghiệp Việt Nam đã bắt đầu triển khai blockchain để tăng tính minh bạch và hiệu quả trong hoạt động kinh doanh.',
                'chuyenMuc': 'Công nghệ', 'trangThai': 'Soạn thảo', 'luotXem': 0,
                'tags': ['Blockchain', 'StartUp'],
            },
        ]

        now = timezone.now()
        for i, data in enumerate(articles_data):
            article, created = BaiViet.objects.get_or_create(
                tieuDe=data['tieuDe'],
                defaults={
                    'chuyenMuc': cats[data['chuyenMuc']],
                    'tomTat': data['tomTat'],
                    'noiDung': data['noiDung'],
                    'trangThai': data['trangThai'],
                    'luotXem': data['luotXem'],
                    'phongVien': journalist,
                    'bienTapVien': editor if data['trangThai'] == 'Đã xuất bản' else None,
                    'ngayXuatBan': now - timezone.timedelta(days=i) if data['trangThai'] == 'Đã xuất bản' else None,
                }
            )
            if created:
                for tag_name in data.get('tags', []):
                    if tag_name in tags:
                        article.tags.add(tags[tag_name])

        # Bình luận mẫu
        published = BaiViet.objects.filter(trangThai='Đã xuất bản')
        if published.exists():
            first_article = published.first()
            BinhLuan.objects.get_or_create(
                baiViet=first_article, nguoiDung=reader,
                noiDung='Bài viết rất hay và bổ ích!',
                defaults={'daKiemDuyet': True}
            )
            BinhLuan.objects.get_or_create(
                baiViet=first_article, nguoiDung=reader,
                noiDung='Cảm ơn tác giả đã chia sẻ thông tin!',
                defaults={'daKiemDuyet': False}
            )

        # Log
        NhatKyHeThong.objects.get_or_create(
            nguoiDung=admin_user, hanhDong='Khởi tạo dữ liệu demo hệ thống'
        )

        self.stdout.write(self.style.SUCCESS('✅ Tạo dữ liệu demo thành công!'))
        self.stdout.write('')
        self.stdout.write('=== TÀI KHOẢN DEMO ===')
        self.stdout.write('Admin:      admin / admin123')
        self.stdout.write('Biên tập:   bientap / bientap123')
        self.stdout.write('Phóng viên: phongvien / phongvien123')
        self.stdout.write('Độc giả:    docgia / docgia123')
