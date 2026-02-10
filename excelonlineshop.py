import json
import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment


def excelonlineshop(json_file="scrapeme_products.json"):
    with open(json_file, "r", encoding="utf-8") as f:
        products = json.load(f)

    wb = Workbook()
    ws = wb.active
    ws.title = "Products"

    headers = [
        "No", "Product ID", "Product Name", "Price",
        "Rating", "Reviews", "Product URL",
        "Image URL", "Platform", "Scraped Date"
    ]

    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill("solid", fgColor="366092")

    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center")

    for i, p in enumerate(products, 1):
        ws.append([
            i,
            p["product_id"],
            p["name"],
            p["price"],
            p["rating"],
            p["review_count"],
            p["product_url"],
            p["image_url"],
            p["platform"],
            p["scraped_at"]
        ])

    # summary sheet
    ws2 = wb.create_sheet("Summary")
    ws2.append(["Generated", datetime.datetime.now()])
    ws2.append(["Total Products", len(products)])
    ws2.append(["Platform", "Scrapeme.live"])

    wb.save("scrapeme_products.xlsx")
    print("Excel saved: scrapeme_products.xlsx")


if __name__ == "__main__":
    excelonlineshop()
