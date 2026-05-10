from django.apps import AppConfig


class AccountsConfig(AppConfig):
    name = 'accounts'
    default_auto_field = 'django.db.models.BigAutoField'

    def ready(self):
        # Registers signal handlers for profile creation on user registration.
        import accounts.signals  # noqa: F401
