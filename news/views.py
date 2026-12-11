"""Web views for news management, editorial approval and reader subscriptions."""

import requests

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.mail import send_mail
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.views.decorators.http import require_POST

from rest_framework.authtoken.models import Token

from .models import CustomUser, Article, Newsletter, Publisher
from .forms import (
    RegisterForm,
    ArticleForm,
    NewsletterForm,
    SubscriptionForm,
    PublisherForm,
)


def can_manage_article(user, article):
    """Check whether a user can manage an article."""
    return user.is_authenticated and (
        user.is_superuser
        or user.role == CustomUser.Role.EDITOR
        or (
            user.role == CustomUser.Role.JOURNALIST
            and article.author == user
        )
    )


def can_manage_newsletter(user, newsletter):
    """Check whether a user can manage a newsletter."""
    return user.is_authenticated and (
        user.is_superuser
        or user.role == CustomUser.Role.EDITOR
        or (
            user.role == CustomUser.Role.JOURNALIST
            and newsletter.author == user
        )
    )


def home(request):
    """Display articles according to the current user's role."""
    articles = Article.objects.filter(approved=True)

    if request.user.is_authenticated:
        if (
            request.user.is_superuser
            or request.user.role == CustomUser.Role.EDITOR
        ):
            articles = Article.objects.all()

        elif request.user.role == CustomUser.Role.JOURNALIST:
            articles = Article.objects.filter(
                Q(approved=True) | Q(author=request.user)
            )

    return render(
        request,
        'news/home.html',
        {'articles': articles},
    )


def register(request):
    """Register a user with their selected account role."""
    form = RegisterForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Registration successful.')
        return redirect('home')

    return render(
        request,
        'news/form.html',
        {'form': form, 'title': 'Register'},
    )


def article_detail(request, pk):
    """Display an article with appropriate access restrictions."""
    article = get_object_or_404(Article, pk=pk)

    if not article.approved:
        if not can_manage_article(request.user, article):
            raise PermissionDenied

    return render(
        request,
        'news/article_detail.html',
        {'article': article},
    )


@login_required
def article_create(request):
    """Allow journalists to submit articles for approval."""
    if request.user.role != CustomUser.Role.JOURNALIST:
        raise PermissionDenied

    article = Article(author=request.user)

    form = ArticleForm(
        request.POST or None,
        instance=article,
        user=request.user,
    )

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(
            request,
            'Article submitted for approval.',
        )
        return redirect('home')

    return render(
        request,
        'news/form.html',
        {'form': form, 'title': 'Create Article'},
    )


@login_required
def article_update(request, pk):
    """Allow authorised users to update an article."""
    article = get_object_or_404(Article, pk=pk)

    if not can_manage_article(request.user, article):
        raise PermissionDenied

    form = ArticleForm(
        request.POST or None,
        instance=article,
        user=request.user,
    )

    if request.method == 'POST' and form.is_valid():
        article = form.save(commit=False)

        if request.user.role == CustomUser.Role.JOURNALIST:
            article.approved = False

        article.save()

        messages.success(request, 'Article updated.')
        return redirect('article_detail', pk=article.pk)

    return render(
        request,
        'news/form.html',
        {'form': form, 'title': 'Edit Article'},
    )


@login_required
def article_delete(request, pk):
    """Allow authorised users to delete an article."""
    article = get_object_or_404(Article, pk=pk)

    if not can_manage_article(request.user, article):
        raise PermissionDenied

    if request.method == 'POST':
        article.delete()
        messages.success(request, 'Article deleted.')
        return redirect('home')

    return render(
        request,
        'news/confirm_delete.html',
        {'object': article},
    )


@login_required
@require_POST
def article_approve(request, pk):
    """Approve an article, record it through the API and notify subscribers."""
    if not (
        request.user.is_superuser
        or request.user.role == CustomUser.Role.EDITOR
    ):
        raise PermissionDenied

    article = get_object_or_404(Article, pk=pk)

    if article.approved:
        return redirect('article_detail', pk=article.pk)

    article.approved = True
    article.save(update_fields=['approved'])

    # Send the approved article to the internal REST API.
    token, _ = Token.objects.get_or_create(
        user=request.user
    )

    api_url = (
        'http://127.0.0.1:8000'
        + reverse('api_approved')
    )

    try:
        response = requests.post(
            api_url,
            json={'article_id': article.pk},
            headers={
                'Authorization': f'Token {token.key}'
            },
            timeout=5,
        )
        response.raise_for_status()

    except requests.RequestException:
        article.approved = False
        article.save(update_fields=['approved'])

        messages.error(
            request,
            'API logging failed. Please try again.',
        )

        return redirect(
            'article_detail',
            pk=article.pk,
        )

    # Find readers subscribed to the journalist or publisher.
    subscription_filter = Q(
        subscribed_journalists=article.author
    )

    if article.publisher:
        subscription_filter |= Q(
            subscribed_publishers=article.publisher
        )

    subscribers = CustomUser.objects.filter(
        subscription_filter,
        role=CustomUser.Role.READER,
    ).exclude(email='').distinct()

    # Send an individual notification to each subscriber.
    for subscriber in subscribers:
        send_mail(
            subject=f'New Article: {article.title}',
            message=article.content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[subscriber.email],
            fail_silently=False,
        )

    messages.success(
        request,
        'Article approved and subscribers notified.',
    )

    return redirect('article_detail', pk=article.pk)


