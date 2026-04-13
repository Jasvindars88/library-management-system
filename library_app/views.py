from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Book, Borrow
from .forms import RegisterForm

def register_view(request):
    if request.user.is_authenticated:
        return redirect('book_list')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('book_list')
    else:
        form = RegisterForm()
    return render(request, 'library_app/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('book_list')
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('book_list')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'library_app/login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def book_list(request):
    query = request.GET.get('q', '')
    books = Book.objects.filter(title__icontains=query) if query else Book.objects.all()
    return render(request, 'library_app/book_list.html', {'books': books, 'query': query})

@login_required
def borrow_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    already_borrowed = Borrow.objects.filter(
        user=request.user, book=book, status='borrowed'
    ).exists()
    if already_borrowed:
        messages.warning(request, 'You have already borrowed this book.')
        return redirect('book_list')
    if book.available_copies > 0:
        Borrow.objects.create(user=request.user, book=book)
        book.available_copies -= 1
        book.save()
        messages.success(request, f'You borrowed "{book.title}" successfully!')
    else:
        messages.error(request, 'No copies available right now.')
    return redirect('book_list')

@login_required
def my_borrows(request):
    borrows = Borrow.objects.filter(user=request.user).order_by('-borrow_date')
    return render(request, 'library_app/my_borrows.html', {'borrows': borrows})

@login_required
def return_book(request, borrow_id):
    borrow = get_object_or_404(Borrow, id=borrow_id, user=request.user)
    if borrow.status == 'borrowed':
        borrow.status = 'returned'
        borrow.return_date = timezone.now()
        borrow.save()
        borrow.book.available_copies += 1
        borrow.book.save()
        messages.success(request, f'You returned "{borrow.book.title}" successfully!')
    return redirect('my_borrows')