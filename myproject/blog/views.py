from datetime import datetime
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.http import Http404, HttpResponseForbidden
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q

from .models import ChatMessage, Article, Comment, Category
from .forms import UserRegistrationForm, UserLoginForm, ChatMessageForm, ArticleForm, CommentForm


def update_session_activity(request):
    now_str = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
    if 'session_start_time' not in request.session:
        request.session['session_start_time'] = now_str
    request.session['last_activity'] = now_str
    if 'messages_sent_count' not in request.session:
        request.session['messages_sent_count'] = 0


def article_list_view(request):
    update_session_activity(request)
    category_slug = request.GET.get('category', '').strip()
    search_query = request.GET.get('search', request.GET.get('q', '')).strip()
    sort_option = request.GET.get('sort', 'newest').strip().lower()

    articles = Article.objects.select_related('author', 'category').prefetch_related('likes', 'comments').all()

    if category_slug and category_slug != 'all':
        articles = articles.filter(category__slug=category_slug)

    if search_query:
        articles = articles.filter(
            Q(title__icontains=search_query) |
            Q(content__icontains=search_query) |
            Q(author__username__icontains=search_query)
        )

    if sort_option == 'oldest':
        articles = articles.order_by('created_at')
    elif sort_option == 'title':
        articles = articles.order_by('title')
    else:
        articles = articles.order_by('-created_at')

    paginator = Paginator(articles, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = Category.objects.all()

    context = {
        'page_obj': page_obj,
        'articles': page_obj.object_list,
        'categories': categories,
        'current_category': category_slug,
        'current_sort': sort_option,
        'search_query': search_query,
        'total_count': paginator.count,
        'active_page': 'blog',
    }
    return render(request, 'blog/article_list.html', context)


def article_detail_view(request, pk):
    update_session_activity(request)
    article = get_object_or_404(Article.objects.select_related('author', 'category'), pk=pk)
    comments = article.comments.select_related('author').all()
    comment_form = CommentForm()

    is_liked = False
    if request.user.is_authenticated:
        is_liked = article.likes.filter(id=request.user.id).exists()

    context = {
        'article': article,
        'comments': comments,
        'comment_form': comment_form,
        'is_liked': is_liked,
        'active_page': 'blog',
    }
    return render(request, 'blog/article_detail.html', context)


@login_required
def article_create_view(request):
    update_session_activity(request)
    if request.method == 'POST':
        form = ArticleForm(request.POST, request.FILES)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user
            article.save()
            messages.success(request, "Мақала сәтті жарияланды!")
            return redirect('blog:article_detail', pk=article.pk)
        else:
            messages.error(request, "Формада қателіктер бар.")
    else:
        form = ArticleForm()

    context = {
        'form': form,
        'title': 'Жаңа мақала қосу',
        'button_text': 'Жариялау',
        'active_page': 'create_article',
    }
    return render(request, 'blog/article_form.html', context)


@login_required
def article_edit_view(request, pk):
    update_session_activity(request)
    article = get_object_or_404(Article, pk=pk)

    if article.author != request.user and not request.user.is_superuser:
        messages.error(request, "Сізде бұл мақаланы өңдеуге құқық жоқ!")
        return redirect('blog:article_detail', pk=article.pk)

    if request.method == 'POST':
        form = ArticleForm(request.POST, request.FILES, instance=article)
        if form.is_valid():
            form.save()
            messages.success(request, "Мақала сәтті жаңартылды!")
            return redirect('blog:article_detail', pk=article.pk)
        else:
            messages.error(request, "Формада қателіктер бар.")
    else:
        form = ArticleForm(instance=article)

    context = {
        'form': form,
        'article': article,
        'title': 'Мақаланы өңдеу',
        'button_text': 'Сақтау',
        'active_page': 'blog',
    }
    return render(request, 'blog/article_form.html', context)


@login_required
def article_delete_view(request, pk):
    update_session_activity(request)
    article = get_object_or_404(Article, pk=pk)

    if article.author != request.user and not request.user.is_superuser:
        messages.error(request, "Сізде бұл мақаланы жоюға құқық жоқ!")
        return redirect('blog:article_detail', pk=article.pk)

    if request.method == 'POST':
        article.delete()
        messages.success(request, "Мақала өшірілді!")
        return redirect('blog:article_list')

    context = {
        'article': article,
        'active_page': 'blog',
    }
    return render(request, 'blog/article_confirm_delete.html', context)


@login_required
def add_comment_view(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.article = article
            comment.author = request.user
            comment.save()
            messages.success(request, "Пікіріңіз қосылды!")
        else:
            messages.error(request, "Пікір бос болмауы керек.")
    return redirect('blog:article_detail', pk=pk)


@login_required
def article_like_view(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if article.likes.filter(id=request.user.id).exists():
        article.likes.remove(request.user)
        messages.info(request, "Лайк алынып тасталды.")
    else:
        article.likes.add(request.user)
        messages.success(request, "Сізге бұл мақала ұнады!")
    return redirect('blog:article_detail', pk=pk)


def news_list_view(request):
    update_session_activity(request)
    NEWS = [
        {
            'id': 1,
            'title': 'Жаңа веб-портал ресми түрде іске қосылды!',
            'category': 'Ресми',
            'date': '2026-07-28',
            'summary': 'Бүгін біздің Django негізіндегі жаңа веб-платформамыз пайдаланушыларға жол тартты.',
        },
        {
            'id': 2,
            'title': 'Django 6.0 нұсқасына жаңарту жүргізілді',
            'category': 'Технология',
            'date': '2026-07-26',
            'summary': 'Серверлік инфрақұрылым жаңартылып, сұраныстарды өңдеу жылдамдығы 30%-ға артты.',
        },
    ]
    context = {
        'news_list': NEWS,
        'active_page': 'news',
    }
    return render(request, 'blog/news_list.html', context)


def register_view(request):
    update_session_activity(request)
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Тіркелу сәтті өтті! Қош келдіңіз, {user.username}.")
            return redirect('blog:article_list')
        else:
            messages.error(request, "Тіркелу кезінде қателік орын алды.")
    else:
        form = UserRegistrationForm()

    context = {
        'form': form,
        'active_page': 'register',
    }
    return render(request, 'blog/register.html', context)


def login_view(request):
    update_session_activity(request)
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Жүйеге кіру сәтті өтті, {username}!")
                return redirect('blog:article_list')
            else:
                messages.error(request, "Логин немесе пароль қате.")
    else:
        form = UserLoginForm()

    context = {
        'form': form,
        'active_page': 'login',
    }
    return render(request, 'blog/login.html', context)


def logout_view(request):
    logout(request)
    messages.info(request, "Сіз жүйеден шықтыңыз.")
    return redirect('blog:article_list')


def chat_view(request):
    if not request.session.session_key:
        request.session.create()
    update_session_activity(request)

    if request.method == 'POST':
        form = ChatMessageForm(request.POST)
        if form.is_valid():
            chat_msg = form.save(commit=False)
            if request.user.is_authenticated:
                chat_msg.user = request.user
                chat_msg.author_name = request.user.username
            else:
                chat_msg.author_name = f"Қонақ ({request.session.session_key[:6]})"

            chat_msg.session_key = request.session.session_key
            chat_msg.save()
            messages.success(request, "Хабарлама сәтті жіберілді!")
            return redirect('blog:chat')
        else:
            messages.error(request, "Хабарлама бос болмауы керек.")
    else:
        form = ChatMessageForm()

    chat_messages = ChatMessage.objects.filter(is_deleted=False).order_by('timestamp')

    context = {
        'form': form,
        'chat_messages': chat_messages,
        'active_page': 'chat',
    }
    return render(request, 'blog/chat.html', context)


def edit_message_view(request, message_id):
    try:
        chat_msg = ChatMessage.objects.get(id=message_id)
        if request.method == 'POST':
            new_text = request.POST.get('message', '').strip()
            if new_text:
                chat_msg.message = new_text
                chat_msg.is_edited = True
                chat_msg.save()
                messages.success(request, "Сообщение отредактировано!")
    except ChatMessage.DoesNotExist:
        messages.error(request, "Хабарлама табылмады.")
    return redirect('blog:chat')


def delete_message_view(request, message_id):
    try:
        chat_msg = ChatMessage.objects.get(id=message_id)
        chat_msg.is_deleted = True
        chat_msg.save()
        messages.success(request, "Сообщение удалено!")
    except ChatMessage.DoesNotExist:
        messages.error(request, "Сообщение не найдено.")
    return redirect('blog:chat')


def restore_message_view(request, message_id):
    try:
        chat_msg = ChatMessage.objects.get(id=message_id)
        chat_msg.is_deleted = False
        chat_msg.save()
        messages.success(request, "Сообщение восстановлено!")
    except ChatMessage.DoesNotExist:
        messages.error(request, "Сообщение не найдено.")
    return redirect('blog:chat')
