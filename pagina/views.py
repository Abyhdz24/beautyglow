from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from pagina.forms import CheckoutForm, RegistroForm, UsuarioForm
from .models import Producto, CarritoItem, Compra, DetalleCompra
from reportlab.pdfgen import canvas
from django.http import HttpResponse
from django.contrib.auth.models import User
from django.db import transaction


# --------------------
# PÁGINA PRINCIPAL
# --------------------
def index(request):
    return render(request, 'index.html')


# --------------------
# HOME / REDIRECCIÓN
# --------------------
def home_redirect(request):
    # Si el usuario ya está autenticado → index
    if request.user.is_authenticated:
        return redirect('index')
    else:
        # Si no ha iniciado sesión → login
        return redirect('login')



# --------------------
# REGISTRO
# --------------------
def registro_view(request):
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Registro exitoso. Ahora puedes iniciar sesión.")
            return redirect('login')
        else:
            messages.error(request, "Por favor corrige los errores del formulario.")
    else:
        form = RegistroForm()

    return render(request, 'registro.html', {'form': form})


# --------------------
# LOGOUT
# --------------------
@login_required
def logout_view(request):
    logout(request)
    return redirect('login')

# --------------------
# FUNCIONES CRUD USUARIOS
# --------------------
def es_admin(user):
    """Verifica que el usuario sea superusuario"""
    return user.is_superuser

@login_required
@user_passes_test(es_admin)
def listar_usuarios(request):
    """Lista todos los usuarios registrados"""
    usuarios = User.objects.all()
    return render(request, 'listar_usuarios.html', {'usuarios': usuarios})

@login_required
@user_passes_test(es_admin)
def crear_usuario(request):
    """Crea un nuevo usuario"""
    if request.method == 'POST':
        form = UsuarioForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Usuario creado con éxito')
            return redirect('listar_usuarios')
    else:
        form = UsuarioForm()
    return render(request, 'formulario_usuario.html', {'form': form, 'accion': 'Crear'})

@login_required
@user_passes_test(es_admin)
def actualizar_usuario(request, pk):
    """Actualiza la información de un usuario existente"""
    usuario = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        form = UsuarioForm(request.POST, instance=usuario)
        if form.is_valid():
            form.save()
            messages.success(request, 'Usuario actualizado con éxito')
            return redirect('listar_usuarios')
    else:
        form = UsuarioForm(instance=usuario)
    return render(request, 'formulario_usuario.html', {'form': form, 'accion': 'Editar'})

@login_required
@user_passes_test(es_admin)
def eliminar_usuario(request, pk):
    """Elimina un usuario existente"""
    usuario = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        usuario.delete()
        messages.success(request, 'Usuario eliminado con éxito')
        return redirect('listar_usuarios')
    return render(request, 'eliminar_usuario.html', {'usuario': usuario})



def labios(request):
    productos = Producto.objects.filter(categoria='labios')
    favoritos_ids = []
    if request.user.is_authenticated:
        favoritos_ids = Favorito.objects.filter(usuario=request.user).values_list('producto_id', flat=True)

    return render(request, 'labios.html', {
        'productos': productos,
        'favoritos_ids': favoritos_ids
    })



def ojos(request):
    productos = Producto.objects.filter(categoria='ojos')
    favoritos_ids = []
    if request.user.is_authenticated:
        favoritos_ids = Favorito.objects.filter(usuario=request.user).values_list('producto_id', flat=True)

    return render(request, 'ojos.html', {
        'productos': productos,
        'favoritos_ids': favoritos_ids
    })

def rostro(request):
    productos = Producto.objects.filter(categoria='rostro')
    favoritos_ids = []
    if request.user.is_authenticated:
        favoritos_ids = Favorito.objects.filter(usuario=request.user).values_list('producto_id', flat=True)

    return render(request, 'rostro.html', {
        'productos': productos,
        'favoritos_ids': favoritos_ids
    })


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import HttpResponse
from django.utils import timezone
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from io import BytesIO
from decimal import Decimal

from .models import Producto, CarritoItem, Compra, DetalleCompra

# --- Mostrar carrito ---
@login_required
def carrito(request):
    items = CarritoItem.objects.filter(usuario=request.user)
    total = sum([item.subtotal() for item in items])
    historial = Compra.objects.filter(usuario=request.user).order_by('-fecha')
    return render(request, 'carrito.html', {
        'items': items,
        'total': total,
        'historial': historial
    })


# --- Agregar producto ---
from django.shortcuts import redirect, get_object_or_404
from .models import Producto, CarritoItem

def agregar_al_carrito(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)

    # Si NO está autenticado → enviarlo al login
    if not request.user.is_authenticated:
        request.session['producto_pendiente'] = producto_id
        return redirect('login')

    # Si está autenticado → agregar directo al carrito
    carrito_item, creado = CarritoItem.objects.get_or_create(
        usuario=request.user,
        producto=producto,
        defaults={'cantidad': 1}
    )
    if not creado:
        carrito_item.cantidad += 1
        carrito_item.save()

    return redirect(request.META.get('HTTP_REFERER', 'index'))

