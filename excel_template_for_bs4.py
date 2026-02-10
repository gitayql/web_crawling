import json
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import datetime


def create_excel_template(products, filename='amazon_products.xlsx'):
    """Buat template Excel profesional"""

    # Convert ke DataFrame
    df = pd.DataFrame(products)

    # Buat workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Amazon Products"

    # HEADER STYLE
    header_font = Font(name='Calibri', size=12, bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
    header_alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

    # DATA STYLE
    data_font = Font(name='Calibri', size=11)
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    # Tulis header
    headers = [
        'No', 'Product ID', 'Product Name', 'Price (SGD)',
        'Rating', 'Reviews', 'Product URL', 'Image URL',
        'Platform', 'Scraped Date'
    ]

    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = border

    # Tulis data
    for i, product in enumerate(products, 1):
        row = i + 1

        ws.cell(row=row, column=1, value=i).border = border  # No

        # Product ID
        ws.cell(row=row, column=2, value=product.get('product_id', 'N/A')).border = border

        # Product Name (dengan hyperlink jika ada URL)
        name = product.get('name', 'N/A')
        url = product.get('product_url', '')
        if url and url != 'N/A':
            ws.cell(row=row, column=3, value=name).hyperlink = url
            ws.cell(row=row, column=3).font = Font(color='0563C1', underline='single')
        else:
            ws.cell(row=row, column=3, value=name)
        ws.cell(row=row, column=3).border = border

        # Price
        price = product.get('price', 'N/A')
        ws.cell(row=row, column=4, value=price).border = border
        if price != 'N/A' and isinstance(price, str):
            try:
                # Coba konversi ke float untuk formatting
                price_num = float(price.replace('S$', '').replace('$', ''))
                ws.cell(row=row, column=4, value=price_num)
                ws.cell(row=row, column=4).number_format = '"S$"#,##0.00'
            except:
                pass

        # Rating
        rating = product.get('rating', 'N/A')
        ws.cell(row=row, column=5, value=rating).border = border
        if rating != 'N/A':
            try:
                rating_num = float(rating)
                ws.cell(row=row, column=5, value=rating_num)
                ws.cell(row=row, column=5).number_format = '0.0'
            except:
                pass

        # Reviews
        reviews = product.get('review_count', 'N/A')
        ws.cell(row=row, column=6, value=reviews).border = border

        # Product URL (full link)
        ws.cell(row=row, column=7, value=url).border = border
        if url and url != 'N/A':
            ws.cell(row=row, column=7).hyperlink = url
            ws.cell(row=row, column=7).font = Font(color='0563C1', underline='single')

        # Image URL
        img_url = product.get('image_url', 'N/A')
        ws.cell(row=row, column=8, value=img_url).border = border
        if img_url and img_url != 'N/A':
            ws.cell(row=row, column=8).hyperlink = img_url
            ws.cell(row=row, column=8).font = Font(color='0563C1', underline='single')

        # Platform
        ws.cell(row=row, column=9, value=product.get('platform', 'N/A')).border = border

        # Scraped Date
        ws.cell(row=row, column=10, value=product.get('scraped_at', 'N/A')).border = border

    # Auto adjust column widths
    for column in ws.columns:
        max_length = 0
        column_letter = get_column_letter(column[0].column)

        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass

        adjusted_width = min(max_length + 2, 50)  # Max width 50
        ws.column_dimensions[column_letter].width = adjusted_width

    # Buat sheet "Summary"
    summary_ws = wb.create_sheet("Summary")

    # Summary data
    summary_data = [
        ['Report Summary', ''],
        ['Generated Date', datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
        ['Total Products', len(products)],
        ['Platform', 'Amazon Singapore'],
        ['', ''],
        ['Price Statistics', ''],
        ['Average Price', '=AVERAGE(Amazon!D2:D' + str(len(products) + 1) + ')'],
        ['Highest Price', '=MAX(Amazon!D2:D' + str(len(products) + 1) + ')'],
        ['Lowest Price', '=MIN(Amazon!D2:D' + str(len(products) + 1) + ')'],
        ['', ''],
        ['Rating Statistics', ''],
        ['Average Rating', '=AVERAGE(Amazon!E2:E' + str(len(products) + 1) + ')'],
        ['Products with Rating >= 4', f'=COUNTIF(Amazon!E2:E{len(products) + 1},">=4")'],
    ]

    for row_idx, row_data in enumerate(summary_data, 1):
        for col_idx, value in enumerate(row_data, 1):
            cell = summary_ws.cell(row=row_idx, column=col_idx, value=value)

            # Style untuk judul
            if row_idx == 1:
                cell.font = Font(bold=True, size=14)
            elif value in ['Price Statistics', 'Rating Statistics']:
                cell.font = Font(bold=True, size=12)

    # Simpan file
    wb.save(filename)
    print(f"Excel file saved: {filename}")
    print(f"Sheets: Amazon Products, Summary")
    print(f"Total products: {len(products)}")


def main():
    # Baca data dari JSON
    try:
        with open('amazon_products.json', 'r', encoding='utf-8') as f:
            products = json.load(f)

        # Buat Excel
        create_excel_template(products)

        # Buat juga CSV sederhana
        df = pd.DataFrame(products)
        df.to_csv('amazon_products_simple.csv', index=False, encoding='utf-8')
        print(f"✅ CSV file saved: amazon_products_simple.csv")

    except FileNotFoundError:
        print("File amazon_products.json not found!")
        print("Run the scraper first to generate data")


if __name__ == "__main__":
    main()