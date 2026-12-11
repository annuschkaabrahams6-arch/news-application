"""Django forms for registration, article management and subscriptions."""

from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import CustomUser, Article, Newsletter, Publisher


class RegisterForm(UserCreationForm):
    """Allow new users to register with a selected role."""

    email = forms.EmailField(required=True)
    role = forms.ChoiceField(
        choices=CustomUser.Role.choices,
        required=True,
        label="Account role",
    )

    class Meta:
        model = CustomUser
        fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "password1",
            "password2",
        ]

    def clean_email(self):
        """Reject email addresses already registered."""
        email = self.cleaned_data["email"].strip().lower()

        if CustomUser.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "An account with this email address already exists."
            )

        return email

    def save(self, commit=True):
        """Save the user with their selected role."""
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.role = self.cleaned_data["role"]

        if commit:
            user.save()

        return user


class PublisherForm(forms.ModelForm):
    """Allow authorised editors to manage publishers."""

    class Meta:
        model = Publisher
        fields = ["name", "editors", "journalists"]

        widgets = {
            "editors": forms.CheckboxSelectMultiple(),
            "journalists": forms.CheckboxSelectMultiple(),
        }

    def __init__(self, *args, **kwargs):
        """Restrict publisher members to their appropriate roles."""
        super().__init__(*args, **kwargs)

        self.fields["editors"].queryset = (
            CustomUser.objects.filter(
                role=CustomUser.Role.EDITOR
            )
        )

        self.fields["journalists"].queryset = (
            CustomUser.objects.filter(
                role=CustomUser.Role.JOURNALIST
            )
        )


class ArticleForm(forms.ModelForm):
    """Allow authorised users to manage articles."""

    class Meta:
        model = Article
        fields = ["title", "content", "publisher"]

        widgets = {
            "content": forms.Textarea(attrs={"rows": 8}),
        }

    def __init__(self, *args, user=None, **kwargs):
        """Restrict publisher selection according to user role."""
        super().__init__(*args, **kwargs)

        if user and user.role == CustomUser.Role.JOURNALIST:
            self.fields["publisher"].queryset = (
                Publisher.objects.filter(journalists=user)
            )

        elif user and user.role == CustomUser.Role.EDITOR:
            self.fields["publisher"].disabled = True


class NewsletterForm(forms.ModelForm):
    """Allow authorised users to manage newsletters."""

    class Meta:
        model = Newsletter
        fields = ["title", "description", "articles"]

        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
            "articles": forms.CheckboxSelectMultiple(),
        }

    def __init__(self, *args, **kwargs):
        """Allow only approved articles in newsletters."""
        super().__init__(*args, **kwargs)

        self.fields["articles"].queryset = (
            Article.objects.filter(approved=True)
        )


class SubscriptionForm(forms.ModelForm):
    """Allow readers to manage their subscriptions."""

    class Meta:
        model = CustomUser

        fields = [
            "subscribed_publishers",
            "subscribed_journalists",
        ]

        widgets = {
            "subscribed_publishers": forms.CheckboxSelectMultiple(),
            "subscribed_journalists": forms.CheckboxSelectMultiple(),
        }