# --- Aumentar cantidad ---
@login_required
def aumentar_producto(request, producto_id):
    item = get_object_or_404(CarritoItem, producto_id=producto_id, usuario=request.user)
    item.cantidad += 1
    item.save()
    return redirect('carrito')


# --- Disminuir cantidad ---
@login_required
def disminuir_producto(request, producto_id):
    item = get_object_or_404(CarritoItem, producto_id=producto_id, usuario=request.user)
    if item.cantidad > 1:
        item.cantidad -= 1
        item.save()
    else:
        item.delete()
    return redirect('carrito')


# --- Eliminar producto ---
@login_required
def eliminar_producto(request, producto_id):
    item = get_object_or_404(CarritoItem, producto_id=producto_id, usuario=request.user)
    item.delete()
    return redirect('carrito')


# --- Vaciar carrito ---
@login_required
def vaciar_carrito(request):
    CarritoItem.objects.filter(usuario=request.user).delete()
    return redirect('carrito')


# --- Comprar ---
@login_required
def comprar(request):
    items = CarritoItem.objects.filter(usuario=request.user)
    if not items.exists():
        messages.error(request, "No tienes productos en el carrito para comprar.")
        return redirect('carrito')

    total = sum([item.subtotal() for item in items])

    with transaction.atomic():
        # Crear la compra
        compra = Compra.objects.create(usuario=request.user, total=Decimal(total))

        # Crear los detalles de la compra
        for item in items:
            DetalleCompra.objects.create(
                compra=compra,
                producto=item.producto,
                cantidad=item.cantidad,
                precio_unitario=item.producto.precio
            )

        # Vaciar carrito
        items.delete()

    # Mensaje de éxito
    messages.success(request, "✅ ¡Compra realizada con éxito!")
    return redirect(f'/carrito/?ticket={compra.id}')


# --- Generar ticket PDF ---
from django.utils import timezone

from io import BytesIO
from decimal import Decimal
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase.pdfmetrics import stringWidth
from .models import Compra
@login_required
def generar_ticket_pdf(request, compra_id):
    compra = get_object_or_404(Compra, id=compra_id, usuario=request.user)
    detalles = compra.detalles.all()
    fecha_local = timezone.localtime(compra.fecha)

    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    y = height - 50

    # Encabezado
    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(width/2, y, f"Ticket de compra #{compra.numero_usuario}")
    y -= 30

    c.setFont("Helvetica", 12)
    c.drawString(50, y, f"Usuario: {compra.usuario.username}")
    c.drawString(400, y, f"Fecha: {fecha_local.strftime('%d/%m/%Y %H:%M:%S')}")
    y -= 25
    c.drawString(50, y, f"Nombre: {compra.nombre_completo}")
    y -= 20
    c.drawString(50, y, f"Dirección: {compra.direccion}, {compra.ciudad}, {compra.codigo_postal}")
    y -= 20
    c.drawString(50, y, f"Teléfono: {compra.telefono}")
    y -= 25
    c.drawString(50, y, f"Método de pago: {compra.metodo_pago}")
    if compra.numero_tarjeta:
        ultimos_4 = compra.numero_tarjeta[-4:]
        c.drawString(200, y, f"Tarjeta: **** **** **** {ultimos_4}")
    y -= 30

    c.drawString(50, y, "-"*80)
    y -= 20

    # Tabla de productos
    total_detalles = Decimal('0.00')
    for detalle in detalles:
        nombre_producto = detalle.producto.nombre
        max_width = 250  # ancho máximo para el nombre del producto
        lines = []

        # Dividir el nombre si es muy largo
        while stringWidth(nombre_producto, "Helvetica", 12) > max_width:
            cut = len(nombre_producto)
            for i in range(len(nombre_producto)):
                if stringWidth(nombre_producto[:i], "Helvetica", 12) > max_width:
                    cut = i - 1
                    break
            # buscar último espacio antes de cortar
            last_space = nombre_producto[:cut].rfind(" ")
            if last_space > 0:
                cut = last_space
            lines.append(nombre_producto[:cut])
            nombre_producto = nombre_producto[cut:].lstrip()
        lines.append(nombre_producto)

        # Dibujar cada línea
        for i, line in enumerate(lines):
            c.drawString(50, y, line)
            if i == 0:  # solo en la primera línea colocamos cantidad y subtotal
                c.drawString(300, y, f"x{detalle.cantidad}")
                c.drawRightString(550, y, f"${detalle.subtotal():.2f}")
            y -= 20
            if y < 100:
                c.showPage()
                y = height - 50

        total_detalles += detalle.subtotal()

    y -= 10
    c.drawString(50, y, "-"*80)
    y -= 20
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, f"Total: ${total_detalles:.2f}")

    # Guardar PDF
    c.showPage()
    c.save()
    buffer.seek(0)

    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="ticket_{compra.numero_usuario}.pdf"'
    return response

