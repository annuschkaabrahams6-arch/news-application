"""Automated tests for application functionality, permissions and API behaviour."""

from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse
from django.core import mail

from rest_framework.test import APIClient
from rest_framework.authtoken.models import Token

from .models import (
    CustomUser,
    Publisher,
    Article,
    ApprovedArticleLog,
)


class NewsApplicationTests(TestCase):

    def setUp(self):
        """Create test users, publishers and articles."""
        self.journalist = CustomUser.objects.create_user(
            username="journalist",
            password="TestPassword123!",
            role="journalist",
        )

        self.editor = CustomUser.objects.create_user(
            username="editor",
            password="TestPassword123!",
            role="editor",
        )

        self.reader = CustomUser.objects.create_user(
            username="reader",
            email="reader@example.com",
            password="TestPassword123!",
            role="reader",
        )

        self.publisher = Publisher.objects.create(
            name="Test Publisher"
        )

        self.publisher.journalists.add(self.journalist)
        self.publisher.editors.add(self.editor)

        self.reader.subscribed_publishers.add(
            self.publisher
        )

        self.article = Article.objects.create(
            title="Test Article",
            content="This is a test news article.",
            author=self.journalist,
            publisher=self.publisher,
            approved=False,
        )

        self.api_client = APIClient()

    def test_home_page(self):
        """Verify that the home page loads successfully."""
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)

    def test_reader_login(self):
        """Verify that readers can log in."""
        logged_in = self.client.login(
            username="reader",
            password="TestPassword123!",
        )
        self.assertTrue(logged_in)

    def test_reader_cannot_create_article(self):
        """Verify article creation restrictions for readers."""
        self.client.force_login(self.reader)

        response = self.client.get(
            reverse("article_create")
        )

        self.assertEqual(response.status_code, 403)

    def test_journalist_can_access_create_page(self):
        """Verify journalists can access article creation."""
        self.client.force_login(self.journalist)

        response = self.client.get(
            reverse("article_create")
        )

        self.assertEqual(response.status_code, 200)

    def test_reader_cannot_approve_article(self):
        """Verify readers cannot approve articles."""
        self.client.force_login(self.reader)

        response = self.client.post(
            reverse(
                "article_approve",
                args=[self.article.pk],
            )
        )

        self.assertEqual(response.status_code, 403)

        self.article.refresh_from_db()
        self.assertFalse(self.article.approved)

    @patch("news.views.requests.post")
    def test_editor_can_approve_article(self, mock_post):
        """Verify editors can approve articles and notify subscribers."""
        mock_post.return_value.status_code = 201

        self.client.force_login(self.editor)

        response = self.client.post(
            reverse(
                "article_approve",
                args=[self.article.pk],
            )
        )

        self.assertEqual(response.status_code, 302)

        self.article.refresh_from_db()
        self.assertTrue(self.article.approved)
        mock_post.assert_called_once()

        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(
            self.reader.email,
            mail.outbox[0].to,
        )

    def test_unapproved_article_hidden_from_reader(self):
        """Verify readers cannot access unapproved articles."""
        self.client.force_login(self.reader)

        response = self.client.get(
            reverse(
                "article_detail",
                args=[self.article.pk],
            )
        )

        self.assertEqual(response.status_code, 403)

    def test_api_requires_authentication(self):
        """Verify that API access requires authentication."""
        response = self.api_client.get(
            reverse("api_articles")
        )

        self.assertIn(
            response.status_code,
            [401, 403],
        )

    def test_api_returns_subscribed_approved_articles(self):
        """Verify approved articles are returned."""
        self.article.approved = True
        self.article.save()

        token = Token.objects.create(user=self.reader)

        self.api_client.credentials(
            HTTP_AUTHORIZATION=f"Token {token.key}"
        )

        response = self.api_client.get(
            reverse("api_articles")
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]["title"],
            self.article.title,
        )

    def test_api_excludes_unapproved_articles(self):
        """Verify unapproved articles are excluded."""
        self.api_client.force_authenticate(
            user=self.reader
        )

        response = self.api_client.get(
            reverse("api_articles")
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 0)

    def test_api_excludes_unsubscribed_articles(self):
        """Verify subscription filtering excludes unrelated articles."""
        self.article.approved = True
        self.article.save()

        self.reader.subscribed_publishers.clear()
        self.reader.subscribed_journalists.clear()

        self.api_client.force_authenticate(
            user=self.reader
        )

        response = self.api_client.get(
            reverse("api_subscribed_articles")
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 0)

    def test_approved_article_api_logging(self):
        """Verify approved articles are recorded through the API."""
        self.article.approved = True
        self.article.save()

        self.api_client.force_authenticate(
            user=self.editor
        )

        response = self.api_client.post(
            reverse("api_approved"),
            {"article_id": self.article.pk},
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        self.assertTrue(
            ApprovedArticleLog.objects.filter(
                article=self.article
            ).exists()
        )


    def test_api_lists_all_approved_articles(self):
        """Verify approved articles appear without subscriptions."""
        self.article.approved = True
        self.article.save()
        self.reader.subscribed_publishers.clear()
        self.reader.subscribed_journalists.clear()
        self.api_client.force_authenticate(user=self.reader)
        response = self.api_client.get(reverse("api_articles"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_api_journalist_creates_article(self):
        """Verify journalists can submit new articles."""
        self.api_client.force_authenticate(user=self.journalist)
        response = self.api_client.post(
            reverse("api_articles"),
            {"title": "New Article", "content": "Article content"},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertFalse(response.data["approved"])

    def test_api_reader_cannot_create_article(self):
        """Verify readers cannot submit articles."""
        self.api_client.force_authenticate(user=self.reader)
        response = self.api_client.post(
            reverse("api_articles"),
            {"title": "New Article", "content": "Article content"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)

    def test_api_article_detail(self):
        """Verify readers can retrieve approved articles."""
        self.article.approved = True
        self.article.save()
        self.api_client.force_authenticate(user=self.reader)
        response = self.api_client.get(
            reverse("api_article_detail", args=[self.article.pk])
        )
        self.assertEqual(response.status_code, 200)

    def test_api_reader_cannot_delete_article(self):
        """Verify readers cannot delete articles."""
        self.article.approved = True
        self.article.save()
        self.api_client.force_authenticate(user=self.reader)
        response = self.api_client.delete(
            reverse("api_article_detail", args=[self.article.pk])
        )
        self.assertEqual(response.status_code, 403)

    def test_api_journalist_updates_article(self):
        """Verify journalists can update their own articles."""
        self.api_client.force_authenticate(user=self.journalist)
        response = self.api_client.patch(
            reverse("api_article_detail", args=[self.article.pk]),
            {"title": "Updated Article"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.article.refresh_from_db()
        self.assertEqual(self.article.title, "Updated Article")

    def test_api_journalist_deletes_article(self):
        """Verify journalists can delete their own articles."""
        self.api_client.force_authenticate(user=self.journalist)
        response = self.api_client.delete(
            reverse("api_article_detail", args=[self.article.pk])
        )
        self.assertEqual(response.status_code, 204)


    def test_registration_role_selection(self):
        """Verify users can register with each available role."""
        for role in ["reader", "editor", "journalist"]:
            self.client.logout()
            response = self.client.post(
                reverse("register"),
                {
                    "username": f"new_{role}",
                    "email": f"new_{role}@example.com",
                    "role": role,
                    "password1": "SecureTestPassword987!",
                    "password2": "SecureTestPassword987!",
                },
            )
            self.assertEqual(response.status_code, 302)
            user = CustomUser.objects.get(
                username=f"new_{role}"
            )
            self.assertEqual(user.role, role)
            self.assertTrue(
                user.groups.filter(name=role.title()).exists()
            )

    def test_registration_rejects_duplicate_email(self):
        """Verify duplicate email addresses are rejected."""
        response = self.client.post(
            reverse("register"),
            {
                "username": "duplicate_user",
                "email": self.reader.email.upper(),
                "role": "reader",
                "password1": "SecureTestPassword987!",
                "password2": "SecureTestPassword987!",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            CustomUser.objects.filter(
                username="duplicate_user"
            ).exists()
        )
        self.assertIn("email", response.context["form"].errors)

    def test_editor_can_create_publisher(self):
        """Verify editors can create publishers and assign members."""
        self.client.force_login(self.editor)
        response = self.client.post(
            reverse("publisher_create"),
            {
                "name": "New Publisher",
                "editors": [self.editor.pk],
                "journalists": [self.journalist.pk],
            },
        )
        self.assertEqual(response.status_code, 302)
        publisher = Publisher.objects.get(name="New Publisher")
        self.assertTrue(
            publisher.editors.filter(pk=self.editor.pk).exists()
        )
        self.assertTrue(
            publisher.journalists.filter(
                pk=self.journalist.pk
            ).exists()
        )

    def test_reader_cannot_create_publisher(self):
        """Verify readers cannot create publishers."""
        self.client.force_login(self.reader)
        response = self.client.get(
            reverse("publisher_create")
        )
        self.assertEqual(response.status_code, 403)

    def test_editor_can_update_publisher(self):
        """Verify assigned editors can manage their publishers."""
        self.client.force_login(self.editor)
        response = self.client.post(
            reverse("publisher_update", args=[self.publisher.pk]),
            {
                "name": "Updated Publisher",
                "editors": [self.editor.pk],
                "journalists": [self.journalist.pk],
            },
        )
        self.assertEqual(response.status_code, 302)
        self.publisher.refresh_from_db()
        self.assertEqual(
            self.publisher.name, "Updated Publisher"
        )

    def test_unassigned_editor_cannot_update_publisher(self):
        """Verify editors cannot manage unrelated publishers."""
        publisher = Publisher.objects.create(
            name="Unrelated Publisher"
        )
        self.client.force_login(self.editor)
        response = self.client.get(
            reverse("publisher_update", args=[publisher.pk])
        )
        self.assertEqual(response.status_code, 403)
