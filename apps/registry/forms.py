from datetime import date

from django import forms
from django.db.models import Q

from apps.locations.models import Locality, Region
from apps.medical_records.models import Diagnosis
from apps.organizations.models import MedicalOrganization

from .models import Patient

CONTROL_CLASS = "form-control"
SELECT_CLASS = "form-select"


class StyledFormMixin:
    def apply_styles(self):
        for field in self.fields.values():
            css_class = SELECT_CLASS if isinstance(field.widget, forms.Select) else CONTROL_CLASS
            field.widget.attrs["class"] = css_class


class PatientSearchForm(StyledFormMixin, forms.Form):
    BOOLEAN_CHOICES = (("", "Не важно"), ("yes", "Да"), ("no", "Нет"))
    STATUS_CHOICES = (("", "Все"), ("adult", "Взрослый"), ("child", "Ребенок"))
    ORDERING_CHOICES = (
        ("last_name", "По фамилии"),
        ("date_of_birth", "По дате рождения"),
        ("-updated_at", "Недавно измененные"),
    )

    last_name = forms.CharField(label="Фамилия", required=False)
    date_of_birth = forms.DateField(
        label="Дата рождения", required=False, widget=forms.DateInput(attrs={"type": "date"})
    )
    gender = forms.ChoiceField(
        label="Пол", required=False, choices=(("", "Все"), *Patient.Gender.choices)
    )
    personal_status = forms.ChoiceField(
        label="Личный статус", required=False, choices=STATUS_CHOICES
    )
    region = forms.ModelChoiceField(
        label="Область", required=False, queryset=Region.objects.all(), empty_label="Все области"
    )
    locality = forms.ModelChoiceField(
        label="Населенный пункт",
        required=False,
        queryset=Locality.objects.select_related("district__region").all(),
        empty_label="Все населенные пункты",
    )
    organization = forms.ModelChoiceField(
        label="Медицинская организация",
        required=False,
        queryset=MedicalOrganization.objects.all(),
        empty_label="Все организации",
    )
    diagnosis = forms.ModelChoiceField(
        label="Диагноз",
        required=False,
        queryset=Diagnosis.objects.filter(is_active=True),
        empty_label="Все диагнозы",
    )
    disability = forms.ChoiceField(label="Инвалидность", required=False, choices=BOOLEAN_CHOICES)
    genetic_test = forms.ChoiceField(
        label="Генетический анализ", required=False, choices=BOOLEAN_CHOICES
    )
    rehabilitation = forms.ChoiceField(
        label="Реабилитация", required=False, choices=BOOLEAN_CHOICES
    )
    vosoritide = forms.ChoiceField(label="Восоритид", required=False, choices=BOOLEAN_CHOICES)
    ordering = forms.ChoiceField(
        label="Сортировка", required=False, choices=ORDERING_CHOICES, initial="last_name"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_styles()

    def filter_queryset(self, queryset):
        data = self.cleaned_data
        if data["last_name"]:
            queryset = queryset.filter(last_name__icontains=data["last_name"].strip())
        if data["date_of_birth"]:
            queryset = queryset.filter(date_of_birth=data["date_of_birth"])
        if data["gender"]:
            queryset = queryset.filter(gender=data["gender"])
        if data["region"]:
            queryset = queryset.filter(locality__district__region=data["region"])
        if data["locality"]:
            queryset = queryset.filter(locality=data["locality"])
        if data["organization"]:
            queryset = queryset.filter(organization=data["organization"])
        if data["diagnosis"]:
            queryset = queryset.filter(diagnosis_records__diagnosis=data["diagnosis"])

        today = date.today()
        try:
            adult_cutoff = today.replace(year=today.year - 18)
        except ValueError:
            adult_cutoff = today.replace(year=today.year - 18, day=28)
        if data["personal_status"] == "adult":
            queryset = queryset.filter(date_of_birth__lte=adult_cutoff)
        elif data["personal_status"] == "child":
            queryset = queryset.filter(date_of_birth__gt=adult_cutoff)

        queryset = self._filter_relation(
            queryset,
            data["disability"],
            Q(
                disability_records__is_confirmed=True,
                disability_records__valid_from__lte=today,
            )
            & (
                Q(disability_records__valid_until__isnull=True)
                | Q(disability_records__valid_until__gte=today)
            ),
        )
        queryset = self._filter_relation(
            queryset, data["genetic_test"], Q(genetic_tests__isnull=False)
        )
        queryset = self._filter_relation(
            queryset, data["rehabilitation"], Q(rehabilitation_episodes__isnull=False)
        )
        queryset = self._filter_relation(
            queryset, data["vosoritide"], Q(vosoritide_courses__isnull=False)
        )

        return queryset.distinct().order_by(data["ordering"] or "last_name")

    @staticmethod
    def _filter_relation(queryset, value, condition):
        if value == "yes":
            return queryset.filter(condition)
        if value == "no":
            return queryset.exclude(condition)
        return queryset


class PatientForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Patient
        fields = (
            "iin",
            "last_name",
            "first_name",
            "middle_name",
            "date_of_birth",
            "gender",
            "phone",
            "email",
            "locality",
            "organization",
            "status",
        )
        widgets = {"date_of_birth": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["locality"].queryset = Locality.objects.select_related("district__region").all()
        self.apply_styles()

    def clean_iin(self):
        return self.cleaned_data["iin"].strip()
