from django.apps import AppConfig


class PaginaConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'pagina'

# tienda/apps.py
from django.apps import AppConfig

class TiendaConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'pagina'

    def ready(self):
        # Aquí importamos el archivo signals para que Django los reconozca
        import pagina.signals
