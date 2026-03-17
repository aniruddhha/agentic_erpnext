from decimal import Decimal

from pydantic import BaseModel, Field


class ItemInput(BaseModel):
    item_code: str = Field(min_length=1)
    qty: Decimal = Field(gt=0)
    rate: Decimal = Field(ge=0)
    warehouse: str | None = None

class CustomerSummary(BaseModel):
    name: str
    customer_name: str | None = None
    customer_group: str | None = None
    territory: str | None = None
    disabled: int | None = None


class CustomerSearchResponse(BaseModel):
    customers: list[CustomerSummary]


class SalesOrderRequest(BaseModel):
    customer_name: str = Field(min_length=1)
    company: str = Field(min_length=1)
    currency: str = Field(default="INR", min_length=1)
    items: list[ItemInput] = Field(min_length=1)


class PreparedSalesOrderRequest(SalesOrderRequest):
    matched_customer_id: str | None = None
    notes: str | None = None


class NaturalLanguageRequest(BaseModel):
    user_text: str = Field(min_length=5)
    company: str = Field(min_length=1)
    currency: str = Field(default="INR", min_length=1)


class SalesOrderSummary(BaseModel):
    name: str
    customer: str | None = None
    company: str | None = None
    currency: str | None = None
    grand_total: Decimal | None = None
    status: str | None = None
    docstatus: int | None = None


class SalesInvoiceSummary(BaseModel):
    name: str
    customer: str | None = None
    company: str | None = None
    currency: str | None = None
    grand_total: Decimal | None = None
    outstanding_amount: Decimal | None = None
    status: str | None = None
    docstatus: int | None = None


class WorkflowRunRequest(BaseModel):
    prepared_request: PreparedSalesOrderRequest
    submit_sales_order: bool = True
    generate_sales_invoice: bool = True


class WorkflowRunResponse(BaseModel):
    prepared_request: PreparedSalesOrderRequest
    sales_order: SalesOrderSummary
    sales_invoice: SalesInvoiceSummary | None = None
