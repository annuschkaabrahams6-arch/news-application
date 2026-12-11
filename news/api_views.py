"""REST API views for article access and approval logging."""

from django.db.models import Q
from django.shortcuts import get_object_or_404

from rest_framework import generics, permissions, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
    CustomUser,
    Article,
    Newsletter,
    ApprovedArticleLog,
)

from .serializers import (
    ArticleSerializer,
    NewsletterSerializer,
    ApprovedArticleSerializer,
)


class ArticlePermission(permissions.BasePermission):
    """Enforce article permissions according to user roles."""

    def has_permission(self, request, view):
        """Allow authenticated access with role-based restrictions."""
        user = request.user

        if not user.is_authenticated:
            return False

        if request.method in permissions.SAFE_METHODS:
            return True

        if request.method == "POST":
            return user.role == CustomUser.Role.JOURNALIST

        return (
            user.is_superuser
            or user.role in [
                CustomUser.Role.EDITOR,
                CustomUser.Role.JOURNALIST,
            ]
        )

    def has_object_permission(self, request, view, obj):
        """Restrict article modifications to authorised users."""
        user = request.user

        if user.is_superuser:
            return True

        if request.method in permissions.SAFE_METHODS:
            return (
                obj.approved
                or user.role == CustomUser.Role.EDITOR
                or obj.author == user
            )

        if user.role == CustomUser.Role.EDITOR:
            return True

        return (
            user.role == CustomUser.Role.JOURNALIST
            and obj.author == user
        )


class ArticleListAPI(generics.ListCreateAPIView):
    """List approved articles and accept journalist submissions."""

    serializer_class = ArticleSerializer
    permission_classes = [ArticlePermission]

    def get_queryset(self):
        """Return all approved articles regardless of subscriptions."""
        return Article.objects.filter(
            approved=True
        ).select_related("author", "publisher")

    def perform_create(self, serializer):
        """Create an unapproved article for the current journalist."""
        serializer.save(
            author=self.request.user,
            approved=False,
        )


class SubscribedArticleAPI(generics.ListAPIView):
    """Return approved articles matching reader subscriptions."""

    serializer_class = ArticleSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Filter approved articles by publisher or journalist."""
        user = self.request.user

        if user.role != CustomUser.Role.READER:
            raise PermissionDenied(
                "Only readers can access subscribed articles."
            )

        return Article.objects.filter(
            Q(
                publisher__in=user.subscribed_publishers.all()
            )
            | Q(
                author__in=user.subscribed_journalists.all()
            ),
            approved=True,
        ).select_related(
            "author", "publisher"
        ).distinct()


class ArticleDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete an individual article."""

    serializer_class = ArticleSerializer
    permission_classes = [ArticlePermission]

    def get_queryset(self):
        """Restrict access to articles according to user role."""
        user = self.request.user
        articles = Article.objects.all()

        if user.is_superuser or user.role == CustomUser.Role.EDITOR:
            return articles

        if user.role == CustomUser.Role.JOURNALIST:
            return articles.filter(
                Q(approved=True) | Q(author=user)
            )

        return articles.filter(approved=True)

    def perform_update(self, serializer):
        """Require renewed approval after a journalist edits an article."""
        if self.request.user.role == CustomUser.Role.JOURNALIST:
            serializer.save(approved=False)
        else:
            serializer.save()


class NewsletterListAPI(generics.ListAPIView):
    """Return available newsletters to authenticated users."""

    queryset = Newsletter.objects.all()
    serializer_class = NewsletterSerializer
    permission_classes = [permissions.IsAuthenticated]


class ApprovedArticleAPI(APIView):
    """Record approved articles through the internal API."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        """Allow editors to record an approved article."""
        if not (
            request.user.is_superuser
            or request.user.role == CustomUser.Role.EDITOR
        ):
            raise PermissionDenied(
                "Only editors can record approved articles."
            )

        serializer = ApprovedArticleSerializer(
            data=request.data
        )
        serializer.is_valid(raise_exception=True)

        article = get_object_or_404(
            Article,
            pk=serializer.validated_data["article_id"],
            approved=True,
        )

        log, created = ApprovedArticleLog.objects.get_or_create(
            article=article
        )

        return Response(
            {
                "message": "Approved article recorded successfully.",
                "article_id": article.pk,
                "title": article.title,
                "logged_at": log.logged_at,
            },
            status=(
                status.HTTP_201_CREATED
                if created
                else status.HTTP_200_OK
            ),
        )
