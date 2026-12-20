from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Avg, Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BookForm, MovieForm, ReviewForm
from .models import Book, Genre, Movie, Review


def staff_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return wrapper


def home(request):
    genre_slug = request.GET.get("genre", "").strip()
    q = request.GET.get("q", "").strip()

    movies_qs = Movie.objects.prefetch_related("genres").annotate(
        avg_rating=Avg("reviews__rating")
    )

    books_qs = Book.objects.prefetch_related("genres").annotate(
        avg_rating=Avg("reviews__rating")
    )

    if genre_slug:
        movies_qs = movies_qs.filter(
            genres__slug=genre_slug
        ).distinct()

        books_qs = books_qs.filter(
            genres__slug=genre_slug
        ).distinct()

    if q:
        movies_qs = movies_qs.filter(
            Q(title__icontains=q) |
            Q(description__icontains=q)
        )

        books_qs = books_qs.filter(
            Q(title__icontains=q) |
            Q(author__icontains=q) |
            Q(description__icontains=q)
        )

    movies_page = Paginator(movies_qs, 10).get_page(
        request.GET.get("movies_page")
    )

    books_page = Paginator(books_qs, 10).get_page(
        request.GET.get("books_page")
    )

    return render(
        request,
        "catalog/home.html",
        {
            "genres": Genre.objects.all(),
            "movies": movies_page,
            "books": books_page,
            "active_genre": genre_slug,
            "q": q,
        },
    )


def movie_detail(request, pk):
    movie = get_object_or_404(
        Movie.objects.prefetch_related("genres"),
        pk=pk,
    )

    reviews_qs = movie.reviews.select_related("author")

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())

        with transaction.atomic():
            locked_movie = Movie.objects.select_for_update().get(
                pk=movie.pk
            )

            review = Review(
                author=request.user,
                movie=locked_movie,
            )

            form = ReviewForm(
                request.POST,
                instance=review,
                user=request.user,
            )

            if form.is_valid():
                form.save()
                messages.success(request, "Отзыв добавлен.")
                return redirect(
                    "catalog:movie_detail",
                    pk=movie.pk,
                )
    else:
        review = Review(
            author=request.user if request.user.is_authenticated else None,
            movie=movie,
        )

        form = ReviewForm(
            instance=review,
            user=request.user if request.user.is_authenticated else None,
        )

    reviews_page = Paginator(reviews_qs, 10).get_page(
        request.GET.get("page")
    )

    return render(
        request,
        "catalog/detail.html",
        {
            "item": movie,
            "item_type": "movie",
            "reviews": reviews_page,
            "avg_rating": reviews_qs.aggregate(
                avg=Avg("rating")
            )["avg"],
            "form": form,
        },
    )


def book_detail(request, pk):
    book = get_object_or_404(
        Book.objects.prefetch_related("genres"),
        pk=pk,
    )

    reviews_qs = book.reviews.select_related("author")

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())

        with transaction.atomic():
            locked_book = Book.objects.select_for_update().get(
                pk=book.pk
            )

            review = Review(
                author=request.user,
                book=locked_book,
            )

            form = ReviewForm(
                request.POST,
                instance=review,
                user=request.user,
            )

            if form.is_valid():
                form.save()
                messages.success(request, "Отзыв добавлен.")
                return redirect(
                    "catalog:book_detail",
                    pk=book.pk,
                )
    else:
        review = Review(
            author=request.user if request.user.is_authenticated else None,
            book=book,
        )

        form = ReviewForm(
            instance=review,
            user=request.user if request.user.is_authenticated else None,
        )

    reviews_page = Paginator(reviews_qs, 10).get_page(
        request.GET.get("page")
    )

    return render(
        request,
        "catalog/detail.html",
        {
            "item": book,
            "item_type": "book",
            "reviews": reviews_page,
            "avg_rating": reviews_qs.aggregate(
                avg=Avg("rating")
            )["avg"],
            "form": form,
        },
    )


