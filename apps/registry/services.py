from datetime import date

from django.db.models import Q

from apps.accounts.roles import PRIVILEGED_REGISTRY_GROUPS, user_in_group

from .models import Patient


def visible_patients_for(user):
    if not user.is_authenticated:
        return Patient.objects.none()

    queryset = Patient.objects.all()
    if user.is_superuser or user.has_perm("registry.view_all_patients"):
        return queryset
    if user_in_group(user, PRIVILEGED_REGISTRY_GROUPS):
        return queryset

    today = date.today()
    active_guardian = Q(
        guardians__guardian=user,
        guardians__is_verified=True,
        guardians__valid_from__lte=today,
    ) & (Q(guardians__valid_until__isnull=True) | Q(guardians__valid_until__gte=today))
    active_assignment = Q(
        assignments__staff_user=user,
        assignments__valid_from__lte=today,
    ) & (Q(assignments__valid_until__isnull=True) | Q(assignments__valid_until__gte=today))

    return queryset.filter(
        Q(account_link__user=user) | active_guardian | active_assignment
    ).distinct()


def can_manage_patients(user):
    return user.is_authenticated and (
        user.is_superuser or user_in_group(user, PRIVILEGED_REGISTRY_GROUPS)
    )
