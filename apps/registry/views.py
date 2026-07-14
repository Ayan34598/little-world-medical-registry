from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render

from apps.audit.models import AuditEvent, record_event
from apps.documents.models import Document

from .forms import PatientForm, PatientSearchForm
from .services import can_manage_patients, visible_patients_for


def _patient_queryset(user):
    return (
        visible_patients_for(user)
        .select_related("locality__district__region", "organization")
        .prefetch_related(
            "diagnosis_records__diagnosis",
            "measurements",
            "rehabilitation_episodes__center",
            "vosoritide_courses",
            "clinical_visits__doctor",
            "genetic_tests",
            "disability_records",
            "documents",
        )
    )


@login_required
def dashboard(request):
    patients = visible_patients_for(request.user)
    context = {
        "patients_count": patients.count(),
        "recent_patients": patients.select_related("locality")[:6],
        "can_manage": can_manage_patients(request.user),
    }
    return render(request, "registry/dashboard.html", context)


@login_required
def patient_list(request):
    form = PatientSearchForm(request.GET or None)
    patients = _patient_queryset(request.user)
    if form.is_valid():
        patients = form.filter_queryset(patients)
        if request.GET:
            active_fields = sorted(key for key, value in form.cleaned_data.items() if value)
            record_event(
                request,
                AuditEvent.Action.SEARCH,
                metadata={"filters": active_fields, "result_count": patients.count()},
            )

    paginator = Paginator(patients, 20)
    page_obj = paginator.get_page(request.GET.get("page"))
    query_params = request.GET.copy()
    query_params.pop("page", None)
    return render(
        request,
        "registry/patient_list.html",
        {
            "form": form,
            "page_obj": page_obj,
            "query_string": query_params.urlencode(),
            "can_manage": can_manage_patients(request.user),
        },
    )


@login_required
def patient_detail(request, patient_id):
    patient = get_object_or_404(_patient_queryset(request.user), pk=patient_id)
    record_event(request, AuditEvent.Action.VIEW, patient=patient)
    return render(
        request,
        "registry/patient_detail.html",
        {"patient": patient, "can_manage": can_manage_patients(request.user)},
    )


@login_required
def patient_create(request):
    if not can_manage_patients(request.user):
        raise Http404
    form = PatientForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            patient = form.save(commit=False)
            patient.created_by = request.user
            patient.save()
            record_event(request, AuditEvent.Action.CREATE, patient=patient)
        messages.success(request, "Карточка пациента создана.")
        return redirect("registry:patient-detail", patient_id=patient.pk)
    return render(request, "registry/patient_form.html", {"form": form, "mode": "create"})


@login_required
def patient_update(request, patient_id):
    if not can_manage_patients(request.user):
        raise Http404
    patient = get_object_or_404(_patient_queryset(request.user), pk=patient_id)
    form = PatientForm(request.POST or None, instance=patient)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            patient = form.save()
            record_event(request, AuditEvent.Action.UPDATE, patient=patient)
        messages.success(request, "Карточка пациента обновлена.")
        return redirect("registry:patient-detail", patient_id=patient.pk)
    return render(
        request, "registry/patient_form.html", {"form": form, "mode": "update", "patient": patient}
    )


@login_required
def document_download(request, document_id):
    document = get_object_or_404(Document.objects.select_related("patient"), pk=document_id)
    if not visible_patients_for(request.user).filter(pk=document.patient_id).exists():
        raise Http404
    if document.scan_status != Document.ScanStatus.CLEAN:
        raise Http404
    record_event(request, AuditEvent.Action.DOWNLOAD, patient=document.patient)
    response = FileResponse(document.file.open("rb"), as_attachment=True)
    response["Content-Disposition"] = f'attachment; filename="document-{document.pk}"'
    response["X-Content-Type-Options"] = "nosniff"
    return response