@login_required
def historial_compras(request):
    # Obtiene solo las compras del usuario logueado, ordenadas por fecha ascendente
    historial = Compra.objects.filter(usuario=request.user).order_by('fecha')

    # Asigna un número de compra secuencial solo para este usuario
    for idx, compra in enumerate(historial, start=1):
        compra.numero_usuario = idx

    # Invertimos para mostrar la más reciente primero
    historial = list(historial)[::-1]

    return render(request, 'historial_compras.html', {'historial': historial})

# views.py
def checkout(request):
    items = CarritoItem.objects.filter(usuario=request.user)
    if not items.exists():
        messages.error(request, "No tienes productos en el carrito.")
        return redirect('carrito')

    total = sum([item.subtotal() for item in items])

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                compra = form.save(commit=False)
                compra.usuario = request.user
                compra.total = Decimal(total)
                compra.save()

                for item in items:
                    DetalleCompra.objects.create(
                        compra=compra,
                        producto=item.producto,
                        cantidad=item.cantidad,
                        precio_unitario=item.producto.precio
                    )

                items.delete()

            messages.success(request, "✅ ¡Compra realizada con éxito!")
            return redirect(f'/carrito/?ticket={compra.id}')
    else:
        form = CheckoutForm()

    return render(request, 'checkout.html', {
    'form': form,
    'total': total,
    'carrito_items': items  # <-- esto es lo que faltaba
})




# views.py
from django.shortcuts import redirect, render, get_object_or_404
from .models import Producto, Favorito
from django.contrib.auth.decorators import login_required




from django.shortcuts import render, redirect, get_object_or_404
from .models import Producto, Favorito
from django.contrib.auth import login, authenticate
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Producto, CarritoItem, Favorito

# --- Agregar producto a favoritos ---
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from .models import Producto, Favorito

def agregar_favorito(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)

    if request.method != "POST":
        # Evitar GET accidental
        return redirect(request.META.get('HTTP_REFERER', 'index'))

    if request.user.is_authenticated:
        favorito, creado = Favorito.objects.get_or_create(usuario=request.user, producto=producto)
        if not creado:
            favorito.delete()  # toggle
        # opcional: mensaje
        # messages.success(request, "Favorito actualizado")
        return redirect(request.META.get('HTTP_REFERER', 'index'))
    else:
        # Invitado → guardar en sesión (lista de ids)
        favoritos_sesion = request.session.get('favoritos', [])

        # asegurar tipo entero
        pid = int(producto_id)
        if pid in favoritos_sesion:
            favoritos_sesion.remove(pid)  # toggle
        else:
            favoritos_sesion.append(pid)

        request.session['favoritos'] = favoritos_sesion

        # Redirigir a login para que haga login y luego se fusione allí
        # Puedes enviar next para que vuelva al mismo sitio tras login
        return redirect(f"{reverse('login')}?next={request.META.get('HTTP_REFERER', '/')}")

# no olvides importar reverse:
from django.urls import reverse

# --- Ver favoritos ---
def ver_favoritos(request):
    if request.user.is_authenticated:
        favoritos = Favorito.objects.filter(usuario=request.user)
        productos = [f.producto for f in favoritos]
        favoritos_ids = [f.producto.id for f in favoritos]
    else:
        favoritos_sesion = request.session.get('favoritos', [])
        productos = Producto.objects.filter(id__in=favoritos_sesion)
        favoritos_ids = favoritos_sesion

    return render(request, 'favoritos.html', {'productos': productos, 'favoritos_ids': favoritos_ids})


# --- Login con fusión de carrito y favoritos ---
from django.contrib.auth import authenticate, login
from .models import Favorito, Producto
from django.contrib.auth import authenticate, login
from django.shortcuts import resolve_url

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages
from pagina.models import Producto, CarritoItem   # IMPORTANTE

def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        next_url = request.POST.get("next")  # <-- para redirigir después de login

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            # ---------------------------------------
            # 🔥 AGREGAR PRODUCTO PENDIENTE AL CARRITO
            # ---------------------------------------
            producto_pendiente = request.session.get('producto_pendiente')

            if producto_pendiente:
                try:
                    producto = Producto.objects.get(id=producto_pendiente)

                    carrito_item, creado = CarritoItem.objects.get_or_create(
                        usuario=user,
                        producto=producto,
                        defaults={"cantidad": 1}
                    )
                    if not creado:
                        carrito_item.cantidad += 1
                        carrito_item.save()

                except Producto.DoesNotExist:
                    pass

                # Limpiar producto pendiente
                del request.session['producto_pendiente']

            # ---------------------------------------
            # 🔥 REDIRECCIÓN DESPUÉS DEL LOGEO
            # ---------------------------------------
            if next_url and next_url != "":
                return redirect(next_url)

            return redirect("index")

        else:
            messages.error(request, "Usuario o contraseña incorrectos.")
            return render(request, "login.html")

    # GET request
    return render(request, "login.html")
