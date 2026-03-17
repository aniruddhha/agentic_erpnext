from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from app.erpnext import ERPNextClient
from app.schemas import PreparedSalesOrderRequest, SalesOrderSummary
from app.utils import to_decimal


class ERPNextSalesOrderService:
    def __init__(self, client: ERPNextClient) -> None:
        self.client = client

    async def create_sales_order(self, request: PreparedSalesOrderRequest) -> SalesOrderSummary:
        transaction_date = date.today()
        delivery_date = transaction_date + timedelta(days=1)

        payload = {
            "doctype": "Sales Order",
            "customer": request.matched_customer_id or request.customer_name,
            "company": request.company,
            "currency": request.currency,
            "transaction_date": transaction_date.isoformat(),
            "delivery_date": delivery_date.isoformat(),
            "items": [
                {
                    **item.model_dump(mode="json"),
                    "delivery_date": delivery_date.isoformat(),
                }
                for item in request.items
            ],
        }
        print(f"Creating Sales Order with payload: {payload}")
        result = await self.client.request("POST", "/api/resource/Sales Order", json=payload)
        return self._order_summary(result["data"])

    async def submit_sales_order(self, sales_order_name: str) -> SalesOrderSummary:
        payload = {"doc": {"doctype": "Sales Order", "name": sales_order_name}, "action": "Submit"}
        result = await self.client.request("POST", "/api/method/frappe.client.submit", json=payload)
        data = result.get("message") or result.get("data") or result
        if isinstance(data, list):
            data = data[0]
        if not isinstance(data, dict) or "name" not in data:
            fetched = await self.client.request("GET", f"/api/resource/Sales Order/{sales_order_name}")
            data = fetched.get("data", {})
        return self._order_summary(data)

    def _order_summary(self, data: dict[str, Any]) -> SalesOrderSummary:
        return SalesOrderSummary(
            name=data.get("name"),
            customer=data.get("customer"),
            company=data.get("company"),
            currency=data.get("currency"),
            grand_total=to_decimal(data.get("grand_total")),
            status=data.get("status"),
            docstatus=data.get("docstatus"),
        )

