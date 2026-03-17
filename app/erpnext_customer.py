from __future__ import annotations

from app.erpnext import ERPNextClient
from app.schemas import CustomerSearchResponse, CustomerSummary


class ERPNextCustomerService:
    def __init__(self, client: ERPNextClient) -> None:
        self.client = client

    async def search_customers(self, customer_name: str) -> CustomerSearchResponse:
        filters = [["customer_name", "like", f"%{customer_name}%"]]
        params = {
            "fields": '["name","customer_name","customer_group","territory","disabled"]',
            "filters": str(filters).replace("'", '"'),
            "limit_page_length": 20,
        }
        result = await self.client.request("GET", "/api/resource/Customer", params=params)
        customers = [CustomerSummary.model_validate(item) for item in result.get("data", [])]
        return CustomerSearchResponse(customers=customers)

    async def resolve_customer(self, customer_name: str) -> tuple[str | None, str | None]:
        result = await self.search_customers(customer_name)
        if not result.customers:
            return None, "No matching customer found in ERPNext."
        if len(result.customers) > 1:
            return result.customers[0].name, "Multiple matches found. Using the first match in this simple starter."
        return result.customers[0].name, None