def newsletter_list(request):
    """Display available newsletters."""
    newsletters = Newsletter.objects.all()

    return render(
        request,
        'news/newsletters.html',
        {'newsletters': newsletters},
    )


@login_required
def newsletter_create(request):
    """Allow journalists to create newsletters."""
    if request.user.role != CustomUser.Role.JOURNALIST:
        raise PermissionDenied

    form = NewsletterForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        newsletter = form.save(commit=False)
        newsletter.author = request.user
        newsletter.save()
        form.save_m2m()

        messages.success(request, 'Newsletter created.')
        return redirect('newsletter_list')

    return render(
        request,
        'news/form.html',
        {'form': form, 'title': 'Create Newsletter'},
    )


@login_required
def newsletter_update(request, pk):
    """Allow authorised users to update newsletters."""
    newsletter = get_object_or_404(Newsletter, pk=pk)

    if not can_manage_newsletter(request.user, newsletter):
        raise PermissionDenied

    form = NewsletterForm(
        request.POST or None,
        instance=newsletter,
    )

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Newsletter updated.')
        return redirect('newsletter_list')

    return render(
        request,
        'news/form.html',
        {'form': form, 'title': 'Edit Newsletter'},
    )


@login_required
def newsletter_delete(request, pk):
    """Allow authorised users to delete newsletters."""
    newsletter = get_object_or_404(Newsletter, pk=pk)

    if not can_manage_newsletter(request.user, newsletter):
        raise PermissionDenied

    if request.method == 'POST':
        newsletter.delete()
        messages.success(request, 'Newsletter deleted.')
        return redirect('newsletter_list')

    return render(
        request,
        'news/confirm_delete.html',
        {'object': newsletter},
    )


@login_required
def subscriptions(request):
    """Allow readers to manage their subscriptions."""
    if request.user.role != CustomUser.Role.READER:
        raise PermissionDenied

    form = SubscriptionForm(
        request.POST or None,
        instance=request.user,
    )

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Subscriptions updated.')
        return redirect('home')

    return render(
        request,
        'news/form.html',
        {'form': form, 'title': 'My Subscriptions'},
    )




@login_required
def publisher_list(request):
    """Display publishers to authenticated users."""
    publishers = Publisher.objects.all().order_by("name")

    return render(
        request,
        "news/publishers.html",
        {"publishers": publishers},
    )


@login_required
def publisher_create(request):
    """Allow editors to create publishers and assign members."""
    if not (
        request.user.is_superuser
        or request.user.role == CustomUser.Role.EDITOR
    ):
        raise PermissionDenied

    form = PublisherForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        publisher = form.save()

        if request.user.role == CustomUser.Role.EDITOR:
            publisher.editors.add(request.user)

        messages.success(request, "Publisher created successfully.")
        return redirect("publisher_list")

    return render(
        request,
        "news/form.html",
        {"form": form, "title": "Create Publisher"},
    )


@login_required
def publisher_update(request, pk):
    """Allow assigned editors to manage publisher members."""
    publisher = get_object_or_404(Publisher, pk=pk)

    if not (
        request.user.is_superuser
        or (
            request.user.role == CustomUser.Role.EDITOR
            and publisher.editors.filter(pk=request.user.pk).exists()
        )
    ):
        raise PermissionDenied

    form = PublisherForm(
        request.POST or None,
        instance=publisher,
    )

    if request.method == "POST" and form.is_valid():
        publisher = form.save()

        if request.user.role == CustomUser.Role.EDITOR:
            publisher.editors.add(request.user)

        messages.success(request, "Publisher updated successfully.")
        return redirect("publisher_list")

    return render(
        request,
        "news/form.html",
        {"form": form, "title": "Manage Publisher"},
    )
