from django.contrib import admin
from .models import Book, Genre, Movie, Review


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ("title", "release_year", "created_at")
    list_filter = ("release_year", "genres")
    search_fields = ("title", "description")
    filter_horizontal = ("genres",)


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "publication_year", "created_at")
    list_filter = ("publication_year", "genres")
    search_fields = ("title", "author", "description")
    filter_horizontal = ("genres",)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("author", "movie", "book", "rating", "created_at")
    list_filter = ("rating", "created_at")
    search_fields = ("author__username", "body")