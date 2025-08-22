from django.apps import AppConfig


class MotorsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'motors'

    def ready(self):
        # Import signal handlers to register them
        from . import signals  # noqa: F401