@staff_required
def movie_create(request):
    form = MovieForm(request.POST or None, request.FILES or None)

    if request.method == "POST" and form.is_valid():
        movie = form.save()
        messages.success(request, "Фильм добавлен.")
        return redirect("catalog:movie_detail", pk=movie.pk)

    return render(
        request,
        "catalog/form.html",
        {
            "form": form,
            "title": "Добавление фильма",
            "cancel_url": "catalog:home",
        },
    )


@staff_required
def movie_update(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    form = MovieForm(
        request.POST or None,
        request.FILES or None,
        instance=movie,
    )

    if request.method == "POST" and form.is_valid():
        movie = form.save()
        messages.success(request, "Фильм обновлён.")
        return redirect("catalog:movie_detail", pk=movie.pk)

    return render(
        request,
        "catalog/form.html",
        {
            "form": form,
            "title": "Редактирование фильма",
            "item": movie,
            "cancel_url": "catalog:movie_detail",
        },
    )


@staff_required
def movie_delete(request, pk):
    movie = get_object_or_404(Movie, pk=pk)

    if request.method == "POST":
        movie.delete()
        messages.success(request, "Фильм удалён.")
        return redirect("catalog:home")

    return render(
        request,
        "catalog/confirm_delete.html",
        {
            "item": movie,
            "cancel_url": "catalog:movie_detail",
            "cancel_pk": movie.pk,
        },
    )


@staff_required
def book_create(request):
    form = BookForm(request.POST or None, request.FILES or None)

    if request.method == "POST" and form.is_valid():
        book = form.save()
        messages.success(request, "Книга добавлена.")
        return redirect("catalog:book_detail", pk=book.pk)

    return render(
        request,
        "catalog/form.html",
        {
            "form": form,
            "title": "Добавление книги",
            "cancel_url": "catalog:home",
        },
    )


@staff_required
def book_update(request, pk):
    book = get_object_or_404(Book, pk=pk)
    form = BookForm(
        request.POST or None,
        request.FILES or None,
        instance=book,
    )

    if request.method == "POST" and form.is_valid():
        book = form.save()
        messages.success(request, "Книга обновлена.")
        return redirect("catalog:book_detail", pk=book.pk)

    return render(
        request,
        "catalog/form.html",
        {
            "form": form,
            "title": "Редактирование книги",
            "item": book,
            "cancel_url": "catalog:book_detail",
        },
    )


@staff_required
def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk)

    if request.method == "POST":
        book.delete()
        messages.success(request, "Книга удалена.")
        return redirect("catalog:home")

    return render(
        request,
        "catalog/confirm_delete.html",
        {
            "item": book,
            "cancel_url": "catalog:book_detail",
            "cancel_pk": book.pk,
        },
    )


@login_required
def review_update(request, pk):
    review = get_object_or_404(
        Review.objects.select_related("movie", "book"),
        pk=pk,
    )

    if review.author_id != request.user.pk and not request.user.is_staff:
        raise PermissionDenied

    form = ReviewForm(
        request.POST or None,
        instance=review,
        user=request.user,
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Отзыв обновлён.")

        if review.movie_id:
            return redirect(
                "catalog:movie_detail",
                pk=review.movie_id,
            )

        return redirect(
            "catalog:book_detail",
            pk=review.book_id,
        )

    return render(
        request,
        "catalog/form.html",
        {
            "form": form,
            "title": "Редактирование отзыва",
            "item": review,
        },
    )


@login_required
def review_delete(request, pk):
    review = get_object_or_404(
        Review.objects.select_related("movie", "book"),
        pk=pk,
    )

    if review.author_id != request.user.pk and not request.user.is_staff:
        raise PermissionDenied

    if request.method == "POST":
        movie_id = review.movie_id
        book_id = review.book_id

        review.delete()
        messages.success(request, "Отзыв удалён.")

        if movie_id:
            return redirect("catalog:movie_detail", pk=movie_id)

        return redirect("catalog:book_detail", pk=book_id)

    return render(
        request,
        "catalog/confirm_delete.html",
        {
            "item": review,
            "title": "Удаление отзыва",
        },
    )