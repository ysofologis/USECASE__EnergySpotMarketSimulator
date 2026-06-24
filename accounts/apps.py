from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "accounts"
    verbose_name = "Users & Auth"

    def ready(self):
        # Patch Django 5.0.x Context.__copy__ for Python 3.14 compatibility.
        # In Python 3.14, ``copy.copy(super())`` returns a super proxy that
        # has no __dict__ and disallows attribute assignment, which breaks
        # the admin changelist (and any other template render that copies
        # the Context). The fix mirrors what Django 5.1+ does internally:
        # allocate a fresh instance of the same class and copy the dict.
        from django.template.context import Context

        def _context_copy(self):
            duplicate = self.__class__.__new__(self.__class__)
            duplicate.__dict__.update(self.__dict__)
            duplicate.dicts = self.dicts[:]
            return duplicate

        Context.__copy__ = _context_copy