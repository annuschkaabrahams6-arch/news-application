from django.contrib.auth.models import Group, Permission
from django.db.models.signals import post_migrate, post_save
from django.dispatch import receiver

from .models import CustomUser


@receiver(post_migrate)
def create_role_groups(sender, **kwargs):
    """Create user groups and assign their permissions."""

    if sender.name != 'news':
        return

    role_permissions = {
        'Reader': ['view'],
        'Editor': ['view', 'change', 'delete'],
        'Journalist': ['add', 'view', 'change', 'delete'],
    }

    for group_name, actions in role_permissions.items():
        group, _ = Group.objects.get_or_create(name=group_name)

        codenames = [
            f'{action}_{model}'
            for action in actions
            for model in ['article', 'newsletter']
        ]

        permissions = Permission.objects.filter(
            content_type__app_label='news',
            codename__in=codenames,
        )

        group.permissions.set(permissions)


@receiver(post_save, sender=CustomUser)
def assign_user_group(sender, instance, **kwargs):
    """Assign the correct group based on the user's role."""

    role_groups = ['Reader', 'Editor', 'Journalist']

    group_name = instance.get_role_display()

    group, _ = Group.objects.get_or_create(name=group_name)

    old_groups = instance.groups.filter(name__in=role_groups)

    instance.groups.remove(*old_groups)
    instance.groups.add(group)

    if instance.role != CustomUser.Role.READER:
        instance.subscribed_publishers.clear()
        instance.subscribed_journalists.clear()
