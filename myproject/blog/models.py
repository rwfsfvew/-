from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse

class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Категория атауы")
    slug = models.SlugField(max_length=100, unique=True, verbose_name="Slug")

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категориялар"

    def __str__(self):
        return self.name


class Article(models.Model):
    title = models.CharField(max_length=200, verbose_name="Заголовок / Тақырып")
    content = models.TextField(verbose_name="Содержание / Мазмұны")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания / Жасалған уақыты")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления / Жаңартылған уақыты")
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='articles', verbose_name="Автор")
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='articles', verbose_name="Категория")
    image = models.ImageField(upload_to='articles/', null=True, blank=True, verbose_name="Изображение / Сурет")
    likes = models.ManyToManyField(User, related_name='liked_articles', blank=True, verbose_name="Лайктер")

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Статья / Мақала"
        verbose_name_plural = "Статьи / Мақалалар"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('blog:article_detail', kwargs={'pk': self.pk})

    def total_likes(self):
        return self.likes.count()


class Comment(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='comments', verbose_name="Статья")
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments', verbose_name="Автор")
    text = models.TextField(verbose_name="Текст комментария / Пікір матні")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания / Жасалған уақыты")

    class Meta:
        ordering = ['created_at']
        verbose_name = "Комментарий / Пікір"
        verbose_name_plural = "Комментарии / Пікірлер"

    def __str__(self):
        return f"{self.author.username}: {self.text[:30]}"


class ChatMessage(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='chat_messages')
    author_name = models.CharField(max_length=100, default='Гость')
    message = models.TextField(verbose_name='Сообщение')
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name='Время отправки')
    session_key = models.CharField(max_length=40, null=True, blank=True, verbose_name='ID сессии')
    is_deleted = models.BooleanField(default=False, verbose_name='Удалено (в архиве)')
    is_edited = models.BooleanField(default=False, verbose_name='Отредактировано')

    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        return f"{self.author_name}: {self.message[:30]}"

