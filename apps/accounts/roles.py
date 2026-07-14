ADMINISTRATORS = "Администраторы"
REGISTRARS = "Регистраторы"
DOCTORS = "Врачи"
PATIENTS = "Пациенты"
GUARDIANS = "Законные представители"
AUDITORS = "Аудиторы"

PRIVILEGED_REGISTRY_GROUPS = {ADMINISTRATORS, REGISTRARS}


def user_in_group(user, group_names):
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    return user.groups.filter(name__in=group_names).exists()
