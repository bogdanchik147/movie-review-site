
from django import forms

from .models import Book, Movie, Review


class MovieForm(forms.ModelForm):
    class Meta:
        model = Movie
        fields = (
            "title",
            "release_year",
            "description",
            "genres",
            "poster",
        )
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "release_year": forms.NumberInput(
                attrs={"class": "form-control", "min": 1}
            ),
            "description": forms.Textarea(
                attrs={"class": "form-control", "rows": 5}
            ),
            "genres": forms.SelectMultiple(
                attrs={"class": "form-select"}
            ),
            "poster": forms.ClearableFileInput(
                attrs={"class": "form-control"}
            ),
        }


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = (
            "title",
            "author",
            "publication_year",
            "description",
            "genres",
            "poster",
        )
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "author": forms.TextInput(attrs={"class": "form-control"}),
            "publication_year": forms.NumberInput(
                attrs={"class": "form-control", "min": 1}
            ),
            "description": forms.Textarea(
                attrs={"class": "form-control", "rows": 5}
            ),
            "genres": forms.SelectMultiple(
                attrs={"class": "form-select"}
            ),
            "poster": forms.ClearableFileInput(
                attrs={"class": "form-control"}
            ),
        }


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ("rating", "body")
        widgets = {
            "rating": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": 1,
                    "max": 10,
                }
            ),
            "body": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                }
            ),
        }

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()

        if self.user is None:
            self.user = self.instance.author

        if not self.user or not self.user.is_authenticated:
            raise forms.ValidationError(
                "Для отправки отзыва необходимо войти в аккаунт."
            )

        if self.instance.movie_id:
            target_filter = {"movie_id": self.instance.movie_id}
        elif self.instance.book_id:
            target_filter = {"book_id": self.instance.book_id}
        else:
            raise forms.ValidationError(
                "Отзыв должен относиться к фильму или книге."
            )

        duplicate = Review.objects.filter(
            author=self.user,
            **target_filter,
        ).exclude(pk=self.instance.pk)

        if duplicate.exists():
            raise forms.ValidationError(
                "Вы уже оставляли отзыв на этот объект."
            )

        return cleaned_data
