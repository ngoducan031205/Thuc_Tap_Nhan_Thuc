from celery import shared_task
from .utils import add_watermark

@shared_task
def add_watermark_task(image_path):
    """
    Thêm watermark cho ảnh dưới dạng Background Task
    """
    add_watermark(image_path)


@shared_task
def run_rpa_task():
    """Task tự động chạy Bot RPA cào tin tức"""
    from django.core.management import call_command
    import logging
    logger = logging.getLogger(__name__)
    
    logger.info("Bắt đầu chạy RPA Bot qua Celery...")
    try:
        call_command('run_rpa')
        logger.info("Chạy RPA Bot thành công!")
        return "RPA Crawler Completed"
    except Exception as e:
        logger.error(f"Lỗi khi chạy RPA Bot: {e}")
        return f"RPA Error: {e}"
