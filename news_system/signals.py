from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from .models import BaiViet, NguoiDung
import threading

def send_email_async(subject, plain_message, from_email, email_list, html_message):
    try:
        send_mail(
            subject,
            plain_message,
            from_email,
            email_list,
            html_message=html_message,
            fail_silently=False,
        )
    except Exception as e:
        pass # Ignore in async thread

@receiver(pre_save, sender=BaiViet)
def send_email_on_article_submitted(sender, instance, **kwargs):
    if not instance.pk:
        return
    try:
        old_instance = BaiViet.objects.get(pk=instance.pk)
    except BaiViet.DoesNotExist:
        return
    if old_instance.trangThai != instance.trangThai and instance.trangThai == BaiViet.TrangThaiChoices.CHO_DUYET:
        _trigger_review_email(instance)

def _trigger_review_email(article):
    try:
        recipients = NguoiDung.objects.filter(
            vaiTro__in=[NguoiDung.VaiTroChoices.ADMIN, NguoiDung.VaiTroChoices.BIEN_TAP]
        ).exclude(email='')

        email_list = [user.email for user in recipients if user.email]
        
        # Thêm mail của bạn vào để test luôn nhận được thư:
        if 'angoduc31@gmail.com' not in email_list:
            email_list.append('angoduc31@gmail.com')

        subject = f'[E-Magazine RPA] Bản thảo mới cần duyệt: {article.tieuDe}'
        author_name = article.phongVien.hoTen or article.phongVien.username
        category_name = article.chuyenMuc.tenChuyenMuc if article.chuyenMuc else "Không rõ"
        
        context = {
            'article': article,
            'author': author_name,
            'category': category_name,
            'url': f'http://127.0.0.1:8000/bien-tap/kiem-duyet/{article.maBaiViet}/'
        }
        
        html_message = render_to_string('email/thong_bao_duyet_bai.html', context)
        plain_message = strip_tags(html_message)
        
        email_thread = threading.Thread(
            target=send_email_async, 
            args=(subject, plain_message, settings.DEFAULT_FROM_EMAIL, email_list, html_message)
        )
        email_thread.start()
    except Exception as e:
        pass
