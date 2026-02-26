import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

PRODUCTS = {
    "Electronics": {
        "USB Cable": 199,
        "Earphones": 499,
        "Power Bank": 1299,
        "Mouse": 399,
        "Keyboard": 799,
    },
    "Dairy Products": {
        "Milk (1L)": 60,
        "Curd (500g)": 45,
        "Paneer (200g)": 90,
        "Butter (100g)": 55,
        "Cheese Slice": 80,
    },
    "Raw Food": {
        "Rice (1kg)": 70,
        "Wheat Flour (1kg)": 55,
        "Dal (1kg)": 110,
        "Sugar (1kg)": 50,
        "Salt (1kg)": 22,
    },
    "Bathroom Products": {
        "Soap": 35,
        "Shampoo": 120,
        "Toothpaste": 95,
        "Toothbrush": 30,
        "Detergent": 85,
    }
}

GST_PERCENT = 5  # you can change to 0 if you don't want GST


class ShoppingCartApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Shopping Cart - Tkinter")
        self.root.geometry("900x520")
        self.root.resizable(False, False)

        # cart: {product_name: {"category":..., "price":..., "qty":...}}
        self.cart = {}

        self.build_ui()

    def build_ui(self):
        # Left: product selection
        left = tk.Frame(self.root, padx=12, pady=12)
        left.place(x=0, y=0, width=420, height=520)

        tk.Label(left, text="Shopping Menu", font=("Arial", 18, "bold")).pack(pady=(0, 12))

        tk.Label(left, text="Category", font=("Arial", 11)).pack(anchor="w")
        self.category_var = tk.StringVar(value=list(PRODUCTS.keys())[0])
        self.category_cb = ttk.Combobox(left, textvariable=self.category_var, state="readonly",
                                        values=list(PRODUCTS.keys()), width=35)
        self.category_cb.pack(pady=6, anchor="w")
        self.category_cb.bind("<<ComboboxSelected>>", lambda e: self.load_products())

        tk.Label(left, text="Product", font=("Arial", 11)).pack(anchor="w", pady=(10, 0))
        self.product_var = tk.StringVar()
        self.product_cb = ttk.Combobox(left, textvariable=self.product_var, state="readonly", width=35)
        self.product_cb.pack(pady=6, anchor="w")
        self.product_cb.bind("<<ComboboxSelected>>", lambda e: self.show_price())

        self.price_label = tk.Label(left, text="Price: ₹0", font=("Arial", 12, "bold"))
        self.price_label.pack(anchor="w", pady=(10, 0))

        tk.Label(left, text="Quantity", font=("Arial", 11)).pack(anchor="w", pady=(10, 0))
        self.qty_var = tk.StringVar(value="1")
        qty_entry = tk.Entry(left, textvariable=self.qty_var, width=10, font=("Arial", 12))
        qty_entry.pack(anchor="w", pady=6)

        tk.Button(left, text="Add to Cart", width=18, height=2, command=self.add_to_cart).pack(pady=(14, 6))
        tk.Button(left, text="Clear Selection", width=18, height=2, command=self.clear_selection).pack(pady=6)

        # Customer details
        tk.Label(left, text="Customer Name", font=("Arial", 11)).pack(anchor="w", pady=(18, 0))
        self.customer_var = tk.StringVar()
        tk.Entry(left, textvariable=self.customer_var, width=38, font=("Arial", 12)).pack(anchor="w", pady=6)

        # Right: cart table + totals
        right = tk.Frame(self.root, padx=12, pady=12)
        right.place(x=420, y=0, width=480, height=520)

        tk.Label(right, text="Cart", font=("Arial", 18, "bold")).pack(pady=(0, 10))

        cols = ("Product", "Price", "Qty", "Total")
        self.tree = ttk.Treeview(right, columns=cols, show="headings", height=12)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=105, anchor="center")
        self.tree.column("Product", width=150, anchor="w")
        self.tree.pack(pady=6)

        btn_row = tk.Frame(right)
        btn_row.pack(pady=8)
        tk.Button(btn_row, text="Remove Selected", width=16, command=self.remove_selected).grid(row=0, column=0, padx=6)
        tk.Button(btn_row, text="Update Qty", width=16, command=self.update_qty_popup).grid(row=0, column=1, padx=6)

        # totals box
        totals = tk.Frame(right, bd=1, relief="solid", padx=10, pady=10)
        totals.pack(fill="x", pady=(10, 6))

        self.subtotal_var = tk.StringVar(value="0")
        self.gst_var = tk.StringVar(value="0")
        self.grand_var = tk.StringVar(value="0")

        tk.Label(totals, text="Subtotal:", font=("Arial", 11)).grid(row=0, column=0, sticky="w")
        tk.Label(totals, textvariable=self.subtotal_var, font=("Arial", 11, "bold")).grid(row=0, column=1, sticky="e")

        tk.Label(totals, text=f"GST ({GST_PERCENT}%):", font=("Arial", 11)).grid(row=1, column=0, sticky="w", pady=4)
        tk.Label(totals, textvariable=self.gst_var, font=("Arial", 11, "bold")).grid(row=1, column=1, sticky="e")

        tk.Label(totals, text="Grand Total:", font=("Arial", 12)).grid(row=2, column=0, sticky="w", pady=4)
        tk.Label(totals, textvariable=self.grand_var, font=("Arial", 12, "bold")).grid(row=2, column=1, sticky="e")

        totals.grid_columnconfigure(0, weight=1)
        totals.grid_columnconfigure(1, weight=1)

        action_row = tk.Frame(right)
        action_row.pack(pady=10)
        tk.Button(action_row, text="Generate Bill", width=16, height=2, command=self.generate_bill).grid(row=0, column=0, padx=8)
        tk.Button(action_row, text="Clear Cart", width=16, height=2, command=self.clear_cart).grid(row=0, column=1, padx=8)

        self.load_products()

    # ---------- Product loading ----------
    def load_products(self):
        cat = self.category_var.get()
        items = list(PRODUCTS.get(cat, {}).keys())
        self.product_cb["values"] = items
        self.product_var.set(items[0] if items else "")
        self.show_price()

    def show_price(self):
        cat = self.category_var.get()
        prod = self.product_var.get()
        price = PRODUCTS.get(cat, {}).get(prod, 0)
        self.price_label.config(text=f"Price: ₹{price}")

    # ---------- Cart operations ----------
    def add_to_cart(self):
        cat = self.category_var.get()
        prod = self.product_var.get()

        if not prod:
            messagebox.showwarning("Select Product", "Please select a product.")
            return

        qty_text = self.qty_var.get().strip()
        if not qty_text.isdigit() or int(qty_text) <= 0:
            messagebox.showwarning("Invalid Quantity", "Enter a valid quantity (1,2,3...).")
            return

        qty = int(qty_text)
        price = PRODUCTS[cat][prod]

        if prod in self.cart:
            self.cart[prod]["qty"] += qty
        else:
            self.cart[prod] = {"category": cat, "price": price, "qty": qty}

        self.refresh_cart()

    def refresh_cart(self):
        for i in self.tree.get_children():
            self.tree.delete(i)

        subtotal = 0
        for prod, info in self.cart.items():
            price = info["price"]
            qty = info["qty"]
            total = price * qty
            subtotal += total
            self.tree.insert("", "end", values=(prod, price, qty, total))

        gst = round(subtotal * GST_PERCENT / 100, 2)
        grand = round(subtotal + gst, 2)

        self.subtotal_var.set(f"₹{subtotal}")
        self.gst_var.set(f"₹{gst}")
        self.grand_var.set(f"₹{grand}")

    def remove_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select Item", "Please select an item to remove.")
            return

        for item in selected:
            prod = self.tree.item(item)["values"][0]
            if prod in self.cart:
                del self.cart[prod]

        self.refresh_cart()

    def update_qty_popup(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select Item", "Please select an item to update.")
            return

        item = selected[0]
        prod = self.tree.item(item)["values"][0]

        win = tk.Toplevel(self.root)
        win.title("Update Quantity")
        win.geometry("300x160")
        win.resizable(False, False)

        tk.Label(win, text=f"Product: {prod}", font=("Arial", 12, "bold")).pack(pady=10)
        tk.Label(win, text="New Quantity:", font=("Arial", 11)).pack()

        qv = tk.StringVar(value=str(self.cart[prod]["qty"]))
        tk.Entry(win, textvariable=qv, font=("Arial", 12), justify="center", width=10).pack(pady=8)

        def save():
            t = qv.get().strip()
            if not t.isdigit() or int(t) <= 0:
                messagebox.showwarning("Invalid", "Quantity must be 1 or more.")
                return
            self.cart[prod]["qty"] = int(t)
            win.destroy()
            self.refresh_cart()

        tk.Button(win, text="Save", width=12, command=save).pack(pady=10)

    def clear_cart(self):
        self.cart.clear()
        self.refresh_cart()

    def clear_selection(self):
        self.qty_var.set("1")
        self.load_products()

    # ---------- Bill ----------
    def generate_bill(self):
        if not self.cart:
            messagebox.showwarning("Empty Cart", "Cart is empty. Add products first.")
            return

        customer = self.customer_var.get().strip() or "Customer"
        now = datetime.now().strftime("%d-%m-%Y %I:%M %p")

        # build bill text
        lines = []
        lines.append("========= SHOPPING BILL =========")
        lines.append(f"Customer: {customer}")
        lines.append(f"Date/Time: {now}")
        lines.append("---------------------------------")
        lines.append(f"{'Item':20} {'Qty':>3} {'Rate':>6} {'Amt':>7}")
        lines.append("---------------------------------")

        subtotal = 0
        for prod, info in self.cart.items():
            qty = info["qty"]
            rate = info["price"]
            amt = qty * rate
            subtotal += amt
            lines.append(f"{prod[:20]:20} {qty:>3} {rate:>6} {amt:>7}")

        gst = round(subtotal * GST_PERCENT / 100, 2)
        grand = round(subtotal + gst, 2)

        lines.append("---------------------------------")
        lines.append(f"Subtotal: ₹{subtotal}")
        lines.append(f"GST({GST_PERCENT}%): ₹{gst}")
        lines.append(f"Grand Total: ₹{grand}")
        lines.append("=================================")

        bill_text = "\n".join(lines)

        # show bill window
        win = tk.Toplevel(self.root)
        win.title("Bill")
        win.geometry("420x520")

        txt = tk.Text(win, font=("Consolas", 11))
        txt.pack(fill="both", expand=True, padx=10, pady=10)
        txt.insert("end", bill_text)
        txt.config(state="disabled")

        def save_bill():
            fname = f"bill_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            with open(fname, "w", encoding="utf-8") as f:
                f.write(bill_text)
            messagebox.showinfo("Saved", f"Bill saved as {fname}")

        btns = tk.Frame(win)
        btns.pack(pady=6)
        tk.Button(btns, text="Save as TXT", width=14, command=save_bill).grid(row=0, column=0, padx=6)
        tk.Button(btns, text="Close", width=14, command=win.destroy).grid(row=0, column=1, padx=6)


if __name__ == "__main__":
    root = tk.Tk()
    app = ShoppingCartApp(root)
    root.mainloop()