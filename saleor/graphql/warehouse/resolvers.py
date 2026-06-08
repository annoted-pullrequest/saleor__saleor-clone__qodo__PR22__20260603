from django.db.models import Count, Q, Sum
from django.db.models.functions import Coalesce

from ...warehouse import models
from ..core.context import get_database_connection_name


def resolve_stock(info, id):
    return (
        models.Stock.objects.using(get_database_connection_name(info.context))
        .filter(id=id)
        .first()
    )


def resolve_stocks(info):
    return models.Stock.objects.using(get_database_connection_name(info.context)).all()


def resolve_stock_summary(info, low_stock_threshold=5):
    qs = resolve_stocks(info)
    totals = qs.aggregate(
        total_count=Count("id"),
        total_quantity=Coalesce(Sum("quantity"), 0),
        total_allocated=Coalesce(Sum("quantity_allocated"), 0),
        low_stock_count=Count("id", filter=Q(quantity__lte=low_stock_threshold)),
    )
    total_quantity = totals["total_quantity"]
    total_allocated = totals["total_allocated"]

    return {
        "total_count": totals["total_count"] or 0,
        "total_quantity": total_quantity,
        "total_allocated": total_allocated,
        "total_available": total_quantity - total_allocated,
        "low_stock_count": totals["low_stock_count"] or 0,
        "low_stock_threshold": low_stock_threshold,
    }


def resolve_warehouses(info):
    return models.Warehouse.objects.using(
        get_database_connection_name(info.context)
    ).all()
