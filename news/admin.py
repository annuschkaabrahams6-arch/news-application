from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import (
    CustomUser,
    Publisher,
    Article,
    Newsletter,
    ApprovedArticleLog,
)


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Manage users and their assigned roles."""

    list_display = (
        'username',
        'email',
        'role',
        'is_staff',
    )

    list_filter = ('role', 'is_staff', 'is_active')

    fieldsets = UserAdmin.fieldsets + (
        (
            'News application',
            {
                'fields': (
                    'role',
                    'subscribed_publishers',
                    'subscribed_journalists',
                )
            },
        ),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            'News application',
            {'fields': ('email', 'role')},
        ),
    )


@admin.register(Publisher)
class PublisherAdmin(admin.ModelAdmin):
    """Manage publishers and their members."""

    list_display = ('name',)
    search_fields = ('name',)

    filter_horizontal = ('editors', 'journalists')


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    """Manage news articles."""

    list_display = (
        'title',
        'author',
        'publisher',
        'approved',
        'created_at',
    )

    list_filter = ('approved', 'publisher', 'created_at')

    search_fields = ('title', 'content')

    readonly_fields = ('approved', 'created_at')

    def has_module_permission(self, request):
        """Check access to the administration module."""
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        """Check permission to view this object."""
        return request.user.is_superuser

    def has_add_permission(self, request):
        """Check permission to add an object."""
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        """Check permission to modify an object."""
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        """Check permission to delete an object."""
        return request.user.is_superuser


@admin.register(Newsletter)
class NewsletterAdmin(admin.ModelAdmin):
    """Manage newsletters."""

    list_display = ('title', 'author', 'created_at')
    search_fields = ('title',)
    filter_horizontal = ('articles',)

    def has_view_permission(self, request, obj=None):
        """Check permission to view this object."""
        return request.user.is_superuser

    def has_add_permission(self, request):
        """Check permission to add an object."""
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        """Check permission to modify an object."""
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        """Check permission to delete an object."""
        return request.user.is_superuser


@admin.register(ApprovedArticleLog)
class ApprovedArticleLogAdmin(admin.ModelAdmin):
    """Display internal API approval records."""

    list_display = ('article', 'logged_at')
    readonly_fields = ('article', 'logged_at')

    def has_add_permission(self, request):
        """Check permission to add an object."""
        return False

    def has_change_permission(self, request, obj=None):
        """Check permission to modify an object."""
        return False

    def has_delete_permission(self, request, obj=None):
        """Check permission to delete an object."""
        return False


admin.site.site_header = 'News Application Administration'
admin.site.site_title = 'News Administration'
admin.site.index_title = 'News Management'
