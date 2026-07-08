from django.apps import AppConfig


class NewsSystemConfig(AppConfig):
    name = 'news_system'

    def ready(self):
        import news_system.signals
