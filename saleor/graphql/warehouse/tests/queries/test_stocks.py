from .....permission.enums import ProductPermissions
from .....warehouse.models import Stock
from ....tests.utils import assert_no_permission, get_graphql_content

QUERY_STOCKS = """
    query {
        stocks(first:100) {
            totalCount
            edges {
                node {
                    id
                    warehouse {
                        name
                        id
                    }
                    productVariant {
                        name
                        id
                    }
                    quantity
                    quantityAllocated
                    quantityReserved
                }
            }
        }
    }
"""

QUERY_STOCK_SUMMARY = """
    query StockSummary($lowStockThreshold: Int) {
        stockSummary(lowStockThreshold: $lowStockThreshold) {
            totalCount
            totalQuantity
            totalAllocated
            totalAvailable
            lowStockCount
            lowStockThreshold
        }
    }
"""


def test_query_stocks_requires_permissions(staff_api_client):
    # given
    assert not staff_api_client.user.has_perm(ProductPermissions.MANAGE_PRODUCTS)

    # when
    response = staff_api_client.post_graphql(QUERY_STOCKS)

    # then
    assert_no_permission(response)


def test_query_stocks(staff_api_client, stock, permission_manage_products):
    # given
    staff_api_client.user.user_permissions.add(permission_manage_products)

    # when
    response = staff_api_client.post_graphql(QUERY_STOCKS)

    # then
    content = get_graphql_content(response)
    total_count = content["data"]["stocks"]["totalCount"]
    assert total_count == Stock.objects.count()


def test_query_stock_summary_requires_permissions(staff_api_client):
    # given
    assert not staff_api_client.user.has_perm(ProductPermissions.MANAGE_PRODUCTS)

    # when
    response = staff_api_client.post_graphql(QUERY_STOCK_SUMMARY)

    # then
    assert_no_permission(response)


def test_query_stock_summary(staff_api_client, stock, permission_manage_products):
    # given
    staff_api_client.user.user_permissions.add(permission_manage_products)
    stock.quantity = 12
    stock.quantity_allocated = 4
    stock.save(update_fields=["quantity", "quantity_allocated"])
    variables = {"lowStockThreshold": 12}

    # when
    response = staff_api_client.post_graphql(QUERY_STOCK_SUMMARY, variables)

    # then
    content = get_graphql_content(response)
    data = content["data"]["stockSummary"]
    assert data["totalCount"] == Stock.objects.count()
    assert data["totalQuantity"] == stock.quantity
    assert data["totalAllocated"] == stock.quantity_allocated
    assert data["totalAvailable"] == stock.quantity - stock.quantity_allocated
    assert data["lowStockCount"] == 1
    assert data["lowStockThreshold"] == variables["lowStockThreshold"]
