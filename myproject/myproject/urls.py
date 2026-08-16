from django.contrib import admin
from django.urls import path, re_path, include
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home_view, name='home'),
    path('about/', views.about_view, name='about'),
    path('product/<int:id>/', views.product_detail_view, name='product_detail'),
    re_path(r'^item/(?P<token>[A-Za-z0-9]+)/$', views.alphanumeric_view, name='alphanumeric_detail'),
    path('catalog/category/<str:category_name>/', views.category_view, name='category_list'),
    path('user/<str:username>/', views.user_profile_view, name='user_profile'),
    path('blog/', include('blog.urls', namespace='blog')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
