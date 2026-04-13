from django.contrib.auth import login as auth_login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import BookingCreateForm, RegisterForm
from .models import Booking, Workplace


def register(request):
    if request.user.is_authenticated:
        return redirect("index")

    form = RegisterForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = form.save()
        auth_login(request, user)
        return redirect("index")

    return render(request, "registration/register.html", {"form": form})


@login_required
def index(request):
    zone = request.GET.get("zone", "").strip()
    place_type = request.GET.get("place_type", "").strip()

    workplaces = Workplace.objects.all()
    if zone:
        workplaces = workplaces.filter(zone=zone)
    if place_type:
        workplaces = workplaces.filter(place_type=place_type)

    context = {
        "workplaces": workplaces,
        "zones": Workplace.objects.order_by("zone").values_list("zone", flat=True).distinct(),
        "place_types": Workplace.objects.order_by("place_type")
        .values_list("place_type", flat=True)
        .distinct(),
        "selected_zone": zone,
        "selected_place_type": place_type,
        "bookings": Booking.objects.filter(user=request.user).select_related("workplace"),
    }
    return render(request, "main/index.html", context)


@login_required
@require_POST
def booking_create(request, workplace_id):
    workplace = get_object_or_404(Workplace, pk=workplace_id)
    form = BookingCreateForm(request.POST)

    if not form.is_valid():
        errors = {
            field: [error.message for error in field_errors]
            for field, field_errors in form.errors.as_data().items()
        }
        return JsonResponse({"ok": False, "errors": errors}, status=400)

    booking = Booking(
        workplace=workplace,
        booking_date=form.cleaned_data["booking_date"],
        booking_time=form.cleaned_data["booking_time"],
        activity_start=form.cleaned_data["activity_start"],
        user=request.user,
    )

    try:
        booking.save()
    except ValidationError as error:
        return JsonResponse({"ok": False, "message": error.messages[0]}, status=400)

    return JsonResponse(
        {
            "ok": True,
            "booking": {
                "id": booking.id,
                "workplace": str(workplace),
                "status": booking.get_status_display(),
                "date": booking.booking_date.strftime("%d.%m.%Y"),
                "time": booking.booking_time.strftime("%H:%M"),
                "activity_start": booking.activity_start.strftime("%H:%M"),
            },
            "workplace_status": workplace.get_status_display(),
            "workplace_status_code": workplace.status,
        }
    )
