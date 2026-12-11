"""Serializers for validating and converting news application data."""

from rest_framework import serializers

from .models import CustomUser, Article, Newsletter, Publisher


class UserSerializer(serializers.ModelSerializer):
    """Represent public user details without exposing credentials."""

    class Meta:
        model = CustomUser
        fields = [
            "id",
            "username",
            "first_name",
            "last_name",
            "role",
        ]
        read_only_fields = fields


class PublisherSerializer(serializers.ModelSerializer):
    """Represent publishers and their assigned members."""

    editors = UserSerializer(many=True, read_only=True)
    journalists = UserSerializer(many=True, read_only=True)

    class Meta:
        model = Publisher
        fields = [
            "id",
            "name",
            "editors",
            "journalists",
        ]


class ArticleSerializer(serializers.ModelSerializer):
    """Represent articles and validate article submissions."""

    author = UserSerializer(read_only=True)
    publisher = PublisherSerializer(read_only=True)

    publisher_id = serializers.PrimaryKeyRelatedField(
        queryset=Publisher.objects.all(),
        source="publisher",
        write_only=True,
        required=False,
        allow_null=True,
    )

    class Meta:
        model = Article
        fields = [
            "id",
            "title",
            "content",
            "author",
            "publisher",
            "publisher_id",
            "created_at",
            "approved",
        ]

        read_only_fields = [
            "id",
            "author",
            "created_at",
            "approved",
        ]

    def validate(self, attrs):
        """Ensure articles belong to an authorised publisher."""
        request = self.context.get("request")

        if request is None:
            return attrs

        user = request.user

        if self.instance:
            author = self.instance.author
            publisher = attrs.get(
                "publisher", self.instance.publisher
            )
        else:
            author = user
            publisher = attrs.get("publisher")

        if publisher and not publisher.journalists.filter(
            pk=author.pk
        ).exists():
            raise serializers.ValidationError(
                {
                    "publisher_id":
                    "The author must belong to this publisher."
                }
            )

        return attrs


class NewsletterSerializer(serializers.ModelSerializer):
    """Represent newsletters containing approved articles."""

    author = UserSerializer(read_only=True)
    articles = serializers.SerializerMethodField()

    class Meta:
        model = Newsletter
        fields = [
            "id",
            "title",
            "description",
            "author",
            "articles",
            "created_at",
        ]

    def get_articles(self, obj):
        """Return only approved newsletter articles."""
        articles = obj.articles.filter(approved=True)

        return ArticleSerializer(
            articles,
            many=True,
            context=self.context,
        ).data


class ApprovedArticleSerializer(serializers.Serializer):
    """Validate article approval requests."""

    article_id = serializers.IntegerField(min_value=1)
