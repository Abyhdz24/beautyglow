from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Al abrir la página, redirige al login
    path('', views.home_redirect, name='home_redirect'),

    # Página principal (index)
    path('index/', views.index, name='index'),

    # Otras secciones
    path('labios/', views.labios, name='labios'),
    path('ojos/', views.ojos, name='ojos'),
    path('rostro/', views.rostro, name='rostro'),
     




    # Autenticación
    path('login/', views.login_view, name='login'),
    path('registro/', views.registro_view, name='registro'),
    path('logout/', views.logout_view, name='logout'),

    # CRUD de usuarios
    path('usuarios/', views.listar_usuarios, name='listar_usuarios'),
    path('usuarios/crear/', views.crear_usuario, name='crear_usuario'),
    path('usuarios/actualizar/<int:pk>/', views.actualizar_usuario, name='actualizar_usuario'),
    path('usuarios/eliminar/<int:pk>/', views.eliminar_usuario, name='eliminar_usuario'),

    # Carrito
    path('carrito/', views.carrito, name='carrito'),
    path('carrito/comprar/', views.comprar, name='comprar'),
    path('carrito/vaciar/', views.vaciar_carrito, name='vaciar_carrito'),
    path('carrito/aumentar/<int:producto_id>/', views.aumentar_producto, name='aumentar_producto'),
    path('carrito/disminuir/<int:producto_id>/', views.disminuir_producto, name='disminuir_producto'),
    path('carrito/eliminar/<int:producto_id>/', views.eliminar_producto, name='eliminar_producto'),
    path('carrito/agregar/<int:producto_id>/', views.agregar_al_carrito, name='agregar_al_carrito'),
    path('carrito/ticket/<int:compra_id>/', views.generar_ticket_pdf, name='generar_ticket_pdf'),
    path('carrito/checkout/', views.checkout, name='checkout'),

    # Historial de compras
    path('historial/', views.historial_compras, name='historial_compras'),
    
     
    path('favoritos/', views.ver_favoritos, name='favoritos'),
    path('favoritos/agregar/<int:producto_id>/', views.agregar_favorito, name='agregar_favorito'),


    
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
