from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Genre(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Movie(models.Model):
    title = models.CharField(max_length=255)
    release_year = models.PositiveSmallIntegerField()
    description = models.TextField(blank=True)
    genres = models.ManyToManyField(Genre, related_name="movies", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-release_year", "title"]

    def __str__(self) -> str:
        return f"{self.title} ({self.release_year})"


class Book(models.Model):
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    publication_year = models.PositiveSmallIntegerField()
    description = models.TextField(blank=True)
    genres = models.ManyToManyField(Genre, related_name="books", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["title"]

    def __str__(self) -> str:
        return f"{self.title} — {self.author}"


class Review(models.Model):
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reviews",
    )
    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name="reviews",
        null=True,
        blank=True,
    )
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name="reviews",
        null=True,
        blank=True,
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)]
    )
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=(
                    (models.Q(movie__isnull=False) & models.Q(book__isnull=True))
                    | (models.Q(movie__isnull=True) & models.Q(book__isnull=False))
                ),
                name="review_exactly_one_target",
            ),
            models.UniqueConstraint(
                fields=["author", "movie"],
                condition=models.Q(movie__isnull=False),
                name="unique_review_author_movie",
            ),
            models.UniqueConstraint(
                fields=["author", "book"],
                condition=models.Q(book__isnull=False),
                name="unique_review_author_book",
            ),
        ]

    def clean(self) -> None:
        if bool(self.movie_id) == bool(self.book_id):
            raise ValidationError("Отзыв должен относиться либо к фильму, либо к книге.")

    def __str__(self) -> str:
        target = self.movie or self.book
        return f"{self.author} -> {target} ({self.rating}/10)"