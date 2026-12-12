RED = "\033[91m"
YELLOW = "\033[93m"
GREEN = "\033[92m"
RESET = "\033[0m"

LOW_STOCK_LIMIT = 15

medicines = [
    {
        "name": "calpol 500mg",
        "batch": "B101",
        "qty": 10,
        "expiry": "2026-11-20",
        "distributor": "Apex Pharma Distributors",
        "rack": "R1-A",
    },
    {
        "name": "calpol 500mg",
        "batch": "B102",
        "qty": 30,
        "expiry": "2026-12-28",
        "distributor": "Apex Pharma Distributors",
        "rack": "R1-B",
    },
    {
        "name": "Amoxyclav 250mg",
        "batch": "AR409",
        "qty": 45,
        "expiry": "2027-08-15",
        "distributor": "Medico Wholesale House",
        "rack": "R3-C",
    },
]


def line(char="-", width=92):
    print(char * width)


def get_status_tag(med, today_str, near_str):
    exp = med["expiry"]
    if exp < today_str:
        color = RED
        label = "EXPIRED"
    elif exp <= near_str:
        color = YELLOW
        label = "NEAR EXPIRY"
    else:
        color = GREEN
        label = "OK"

    if med["qty"] <= LOW_STOCK_LIMIT:
        label = label + " [LOW]"

    return color + "[" + label + "]" + RESET


def add_batch():
    name = input("Medicine name: ").strip()
    batch = input("Batch number: ").strip()

    for med in medicines:
        if med["batch"].lower() == batch.lower():
            print("Batch already exists.")
            return

    try:
        qty = int(input("Quantity: "))
    except ValueError:
        print("Quantity must be a valid whole number.")
        return

    expiry = input("Expiry date (YYYY-MM-DD): ").strip()
    distributor = input("Distributor name: ").strip()
    rack = input("Rack location: ").strip()

    if not name or not batch or qty <= 0 or not expiry or not distributor or not rack:
        print("Please enter valid details in all fields.")
        return

    medicines.append({
        "name": name,
        "batch": batch,
        "qty": qty,
        "expiry": expiry,
        "distributor": distributor,
        "rack": rack,
    })
    print("Batch added successfully.")


def sell_nearest_expiry():
    med_name = input("Medicine name to sell (nearest expiry first): ").strip().lower()
    try:
        sell_qty = int(input("Quantity to sell: "))
    except ValueError:
        print("Quantity must be a valid whole number.")
        return

    if not med_name or sell_qty <= 0:
        print("Enter a valid medicine name and quantity greater than 0.")
        return

    matches = [m for m in medicines if m["name"].lower() == med_name and m["qty"] > 0]
    total_avail = sum(m["qty"] for m in matches)

    if sell_qty > total_avail:
        print("Insufficient stock. Total available across batches:", total_avail)
        return

    # Sort nearest expiry first (FEFO)
    matches.sort(key=lambda x: x["expiry"])
    rem = sell_qty

    for m in matches:
        if rem == 0:
            break
        if m["qty"] >= rem:
            m["qty"] -= rem
            print("Dispensed", rem, "units from Batch", m["batch"], "| Rack:", m["rack"], "| Exp:", m["expiry"])
            rem = 0
        else:
            taken = m["qty"]
            m["qty"] = 0
            rem -= taken
            print("Dispensed", taken, "units from Batch", m["batch"], "| Rack:", m["rack"], "| Exp:", m["expiry"])


def search_and_view_batches():
    kw = input("Search medicine name: ").strip().lower()

    unique_names = []
    for m in medicines:
        if kw in m["name"].lower() and m["name"] not in unique_names:
            unique_names.append(m["name"])

    if len(unique_names) == 0:
        print("No matching medicine found.")
        return

    print("\nMATCHING MEDICINES")
    line("-")
    for i in range(len(unique_names)):
        print(str(i + 1) + ".", unique_names[i])
    line("-")

    try:
        pick = int(input("Select medicine number (0 to cancel): "))
    except ValueError:
        print("Enter a valid number.")
        return

    if pick == 0 or pick < 1 or pick > len(unique_names):
        return

    selected_name = unique_names[pick - 1]
    today_str = input("Enter today's date (YYYY-MM-DD): ").strip()
    near_str = input("Enter near-expiry cutoff date (YYYY-MM-DD): ").strip()

    batches = [m for m in medicines if m["name"] == selected_name]
    batches.sort(key=lambda x: x["expiry"])

    print("\nBATCHES FOR:", selected_name)
    line("=")
    print(f"{'BATCH':<8} {'QTY':>5} {'RACK':<8} {'EXPIRY':<12} {'DISTRIBUTOR':<26} {'STATUS'}")
    line("-")

    for m in batches:
        status = get_status_tag(m, today_str, near_str)
        print(
            f"{m['batch']:<8} "
            f"{m['qty']:>5} "
            f"{m['rack']:<8} "
            f"{m['expiry']:<12} "
            f"{m['distributor']:<26} "
            f"{status}"
        )
    line("=")


def view_all_stock():
    today_str = input("Enter today's date (YYYY-MM-DD): ").strip()
    near_str = input("Enter near-expiry cutoff date (YYYY-MM-DD): ").strip()

    sorted_meds = sorted(medicines, key=lambda x: x["expiry"])

    print("\nALL INVENTORY (NEAREST EXPIRY FIRST)")
    line("=")
    print(f"{'MEDICINE':<18} {'BATCH':<7} {'QTY':>4} {'RACK':<7} {'EXPIRY':<11} {'DISTRIBUTOR':<22} {'STATUS'}")
    line("-")

    if len(sorted_meds) == 0:
        print("No batches in inventory.")
        line("=")
        return

    for m in sorted_meds:
        status = get_status_tag(m, today_str, near_str)
        print(
            f"{m['name']:<18} "
            f"{m['batch']:<7} "
            f"{m['qty']:>4} "
            f"{m['rack']:<7} "
            f"{m['expiry']:<11} "
            f"{m['distributor']:<22} "
            f"{status}"
        )
    line("=")


while True:
    print("\n=== PHARMACY INVENTORY & EXPIRY SYSTEM ===")
    print("1. Add Medicine Batch")
    print("2. Sell Medicine (Nearest Expiry First)")
    print("3. Search Medicine & View All Batches")
    print("4. View All Medicines (Nearest Expiry First)")
    print("5. Exit")

    choice = input("Enter choice (1-5): ").strip()

    if choice == "1":
        add_batch()
    elif choice == "2":
        sell_nearest_expiry()
    elif choice == "3":
        search_and_view_batches()
    elif choice == "4":
        view_all_stock()
    elif choice == "5":
        print("Exiting program.")
        break
    else:
        print("Invalid choice. Enter 1 to 5.")