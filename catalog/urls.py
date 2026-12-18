from django.urls import path
from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.home, name="home"),
    path("movies/<int:pk>/", views.movie_detail, name="movie_detail"),
    path("books/<int:pk>/", views.book_detail, name="book_detail"),
    path("reviews/<int:pk>/delete/", views.review_delete, name="review_delete"),
]