from database import init_db
from models import Product, Customer, Invoice
from receipt import generate_receipt
from analytics import plot_top_selling_products


def seed_initial_products():
    """જો ડેટાબેઝ ખાલી હોય તો શરૂઆતની 3 પ્રોડક્ટ્સ ઉમેરે છે."""
    if not Product.get_all():
        sample_products = [
            Product("Milk 1L", 60.0, 50),
            Product("Bread Loaf", 40.0, 30),
            Product("Eggs (12pc)", 85.0, 40),
        ]
        for p in sample_products:
            p.save()


def show_products():
    products = Product.get_all()
    if not products:
        print("\nકોઈ પ્રોડક્ટ ઉપલબ્ધ નથી.")
        return
    print("\n" + "-" * 48)
    print(f"{'ID':<5}{'Product Name':<20}{'Price':>10}{'Stock':>10}")
    print("-" * 48)
    for p in products:
        print(f"{p.product_id:<5}{p.name:<20}{p.price:>10.2f}{p.stock:>10}")
    print("-" * 48)


def add_new_product():
    try:
        name = input("પ્રોડક્ટનું નામ: ")
        price = float(input("કિંમત (Price): "))
        stock = int(input("સ્ટોક જથ્થો (Stock): "))
        product = Product(name, price, stock)
        product.save()
        print(f"'{product.name}' સફળતાપૂર્વક ઉમેરાઈ/અપડેટ થઈ ગઈ છે!")
    except ValueError as e:
        print(f"[Input Error] યોગ્ય માહિતી દાખલ કરો: {e}")
    except Exception as e:
        print(f"[Error] અણધારી એરર આવી: {e}")


def create_new_bill():
    try:
        show_products()
        cust_name = input("\nગ્રાહકનું નામ: ")
        cust_phone = input("ગ્રાહકનો ફોન નંબર: ")
        customer = Customer(cust_name, cust_phone)
        customer.save()

        invoice = Invoice(customer)

        while True:
            prod_input = input("\nપ્રોડક્ટ ID નાખો (બિલ પૂરું કરવા '0' દબાવો): ").strip()
            if prod_input == "0":
                break

            try:
                prod_id = int(prod_input)
                product = Product.get_by_id(prod_id)
                if not product:
                    print("[Error] આ ID ની કોઈ પ્રોડક્ટ મળી નથી.")
                    continue

                qty = int(input(f"'{product.name}' નો જથ્થો (ઉપલબ્ધ: {product.stock}): "))
                invoice.add_item(product, qty)
                print(f"ઉમેરાયું: {product.name} x {qty}")
            except ValueError as e:
                print(f"[Input Error] {e}")

        if invoice.finalize_sale():
            generate_receipt(invoice)
            print(f"કુલ રકમ: ₹{invoice.calculate_total():.2f}")

    except ValueError as e:
        print(f"[Validation Error] {e}")
    except Exception as e:
        print(f"[Error] બિલ બનાવવામાં સમસ્યા આવી: {e}")


def run():
    try:
        init_db()
        seed_initial_products()

        while True:
            print("\n" + "=" * 40)
            print("   RETAIL SHOP INVENTORY & BILLING   ")
            print("=" * 40)
            print("1. બધી પ્રોડક્ટ્સ અને સ્ટોક જુઓ")
            print("2. નવી પ્રોડક્ટ ઉમેરો / સ્ટોક અપડેટ કરો")
            print("3. નવું બિલ બનાવો (.txt રસીદ)")
            print("4. ટોપ-સેલિંગ પ્રોડક્ટ ચાર્ટ બનાવો")
            print("5. બહાર નીકળો (Exit)")
            print("=" * 40)

            choice = input("તમારો વિકલ્પ પસંદ કરો (1-5): ").strip()

            if choice == "1":
                show_products()
            elif choice == "2":
                add_new_product()
            elif choice == "3":
                create_new_bill()
            elif choice == "4":
                plot_top_selling_products()
            elif choice == "5":
                print("પ્રોગ્રામ બંધ થઈ રહ્યો છે. આભાર!")
                break
            else:
                print("[Invalid Choice] કૃપા કરીને 1 થી 5 વચ્ચેનો નંબર પસંદ કરો.")

    except KeyboardInterrupt:
        print("\nપ્રોગ્રામ યુઝર દ્વારા બંધ કરવામાં આવ્યો.")
    except Exception as e:
        print(f"[Critical Error] સિસ્ટમ એરર: {e}")


if __name__ == "__main__":
    run()