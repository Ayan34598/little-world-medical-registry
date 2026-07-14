from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

from apps.accounts.roles import (
    ADMINISTRATORS,
    AUDITORS,
    DOCTORS,
    GUARDIANS,
    PATIENTS,
    REGISTRARS,
)

ROLE_RULES = {
    ADMINISTRATORS: None,
    REGISTRARS: {
        "registry": {"add", "change", "view"},
        "locations": {"view"},
        "organizations": {"view"},
        "medical_records": {"view"},
        "documents": {"add", "change", "view"},
    },
    DOCTORS: {
        "registry": {"view"},
        "medical_records": {"add", "change", "view"},
        "documents": {"add", "change", "view"},
    },
    PATIENTS: {"registry": {"view"}, "documents": {"view"}},
    GUARDIANS: {"registry": {"view"}, "documents": {"view"}},
    AUDITORS: {"audit": {"view"}},
}

SPECIAL_PERMISSIONS = {
    REGISTRARS: {("registry", "view_all_patients")},
}


class Command(BaseCommand):
    help = "Создает стандартные группы и назначает безопасный базовый набор разрешений."

    def handle(self, *args, **options):
        available_permissions = Permission.objects.select_related("content_type")
        for group_name, app_actions in ROLE_RULES.items():
            group, _ = Group.objects.get_or_create(name=group_name)
            if app_actions is None:
                permissions = available_permissions
            else:
                special_permissions = SPECIAL_PERMISSIONS.get(group_name, set())
                permissions = [
                    permission
                    for permission in available_permissions
                    if (
                        permission.content_type.app_label in app_actions
                        and permission.codename.startswith(
                            tuple(
                                f"{action}_"
                                for action in app_actions[permission.content_type.app_label]
                            )
                        )
                    )
                    or (
                        permission.content_type.app_label,
                        permission.codename,
                    )
                    in special_permissions
                ]
            group.permissions.set(permissions)
            self.stdout.write(self.style.SUCCESS(f"Группа «{group_name}» готова."))
