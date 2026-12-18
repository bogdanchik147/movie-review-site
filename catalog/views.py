from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ReviewForm
from .models import Book, Genre, Movie, Review


def home(request):
    genre_slug = request.GET.get("genre")
    q = request.GET.get("q", "").strip()

    movies = Movie.objects.prefetch_related("genres").annotate(avg_rating=Avg("reviews__rating"))
    books = Book.objects.prefetch_related("genres").annotate(avg_rating=Avg("reviews__rating"))

    if genre_slug:
        movies = movies.filter(genres__slug=genre_slug)
        books = books.filter(genres__slug=genre_slug)
    if q:
        movies = movies.filter(title__icontains=q)
        books = books.filter(title__icontains=q)

    return render(
        request,
        "catalog/home.html",
        {
            "genres": Genre.objects.all(),
            "movies": movies,
            "books": books,
            "active_genre": genre_slug,
            "q": q,
        },
    )


def movie_detail(request, pk: int):
    movie = get_object_or_404(Movie.objects.prefetch_related("genres"), pk=pk)
    reviews = movie.reviews.select_related("author")
    form = ReviewForm()

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("login")
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.author = request.user
            review.movie = movie
            review.save()
            messages.success(request, "Отзыв добавлен.")
            return redirect("catalog:movie_detail", pk=movie.pk)

    return render(
        request,
        "catalog/detail.html",
        {
            "item": movie,
            "item_type": "movie",
            "reviews": reviews,
            "avg_rating": reviews.aggregate(avg=Avg("rating"))["avg"],
            "form": form,
        },
    )


def book_detail(request, pk: int):
    book = get_object_or_404(Book.objects.prefetch_related("genres"), pk=pk)
    reviews = book.reviews.select_related("author")
    form = ReviewForm()

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("login")
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.author = request.user
            review.book = book
            review.save()
            messages.success(request, "Отзыв добавлен.")
            return redirect("catalog:book_detail", pk=book.pk)

    return render(
        request,
        "catalog/detail.html",
        {
            "item": book,
            "item_type": "book",
            "reviews": reviews,
            "avg_rating": reviews.aggregate(avg=Avg("rating"))["avg"],
            "form": form,
        },
    )


@login_required
def review_delete(request, pk: int):
    review = get_object_or_404(Review, pk=pk)
    if request.method == "POST" and (review.author == request.user or request.user.is_staff):
        movie_id, book_id = review.movie_id, review.book_id
        review.delete()
        messages.success(request, "Отзыв удалён.")
        if movie_id:
            return redirect("catalog:movie_detail", pk=movie_id)
        return redirect("catalog:book_detail", pk=book_id)
    return redirect("catalog:home")