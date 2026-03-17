# ERPNext AI Simple DeepSeek

This is a simple proof-of-concept project.

It shows this idea:
- user types plain English
- DeepSeek converts it into structured order data
- Python validates the data with Pydantic
- Python creates the Sales Order in ERPNext
- optional full flow can also submit the order and generate a Sales Invoice

## Python

Tested target: Python 3.13.7

## Setup

1. Create virtual environment
2. Install dependencies from `requirements.txt`
3. Copy `.env.example` to `.env`
4. Fill ERPNext and DeepSeek values
5. Run app with uvicorn

## Important endpoints

- `GET /health`
- `GET /customers/search?customer_name=...`
- `POST /workflow/prepare-from-text`
- `POST /workflow/create-sales-order`
- `POST /workflow/create-sales-order-from-text`
- `POST /workflow/run-from-text`

## Best endpoint for your current goal

Use:

`POST /workflow/create-sales-order-from-text`

This takes one plain English sentence, calls DeepSeek, and directly creates a Sales Order in ERPNext.

So after the request succeeds, you should see a new Sales Order in the ERPNext UI.

## Full flow endpoint

Use:

`POST /workflow/run-from-text`

This does:
- prepare from text
- create sales order
- submit sales order
- generate sales invoice

So after it succeeds, you should see both:
- Sales Order
- Sales Invoice

## Example request body

```json
{
  "user_text": "Create a sales order for Grant Plastics Ltd. for 2 units of SKU004 at rate 12000 and 1 unit of SKU008 at rate 5555",
  "company": "Your Company Name",
  "currency": "INR"
}
```

## Notes

This project is intentionally simple.
It is not production grade.
It is made to help you understand the idea first.
