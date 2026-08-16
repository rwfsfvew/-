from django.shortcuts import render
from django.http import HttpResponse

def home_view(request):
    return render(request, 'home.html', {'active_page': 'home'})

def about_view(request):
    return render(request, 'about.html', {'active_page': 'about'})

def product_detail_view(request, id):
    return render(request, 'product.html', {'id': id})

def alphanumeric_view(request, token):
    return render(request, 'item.html', {'token': token})

def category_view(request, category_name):
    return render(request, 'category.html', {'category_name': category_name})

def user_profile_view(request, username):
    method = request.method
    path = request.path
    
    headers = []
    for key, value in request.META.items():
        if key.startswith('HTTP_'):
            headers.append(f"{key}: {value}")
            
    headers_string = "\n".join(headers)
    
    response_text = (
        f"Профиль пользователя: {username}\n"
        f"Метод запроса: {method}\n"
        f"Путь: {path}\n\n"
        f"Заголовки запроса:\n{headers_string}"
    )

    return HttpResponse(response_text, content_type="text/plain; charset=utf-8")