from fastapi import APIRouter, UploadFile, File, HTTPException
import tempfile
import os
import json

from paddleocr import PaddleOCR
from groq import Groq

router = APIRouter()

client = Groq(
    api_key="your_groq_api_key_here"
)

ocr = PaddleOCR(
    use_angle_cls=True,
    lang="en"
)

PROMPT = """
You are a receipt extraction system.

Extract all purchased products and quantities from OCR text.

Rules:

* Extract only actual purchased products or services.
* Return one JSON object per product.
* Merge product names that span multiple lines.
* Do not split a single product into multiple products.


Quantity:

* Use the quantity shown for the product.

* Hardware receipts may place quantity at the beginning of the line.
  Example:
  2 1" TOWEL ROD BRACKET
  → name = 1" TOWEL ROD BRACKET
  → quantity = 2

* If no Qty column exists, check whether a quantity is directly associated with the product.
  Examples:
  1x Chicken Burger → quantity = 1
  2x Coke → quantity = 2

* If a quantity marker such as 1x, 2x, 3x appears before a product code or barcode and the next line contains the product name, use that number as the quantity.

* Only return null when the quantity cannot be determined with reasonable confidence.

* Do not use prices, totals, dimensions, SKU numbers, barcodes, or product codes as quantities.

Ignore:

* store information
* addresses
* phone numbers
* tax information
* receipt numbers
* payment information
* thank-you messages

Do not extract:

* OCR garbage
* Type 1, Type 2
* ITEM 238, ITEM 1033
* S068
* product codes without a product name

Extract Product Names Correctly:

* When you see "Add Vegetable" → extract as "Vegetable" (remove the "Add" prefix)
* When you see "Extra Cheese" → extract as "Cheese" (remove the "Extra" prefix)
* When you see "Add Chicken" → extract as "Chicken" (remove the "Add" prefix)
* When you see "Extra Rice" → extract as "Rice" (remove the "Extra" prefix)
* Strip "Add", "Extra", "With" prefixes to get the actual product name
* But ONLY if they appear as standalone products with quantity, NOT as modifiers to another item

DO extract - Vegetables and Produce:

* Vegetable, VEGETABLES, Vegetables (as standalone products)
* Carrots, Tomatoes, Cucumber, Lettuce, Spinach, Apples, Oranges, Mango, etc.
* Cheese, Rice, Chicken, Egg (when standalone, after stripping "Add"/"Extra" prefix)
* Side dishes: rice, noodles, salad (when sold separately with quantity)

Fuel receipts:

* Fuel is a valid product.
* Use litres as quantity when clearly shown.

Return ONLY valid JSON:

{
  "products": [
    {
      "name": "product name",
      "quantity": 1
    }
  ]
}
"""


@router.post("/extract-receipt")
async def extract_receipt(file: UploadFile = File(...)):

    if not file.filename.lower().endswith((".jpg", ".jpeg", ".png")):
        raise HTTPException(
            status_code=400,
            detail="Only JPG, JPEG and PNG files are allowed."
        )

    temp_path = None

    try:
        # Save uploaded image temporarily
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=os.path.splitext(file.filename)[1]
        ) as temp:

            temp.write(await file.read())
            temp_path = temp.name

        # OCR
        ocr_result = ocr.ocr(temp_path, cls=True)

        lines = []

        if ocr_result and ocr_result[0]:
            for item in ocr_result[0]:
                text = item[1][0]
                lines.append(text)

        receipt_text = "\n".join(lines)

        # Debug (optional)
        print("\n" + "=" * 80)
        print(receipt_text)
        print("=" * 80 + "\n")

        # Send to Groq
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": PROMPT + "\n\nReceipt:\n" + receipt_text
                }
            ],
            temperature=0
        )

        content = response.choices[0].message.content

        # Remove markdown if present
        content = content.replace("```json", "")
        content = content.replace("```", "")
        content = content.strip()

        try:
            parsed = json.loads(content)

            if isinstance(parsed, dict):
                if "products" in parsed:
                    products = parsed["products"]
                else:
                    products = []

            elif isinstance(parsed, list):
                products = parsed

            else:
                products = []

        except json.JSONDecodeError as e:

            print("JSON Parse Error")
            print(content[:100])
            print(e)

            # Exact fallback from working pipeline
            fallback_products = []

            ignore_words = [
                "GST", "TOTAL", "SUBTOTAL", "TAX",
                "CASH", "CHANGE", "THANK", "TEL",
                "FAX", "DATE", "INVOICE", "CARD",
                "PAYMENT", "CASHIER", "AMOUNT",
                "ROUNDING", "VISA", "SUMMARY",
                "EMAIL", "WWW", "RM", "TRACE",
                "SHOPPING", "RETURNABLE"
            ]

            for line in lines:

                line = line.strip()

                if len(line) < 4:
                    continue

                upper = line.upper()

                if any(word in upper for word in ignore_words):
                    continue

                cleaned_line = (
                    line.replace('.', '')
                    .replace('(', '')
                    .replace(')', '')
                )

                if cleaned_line.isdigit():
                    continue

                if any(char.isalpha() for char in line):

                    fallback_products.append({
                        "name": line,
                        "quantity": 1
                    })

            products = fallback_products

            print("Fallback extraction used")

        return {
            "filename": file.filename,
            "products": products
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)