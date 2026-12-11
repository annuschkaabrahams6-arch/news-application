from django.urls import path
from rest_framework.authtoken.views import obtain_auth_token

from . import views
from . import api_views


urlpatterns = [
    # Website
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),

    # Articles
    path(
        'articles/create/',
        views.article_create,
        name='article_create',
    ),
    path(
        'articles/<int:pk>/',
        views.article_detail,
        name='article_detail',
    ),
    path(
        'articles/<int:pk>/edit/',
        views.article_update,
        name='article_update',
    ),
    path(
        'articles/<int:pk>/delete/',
        views.article_delete,
        name='article_delete',
    ),
    path(
        'articles/<int:pk>/approve/',
        views.article_approve,
        name='article_approve',
    ),

    # Newsletters
    path(
        'newsletters/',
        views.newsletter_list,
        name='newsletter_list',
    ),
    path(
        'newsletters/create/',
        views.newsletter_create,
        name='newsletter_create',
    ),
    path(
        'newsletters/<int:pk>/edit/',
        views.newsletter_update,
        name='newsletter_update',
    ),
    path(
        'newsletters/<int:pk>/delete/',
        views.newsletter_delete,
        name='newsletter_delete',
    ),

    # Reader subscriptions
    path(
        'subscriptions/',
        views.subscriptions,
        name='subscriptions',
    ),

    # RESTful API
    path(
        'api/articles/',
        api_views.ArticleListAPI.as_view(),
        name='api_articles',
    ),
    path(
        'api/newsletters/',
        api_views.NewsletterListAPI.as_view(),
        name='api_newsletters',
    ),
    path(
        'api/approved/',
        api_views.ApprovedArticleAPI.as_view(),
        name='api_approved',
    ),
    path(
        'api/token/',
        obtain_auth_token,
        name='api_token',
    ),
]

urlpatterns += [
    path(
        "publishers/",
        views.publisher_list,
        name="publisher_list",
    ),
    path(
        "publishers/create/",
        views.publisher_create,
        name="publisher_create",
    ),
    path(
        "publishers/<int:pk>/edit/",
        views.publisher_update,
        name="publisher_update",
    ),
]



urlpatterns += [
    path(
        "api/articles/subscribed/",
        api_views.SubscribedArticleAPI.as_view(),
        name="api_subscribed_articles",
    ),
    path(
        "api/articles/<int:pk>/",
        api_views.ArticleDetailAPI.as_view(),
        name="api_article_detail",
    ),
]
