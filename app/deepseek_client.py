from __future__ import annotations

import json

from openai import OpenAI

from app.config import settings
from app.schemas import ItemInput, NaturalLanguageRequest, PreparedSalesOrderRequest


class DeepSeekClient:
    def __init__(self) -> None:
        self.client = OpenAI(api_key=settings.deepseek_api_key, base_url=settings.deepseek_base_url)
        self.model = settings.deepseek_model

    def prepare_sales_order(self, request: NaturalLanguageRequest) -> PreparedSalesOrderRequest:
        system_prompt = (
            "You convert a user's text into JSON for a sales order. "
            "Return JSON only. "
            "Keys must be customer_name, company, currency, items, notes. "
            "Each item must contain item_code, qty, rate, warehouse"
        )
        user_prompt = (
            f"Company: {request.company}\n"
            f"Currency: {request.currency}\n"
            f"User text: {request.user_text}\n"
            "Return only valid JSON."
        )

        response = self.client.chat.completions.create(
            model=self.model,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )

        text = response.choices[0].message.content or "{}"
        data = json.loads(text)
        items = [ItemInput.model_validate(item) for item in data.get("items", [])]

        return PreparedSalesOrderRequest(
            customer_name=data.get("customer_name", ""),
            company=data.get("company", request.company),
            currency=data.get("currency", request.currency),
            items=items,
            matched_customer_id=None,
            notes=data.get("notes"),
        )
