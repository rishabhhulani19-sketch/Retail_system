import os

def generate_receipt(invoice):
    try:
        folder_path = os.path.join("bills", invoice.date)
        os.makedirs(folder_path, exist_ok=True)

        file_path = os.path.join(folder_path, f"{invoice.invoice_no}.txt")

        lines = [
            "=" * 42,
            "            RETAIL SHOP RECEIPT           ",
            "=" * 42,
            f"Invoice No : {invoice.invoice_no}",
            f"Date       : {invoice.date}",
            f"Customer   : {invoice.customer.name} ({invoice.customer.phone})",
            "-" * 42,
            f"{'Item':<18}{'Qty':>5}{'Price':>9}{'Total':>10}",
            "-" * 42
        ]

        for product, qty in invoice.items:
            total = product.price * qty
            lines.append(f"{product.name:<18}{qty:>5}{product.price:>9.2f}{total:>10.2f}")

        lines.extend([
            "-" * 42,
            f"{'GRAND TOTAL':<32}{invoice.calculate_total():>10.2f}",
            "=" * 42,
            "        Thank you for shopping!           "
        ])

        with open(file_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        print(f"રસીદ સફળતાપૂર્વક સેવ થઈ છે: {file_path}")
        return file_path
    except OSError as e:
        print(f"[File Error] રસીદ ફાઇલ બનાવવામાં સમસ્યા આવી: {e}")
        return None