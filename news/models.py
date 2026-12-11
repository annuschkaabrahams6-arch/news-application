"""Database models for users, publishers, articles, newsletters and approval records."""

from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models


class CustomUser(AbstractUser):
    """Custom user with role-based access and subscriptions."""

    class Role(models.TextChoices):
        READER = 'reader', 'Reader'
        EDITOR = 'editor', 'Editor'
        JOURNALIST = 'journalist', 'Journalist'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.READER,
    )

    subscribed_publishers = models.ManyToManyField(
        'Publisher',
        blank=True,
        related_name='subscribers',
    )

    subscribed_journalists = models.ManyToManyField(
        'self',
        symmetrical=False,
        blank=True,
        related_name='journalist_subscribers',
        limit_choices_to={'role': 'journalist'},
    )

    def __str__(self):
        """Return a readable representation of this object."""
        return self.username


class Publisher(models.Model):
    """A publication with affiliated editors and journalists."""

    name = models.CharField(max_length=255)

    editors = models.ManyToManyField(
        CustomUser,
        related_name='edited_publishers',
        limit_choices_to={'role': 'editor'},
        blank=True,
    )

    journalists = models.ManyToManyField(
        CustomUser,
        related_name='journalist_publishers',
        limit_choices_to={'role': 'journalist'},
        blank=True,
    )

    def __str__(self):
        """Return a readable representation of this object."""
        return self.name


class Article(models.Model):
    """A news article awaiting or having received approval."""

    title = models.CharField(max_length=255)
    content = models.TextField()

    author = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='articles',
        limit_choices_to={'role': 'journalist'},
    )

    created_at = models.DateTimeField(auto_now_add=True)

    approved = models.BooleanField(default=False)

    publisher = models.ForeignKey(
        Publisher,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='articles',
    )

    class Meta:
        ordering = ['-created_at']

    def clean(self):
        """Validate the article author and publisher."""

        if self.author_id:
            if self.author.role != CustomUser.Role.JOURNALIST:
                raise ValidationError(
                    'Only journalists can author articles.'
                )

        if self.publisher_id and self.author_id:
            if not self.publisher.journalists.filter(
                pk=self.author_id
            ).exists():
                raise ValidationError(
                    'The author must belong to the publisher.'
                )

    def __str__(self):
        """Return a readable representation of this object."""
        return self.title


class Newsletter(models.Model):
    """A curated collection of news articles."""

    title = models.CharField(max_length=255)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    author = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='newsletters',
        limit_choices_to={'role': 'journalist'},
    )

    articles = models.ManyToManyField(
        Article,
        related_name='newsletters',
        blank=True,
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        """Return a readable representation of this object."""
        return self.title


class ApprovedArticleLog(models.Model):
    """Record approved articles received by the internal API."""

    article = models.OneToOneField(
        Article,
        on_delete=models.CASCADE,
        related_name='approval_log',
    )

    logged_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Return a readable representation of this object."""
        return self.article.title
