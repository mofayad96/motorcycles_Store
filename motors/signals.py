from django.apps import apps
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.db.models.signals import post_migrate
from django.dispatch import receiver


def ensure_role_groups():
    models = apps.get_app_config('motors').get_models()
    model_map = {m.__name__: m for m in models}

    # Create or get groups
    admin_group, _ = Group.objects.get_or_create(name='Admin')
    tech_group, _ = Group.objects.get_or_create(name='Technician')

    # Admin: all app permissions
    app_perms = Permission.objects.filter(content_type__app_label='motors')
    admin_group.permissions.set(app_perms)

    # Technician: limited permissions
    desired_perms = []
    for model_name, codename_suffixes in {
        'MaintenanceRequest': ['view', 'change'],
        'MaintenancePartUsage': ['add', 'view'],
        'SparePart': ['view'],
    }.items():
        model = model_map.get(model_name)
        if not model:
            continue
        ct = ContentType.objects.get_for_model(model)
        for action in codename_suffixes:
            codename = f"{action}_{model._meta.model_name}"
            perm = Permission.objects.filter(content_type=ct, codename=codename).first()
            if perm:
                desired_perms.append(perm)
    tech_group.permissions.set(desired_perms)


@receiver(post_migrate)
def on_post_migrate(sender, app_config, **kwargs):
    if app_config and app_config.name == 'motors':
        ensure_role_groups()

