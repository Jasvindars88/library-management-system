# library_app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.book_list, name='book_list'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('borrow/<int:book_id>/', views.borrow_book, name='borrow_book'),
    path('my-borrows/', views.my_borrows, name='my_borrows'),
    path('return/<int:borrow_id>/', views.return_book, name='return_book'),
]