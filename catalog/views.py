from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Avg, Q
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ReviewForm
from .models import Book, Genre, Movie, Review


def home(request):
    genre_slug = request.GET.get("genre", "").strip()
    q = request.GET.get("q", "").strip()

    movies_qs = Movie.objects.prefetch_related("genres").annotate(avg_rating=Avg("reviews__rating"))
    books_qs = Book.objects.prefetch_related("genres").annotate(avg_rating=Avg("reviews__rating"))

    if genre_slug:
        movies_qs = movies_qs.filter(genres__slug=genre_slug)
        books_qs = books_qs.filter(genres__slug=genre_slug)
    if q:
        movies_qs = movies_qs.filter(Q(title__icontains=q) | Q(description__icontains=q))
        books_qs = books_qs.filter(Q(title__icontains=q) | Q(author__icontains=q) | Q(description__icontains=q))

    movies_page = Paginator(movies_qs, 10).get_page(request.GET.get("movies_page"))
    books_page = Paginator(books_qs, 10).get_page(request.GET.get("books_page"))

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


def movie_detail(request, pk: int):
    movie = get_object_or_404(Movie.objects.prefetch_related("genres"), pk=pk)
    reviews_qs = movie.reviews.select_related("author")
    form = ReviewForm()

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("login")
        if Review.objects.filter(author=request.user, movie=movie).exists():
            messages.error(request, "Вы уже оставили отзыв на этот фильм.")
            return redirect("catalog:movie_detail", pk=movie.pk)
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.author = request.user
            review.movie = movie
            review.save()
            messages.success(request, "Отзыв добавлен.")
            return redirect("catalog:movie_detail", pk=movie.pk)

    reviews_page = Paginator(reviews_qs, 10).get_page(request.GET.get("page"))
    return render(
        request,
        "catalog/detail.html",
        {
            "item": movie,
            "item_type": "movie",
            "reviews": reviews_page,
            "avg_rating": reviews_qs.aggregate(avg=Avg("rating"))["avg"],
            "form": form,
        },
    )


def book_detail(request, pk: int):
    book = get_object_or_404(Book.objects.prefetch_related("genres"), pk=pk)
    reviews_qs = book.reviews.select_related("author")
    form = ReviewForm()

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("login")
        if Review.objects.filter(author=request.user, book=book).exists():
            messages.error(request, "Вы уже оставили отзыв на эту книгу.")
            return redirect("catalog:book_detail", pk=book.pk)
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.author = request.user
            review.book = book
            review.save()
            messages.success(request, "Отзыв добавлен.")
            return redirect("catalog:book_detail", pk=book.pk)

    reviews_page = Paginator(reviews_qs, 10).get_page(request.GET.get("page"))
    return render(
        request,
        "catalog/detail.html",
        {
            "item": book,
            "item_type": "book",
            "reviews": reviews_page,
            "avg_rating": reviews_qs.aggregate(avg=Avg("rating"))["avg"],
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