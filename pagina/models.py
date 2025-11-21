from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

from django.db import models



# --------------------
# Modelo Producto
# --------------------
class Producto(models.Model):
    nombre = models.CharField(max_length=200)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    categoria = models.CharField(max_length=50)
    imagen = models.ImageField(upload_to='productos/', blank=True, null=True)

    def __str__(self):
        return self.nombre

# --------------------
# Modelo CarritoItem
# --------------------
class CarritoItem(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(default=1)

    def subtotal(self):
        return self.producto.precio * self.cantidad

# --------------------
# Modelo Compra
# --------------------
class Compra(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    fecha = models.DateTimeField(default=timezone.now)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    numero_usuario = models.PositiveIntegerField(default=1)

    # Campos para checkout
    nombre_completo = models.CharField(max_length=200, default='')
    direccion = models.CharField(max_length=300, default='')
    ciudad = models.CharField(max_length=100, default='')
    codigo_postal = models.CharField(max_length=10, default='')
    telefono = models.CharField(max_length=20, default='')
    metodo_pago = models.CharField(max_length=20, default='')
    numero_tarjeta = models.CharField(max_length=16, default='')
    fecha_vencimiento = models.CharField(max_length=5, default='')
    cvv = models.CharField(max_length=3, default='')

    def save(self, *args, **kwargs):
        if not self.pk:
            ultima_compra = Compra.objects.filter(usuario=self.usuario).order_by('-numero_usuario').first()
            self.numero_usuario = 1 if not ultima_compra else ultima_compra.numero_usuario + 1
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Compra #{self.numero_usuario} - {self.usuario.username}"

# --------------------
# Modelo DetalleCompra
# --------------------
class DetalleCompra(models.Model):
    compra = models.ForeignKey(Compra, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey(Producto, on_delete=models.SET_NULL, null=True)
    cantidad = models.PositiveIntegerField()
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)

    def subtotal(self):
        return self.cantidad * self.precio_unitario
    
# --------------------
# Modelo favorito
# --------------------
class Favorito(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('usuario', 'producto')  # un usuario no puede repetir producto

  