from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Sum
from django.shortcuts import redirect, render
from django.utils import timezone

from .forms import DeliveryForm, FuelForm, LocationForm
from .models import Delivery
from .permissions import role, visible_lorries


def period_start(p):
    now = timezone.localtime()
    if p == "today":
        return now.replace(hour=0, minute=0, second=0, microsecond=0)
    if p == "week":
        return now - timedelta(days=7)
    if p == "month":
        return now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    return None


@login_required
def dashboard(request):
    p = request.GET.get("period", "all")
    start = period_start(p)
    in_period = Q(trips__deliveries__delivered_at__gte=start) if start else Q()
    lorries = visible_lorries(request.user).annotate(
        bales=Sum("trips__deliveries__bales", filter=in_period))
    deliveries = Delivery.objects.filter(trip__lorry__in=lorries)
    if start:
        deliveries = deliveries.filter(delivered_at__gte=start)
    by_dest = list(deliveries.values("destination__name").annotate(total=Sum("bales")).order_by("-total"))
    top = by_dest[0]["total"] if by_dest else 1
    for d in by_dest:
        d["pct"] = round(d["total"] / top * 100)
    return render(request, "fleet/dashboard.html", {
        "lorries": lorries, "by_dest": by_dest, "period": p, "role": role(request.user),
        "total_bales": deliveries.aggregate(t=Sum("bales"))["t"] or 0,
        "low_fuel": sum(1 for l in lorries if l.is_low_fuel),
        "on_road": sum(1 for l in lorries if l.status == "road"),
        "recent": deliveries.select_related("trip__lorry", "trip__driver", "destination")[:20],
    })


def _form_view(form_class, title, saved_msg):
    @login_required
    def view(request):
        form = form_class(request.POST or None, user=request.user)
        if request.method == "POST" and form.is_valid():
            obj = form.save(commit=False)
            obj.recorded_by = request.user
            obj.save()
            messages.success(request, saved_msg)
            return redirect("dashboard")
        return render(request, "fleet/form.html", {"form": form, "title": title})
    return view


delivery_create = _form_view(DeliveryForm, "Record a delivery", "Delivery saved.")
fuel_create = _form_view(FuelForm, "Record fuel", "Fuel level saved.")
location_create = _form_view(LocationForm, "Update lorry location", "Location saved.")