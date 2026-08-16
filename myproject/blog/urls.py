from django.urls import path
from . import views

app_name = 'blog'

urlpatterns = [
    path('', views.article_list_view, name='article_list'),
    path('articles/', views.article_list_view, name='articles'),
    path('articles/create/', views.article_create_view, name='article_create'),
    path('articles/<int:pk>/', views.article_detail_view, name='article_detail'),
    path('articles/<int:pk>/edit/', views.article_edit_view, name='article_edit'),
    path('articles/<int:pk>/delete/', views.article_delete_view, name='article_delete'),
    path('articles/<int:pk>/like/', views.article_like_view, name='article_like'),
    path('articles/<int:pk>/comment/', views.add_comment_view, name='add_comment'),
    path('news/', views.news_list_view, name='news_list'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('chat/', views.chat_view, name='chat'),
    path('chat/edit/<int:message_id>/', views.edit_message_view, name='edit_message'),
    path('chat/delete/<int:message_id>/', views.delete_message_view, name='delete_message'),
    path('chat/restore/<int:message_id>/', views.restore_message_view, name='restore_message'),
]
