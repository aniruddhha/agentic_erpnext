from fastapi import FastAPI, HTTPException, Query

from app.config import settings
from app.deepseek_client import DeepSeekClient
from app.erpnext import ERPNextClient
from app.erpnext_customer import ERPNextCustomerService
from app.erpnext_sales_invoice import ERPNextSalesInvoiceService
from app.erpnext_sales_order import ERPNextSalesOrderService
from app.schemas import (
    CustomerSearchResponse,
    NaturalLanguageRequest,
    PreparedSalesOrderRequest,
    SalesInvoiceSummary,
    SalesOrderSummary,
    WorkflowRunRequest,
    WorkflowRunResponse,
)

app = FastAPI(title=settings.app_name, version="0.3.0")
client = ERPNextClient()
customer_service = ERPNextCustomerService(client)
sales_order_service = ERPNextSalesOrderService(client)
sales_invoice_service = ERPNextSalesInvoiceService(client)
deepseek = DeepSeekClient()


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "app": settings.app_name}


@app.get("/customers/search", response_model=CustomerSearchResponse)
async def search_customers(customer_name: str = Query(min_length=1)) -> CustomerSearchResponse:
    return await customer_service.search_customers(customer_name)


@app.post("/workflow/prepare-from-text", response_model=PreparedSalesOrderRequest)
async def prepare_from_text(request: NaturalLanguageRequest) -> PreparedSalesOrderRequest:
    try:
        prepared = deepseek.prepare_sales_order(request)
        matched_customer_id, resolution_note = await customer_service.resolve_customer(prepared.customer_name)
        if resolution_note:
            prepared.notes = f"{prepared.notes or ''} {resolution_note}".strip()
        prepared.matched_customer_id = matched_customer_id
        return prepared
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/workflow/create-sales-order", response_model=SalesOrderSummary)
async def create_sales_order(request: PreparedSalesOrderRequest) -> SalesOrderSummary:
    try:
        return await sales_order_service.create_sales_order(request)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/workflow/create-sales-order-from-text", response_model=WorkflowRunResponse)
async def create_sales_order_from_text(request: NaturalLanguageRequest) -> WorkflowRunResponse:
    try:
        prepared = deepseek.prepare_sales_order(request)
        matched_customer_id, resolution_note = await customer_service.resolve_customer(prepared.customer_name)
        if resolution_note:
            prepared.notes = f"{prepared.notes or ''} {resolution_note}".strip()
        prepared.matched_customer_id = matched_customer_id

        print(f"Prepared Sales Order Request: {prepared}")
        sales_order = await sales_order_service.create_sales_order(prepared)
        return WorkflowRunResponse(prepared_request=prepared, sales_order=sales_order, sales_invoice=None)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/workflow/submit-sales-order/{sales_order_name}", response_model=SalesOrderSummary)
async def submit_sales_order(sales_order_name: str) -> SalesOrderSummary:
    try:
        return await sales_order_service.submit_sales_order(sales_order_name)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/workflow/generate-sales-invoice/{sales_order_name}", response_model=SalesInvoiceSummary)
async def generate_sales_invoice(sales_order_name: str) -> SalesInvoiceSummary:
    try:
        return await sales_invoice_service.generate_sales_invoice(sales_order_name)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/workflow/run-end-to-end", response_model=WorkflowRunResponse)
async def run_end_to_end(request: WorkflowRunRequest) -> WorkflowRunResponse:
    try:
        sales_order = await sales_order_service.create_sales_order(request.prepared_request)
        if request.submit_sales_order:
            sales_order = await sales_order_service.submit_sales_order(sales_order.name)
        sales_invoice = None
        if request.generate_sales_invoice:
            sales_invoice = await sales_invoice_service.generate_sales_invoice(sales_order.name)
        return WorkflowRunResponse(
            prepared_request=request.prepared_request,
            sales_order=sales_order,
            sales_invoice=sales_invoice,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/workflow/run-from-text", response_model=WorkflowRunResponse)
async def run_from_text(request: NaturalLanguageRequest) -> WorkflowRunResponse:
    try:
        prepared = deepseek.prepare_sales_order(request)
        matched_customer_id, resolution_note = await customer_service.resolve_customer(prepared.customer_name)
        if resolution_note:
            prepared.notes = f"{prepared.notes or ''} {resolution_note}".strip()
        prepared.matched_customer_id = matched_customer_id

        sales_order = await sales_order_service.create_sales_order(prepared)
        sales_order = await sales_order_service.submit_sales_order(sales_order.name)
        sales_invoice = await sales_invoice_service.generate_sales_invoice(sales_order.name)
        return WorkflowRunResponse(
            prepared_request=prepared,
            sales_order=sales_order,
            sales_invoice=sales_invoice,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
