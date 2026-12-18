
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .forms import BookForm, MovieForm, ReviewForm
from .models import Book, Genre, Movie, Review


User = get_user_model()


class CatalogFormsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword123",
        )
        self.genre = Genre.objects.create(
            name="Фантастика",
            slug="fantastika",
        )

    def test_movie_form_valid(self):
        form = MovieForm(data={
            "title": "Интерстеллар",
            "release_year": 2014,
            "description": "Фантастический фильм",
            "genres": [self.genre.pk],
        })

        self.assertTrue(form.is_valid(), form.errors)

    def test_book_form_valid(self):
        form = BookForm(data={
            "title": "Дюна",
            "author": "Фрэнк Герберт",
            "publication_year": 1965,
            "description": "Фантастический роман",
            "genres": [self.genre.pk],
        })

        self.assertTrue(form.is_valid(), form.errors)

    def test_review_form_rejects_duplicate(self):
        movie = Movie.objects.create(
            title="Интерстеллар",
            release_year=2014,
        )
        Review.objects.create(
            author=self.user,
            movie=movie,
            rating=10,
            body="Первый отзыв",
        )

        review = Review(author=self.user, movie=movie)
        form = ReviewForm(
            data={
                "rating": 8,
                "body": "Второй отзыв",
            },
            instance=review,
            user=self.user,
        )

        self.assertFalse(form.is_valid())
        self.assertIn(
            "Вы уже оставляли отзыв на этот объект.",
            str(form.errors),
        )


class CatalogViewsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword123",
        )
        self.staff = User.objects.create_user(
            username="staffuser",
            password="testpassword123",
            is_staff=True,
        )
        self.movie = Movie.objects.create(
            title="Интерстеллар",
            release_year=2014,
        )
        self.book = Book.objects.create(
            title="Дюна",
            author="Фрэнк Герберт",
            publication_year=1965,
        )

    def test_anonymous_user_cannot_create_movie(self):
        response = self.client.post(
            reverse("catalog:movie_create"),
            {
                "title": "Новый фильм",
                "release_year": 2025,
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            Movie.objects.filter(title="Новый фильм").exists()
        )

    def test_regular_user_cannot_create_movie(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("catalog:movie_create"),
            {
                "title": "Новый фильм",
                "release_year": 2025,
            },
        )

        self.assertEqual(response.status_code, 403)

    def test_staff_can_create_movie(self):
        self.client.force_login(self.staff)

        response = self.client.post(
            reverse("catalog:movie_create"),
            {
                "title": "Новый фильм",
                "release_year": 2025,
                "description": "Описание",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Movie.objects.filter(title="Новый фильм").exists()
        )

    def test_staff_can_update_movie(self):
        self.client.force_login(self.staff)

        response = self.client.post(
            reverse("catalog:movie_update", kwargs={"pk": self.movie.pk}),
            {
                "title": "Интерстеллар обновлённый",
                "release_year": 2014,
                "description": "Новое описание",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.movie.refresh_from_db()
        self.assertEqual(self.movie.title, "Интерстеллар обновлённый")

    def test_staff_can_delete_movie(self):
        self.client.force_login(self.staff)

        response = self.client.post(
            reverse("catalog:movie_delete", kwargs={"pk": self.movie.pk})
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            Movie.objects.filter(pk=self.movie.pk).exists()
        )

    def test_staff_can_create_book(self):
        self.client.force_login(self.staff)

        response = self.client.post(
            reverse("catalog:book_create"),
            {
                "title": "Новая книга",
                "author": "Автор",
                "publication_year": 2020,
                "description": "Описание",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Book.objects.filter(title="Новая книга").exists()
        )

    def test_authenticated_user_can_create_review(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("catalog:movie_detail", kwargs={"pk": self.movie.pk}),
            {
                "rating": 9,
                "body": "Отличный фильм",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Review.objects.filter(
                author=self.user,
                movie=self.movie,
            ).exists()
        )

    def test_review_author_can_update_review(self):
        review = Review.objects.create(
            author=self.user,
            movie=self.movie,
            rating=8,
            body="Старый отзыв",
        )
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("catalog:review_update", kwargs={"pk": review.pk}),
            {
                "rating": 10,
                "body": "Обновлённый отзыв",
            },
        )

        self.assertEqual(response.status_code, 302)
        review.refresh_from_db()
        self.assertEqual(review.rating, 10)
        self.assertEqual(review.body, "Обновлённый отзыв")

    def test_another_user_cannot_update_review(self):
        review = Review.objects.create(
            author=self.user,
            movie=self.movie,
            rating=8,
            body="Отзыв",
        )
        another_user = User.objects.create_user(
            username="another",
            password="testpassword123",
        )
        self.client.force_login(another_user)

        response = self.client.post(
            reverse("catalog:review_update", kwargs={"pk": review.pk}),
            {
                "rating": 10,
                "body": "Чужое изменение",
            },
        )

        self.assertEqual(response.status_code, 403)

    def test_review_author_can_delete_review(self):
        review = Review.objects.create(
            author=self.user,
            movie=self.movie,
            rating=8,
            body="Отзыв",
        )
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("catalog:review_delete", kwargs={"pk": review.pk})
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            Review.objects.filter(pk=review.pk).exists()
        )
