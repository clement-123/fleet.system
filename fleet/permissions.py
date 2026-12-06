from .models import Lorry, Trip

MANAGER, DISPATCHER, DRIVER = "Manager", "Dispatcher", "Driver"


def role(user):
    if user.is_superuser or user.groups.filter(name=MANAGER).exists():
        return MANAGER
    if user.groups.filter(name=DISPATCHER).exists():
        return DISPATCHER
    return DRIVER


def own_lorry_ids(user):
    d = getattr(user, "driver_profile", None)
    return [d.lorry_id] if d and d.lorry_id else []


def visible_lorries(user):
    qs = Lorry.objects.filter(is_active=True)
    return qs if role(user) != DRIVER else qs.filter(pk__in=own_lorry_ids(user))


def visible_trips(user):
    qs = Trip.objects.filter(status=Trip.Status.ACTIVE)
    return qs if role(user) != DRIVER else qs.filter(lorry_id__in=own_lorry_ids(user))