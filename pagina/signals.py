# tienda/signals.py
from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver
from .models import Producto, Favorito

@receiver(user_logged_in)
def transferir_favoritos_session(sender, user, request, **kwargs):
    """
    Cuando un invitado inicia sesión, los favoritos guardados en la sesión
    se transfieren a la base de datos del usuario.
    """
    session_favs = request.session.get('favoritos', [])
    for producto_id_str in session_favs:
        producto = Producto.objects.filter(id=int(producto_id_str)).first()
        if producto:
            Favorito.objects.get_or_create(usuario=user, producto=producto)
    # Limpiar los favoritos de la sesión
    request.session['favoritos'] = []
