from __future__ import annotations

from typing import Any

from app.erpnext import ERPNextClient
from app.schemas import SalesInvoiceSummary
from app.utils import to_decimal


class ERPNextSalesInvoiceService:
    def __init__(self, client: ERPNextClient) -> None:
        self.client = client

    async def generate_sales_invoice(self, sales_order_name: str) -> SalesInvoiceSummary:
        mapped = await self.client.request(
            "POST",
            "/api/method/erpnext.selling.doctype.sales_order.sales_order.make_sales_invoice",
            params={"source_name": sales_order_name},
        )
        doc = mapped.get("message") or mapped
        if isinstance(doc, list):
            doc = doc[0]
        if not isinstance(doc, dict):
            raise ValueError("ERPNext did not return a valid Sales Invoice mapping document.")

        doc.pop("name", None)
        inserted = await self.client.request("POST", "/api/resource", json=doc)
        invoice_name = inserted["data"]["name"]

        payload = {"doc": {"doctype": "Sales Invoice", "name": invoice_name}, "action": "Submit"}
        await self.client.request("POST", "/api/method/frappe.client.submit", json=payload)

        final_doc = await self.client.request("GET", f"/api/resource/Sales Invoice/{invoice_name}")
        return self._invoice_summary(final_doc["data"])

    def _invoice_summary(self, data: dict[str, Any]) -> SalesInvoiceSummary:
        return SalesInvoiceSummary(
            name=data.get("name"),
            customer=data.get("customer"),
            company=data.get("company"),
            currency=data.get("currency"),
            grand_total=to_decimal(data.get("grand_total")),
            outstanding_amount=to_decimal(data.get("outstanding_amount")),
            status=data.get("status"),
            docstatus=data.get("docstatus"),
        )

