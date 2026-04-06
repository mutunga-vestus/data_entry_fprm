
import customtkinter as ctk
from tkinter import messagebox, ttk
import psycopg2
import os

#DATABASE
def connect_db():
    return psycopg2.connect(
        dbname=os.environ.get('DB_NAME'),
        user=os.environ.get('DB_USER'),
        password=os.environ.get('DB_PASSWORD'),
        host=os.environ.get('DB_HOST'),
        port=os.environ.get('DB_PORT'),
    )

def create_tables():
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id SERIAL PRIMARY KEY,
        name TEXT NOT NULL,
        category TEXT,
        buying_price NUMERIC,
        selling_price NUMERIC,
        quantity INTEGER,
        supplier TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS purchases (
        id SERIAL PRIMARY KEY,
        product_id INT REFERENCES products(id),
        quantity INT,
        buying_price NUMERIC,
        total_cost NUMERIC,
        purchase_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS sales (
        id SERIAL PRIMARY KEY,
        product_id INTEGER REFERENCES products(id),
        quantity INTEGER,
        selling_price NUMERIC,
        total_amount NUMERIC,
        profit NUMERIC,
        sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)
    conn.commit()
    cur.close()
    conn.close()

#APP
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("Inventory Management System")
app.geometry("1200x700")

create_tables()

# BUTTONS
top_frame = ctk.CTkFrame(app, fg_color="#767a7e")  # Blue top menu
top_frame.pack(side="top", fill="x")

#MAIN FRAME
main_frame = ctk.CTkFrame(app, fg_color="#2b2b2b")
main_frame.pack(side="top", fill="both", expand=True)

# FRAMES
frame_products = ctk.CTkFrame(main_frame, fg_color="#2b2b2b")
frame_purchases = ctk.CTkFrame(main_frame, fg_color="#2b2b2b")
frame_sales = ctk.CTkFrame(main_frame, fg_color="#2b2b2b")
frame_products.pack(fill="both", expand=True)  # default visible

def show_frame(frame):
    for f in [frame_products, frame_purchases, frame_sales]:
        f.pack_forget()
    frame.pack(fill="both", expand=True)

# Buttons at top, evenly spaced
btn_products = ctk.CTkButton(top_frame, text="Products", width=200, command=lambda: show_frame(frame_products))
btn_purchases = ctk.CTkButton(top_frame, text="Purchases", width=200, command=lambda: show_frame(frame_purchases))
btn_sales = ctk.CTkButton(top_frame, text="Sales", width=200, command=lambda: show_frame(frame_sales))

btn_products.pack(side="left", expand=True, padx=50, pady=10)
btn_purchases.pack(side="left", expand=True, padx=50, pady=10)
btn_sales.pack(side="left", expand=True, padx=50, pady=10)

#PRODUCTS
def add_product():
    try:
        conn = connect_db()
        cur = conn.cursor()
        cur.execute("""
        INSERT INTO products (name, category, buying_price, selling_price, quantity, supplier)
        VALUES (%s,%s,%s,%s,%s,%s)
        """, (
            entry_name.get(),
            entry_category.get(),
            entry_buying.get(),
            entry_selling.get(),
            entry_quantity.get(),
            entry_supplier.get()
        ))
        conn.commit()
        conn.close()
        load_products()
        load_products_combo()
        messagebox.showinfo("Success", "Product added")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def load_products():
    for row in product_table.get_children():
        product_table.delete(row)
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM products ORDER BY id DESC")
    for row in cur.fetchall():
        product_table.insert("", "end", values=row[:7])
    conn.close()

# Product form
form_p = ctk.CTkFrame(frame_products, fg_color="#767a7e")
form_p.pack(side="left", fill="y", padx=15, pady=15)
ctk.CTkLabel(form_p, text="Add Product", font=("Arial", 18, "bold")).pack(pady=10)
entry_name = ctk.CTkEntry(form_p, placeholder_text="Name")
entry_name.pack(pady=8, padx=10)
entry_category = ctk.CTkEntry(form_p, placeholder_text="Category")
entry_category.pack(pady=8, padx=10)
entry_buying = ctk.CTkEntry(form_p, placeholder_text="Buying Price")
entry_buying.pack(pady=8, padx=10)
entry_selling = ctk.CTkEntry(form_p, placeholder_text="Selling Price")
entry_selling.pack(pady=8, padx=10)
entry_quantity = ctk.CTkEntry(form_p, placeholder_text="Quantity")
entry_quantity.pack(pady=8, padx=10)
entry_supplier = ctk.CTkEntry(form_p, placeholder_text="Supplier")
entry_supplier.pack(pady=8, padx=10)
ctk.CTkButton(form_p, text="Add Product", command=add_product).pack(pady=15)

# Product table
table_frame_p = ctk.CTkFrame(frame_products, fg_color="#424242")
table_frame_p.pack(fill="both", expand=True, padx=15, pady=15)
ctk.CTkLabel(table_frame_p, text="Product List", font=("Arial", 16, "bold")).pack(pady=5)
product_table = ttk.Treeview(table_frame_p, columns=("ID","Name","Category","Buy","Sell","Qty","Supplier"), show="headings")
for col in product_table["columns"]:
    product_table.heading(col, text=col)
product_table.pack(fill="both", expand=True, padx=10, pady=10)

#PURCHASES
def load_products_combo():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT name FROM products")
    values = [r[0] for r in cur.fetchall()]
    combo_product.configure(values=values)
    combo_sales.configure(values=values)
    conn.close()

def record_purchase():
    try:
        conn = connect_db()
        cur = conn.cursor()
        cur.execute("SELECT id FROM products WHERE name=%s", (combo_product.get(),))
        pid = cur.fetchone()[0]
        qty = int(entry_p_qty.get())
        price = float(entry_p_price.get())
        total = qty * price
        cur.execute("INSERT INTO purchases (product_id, quantity, buying_price, total_cost) VALUES (%s,%s,%s,%s)", (pid, qty, price, total))
        cur.execute("UPDATE products SET quantity = quantity + %s WHERE id=%s", (qty, pid))
        conn.commit()
        conn.close()
        load_purchases()
        load_products()
    except Exception as e:
        messagebox.showerror("Error", str(e))

def load_purchases():
    for row in purchase_table.get_children():
        purchase_table.delete(row)
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("""
    SELECT p.id, pr.name, p.quantity, p.buying_price, p.total_cost
    FROM purchases p JOIN products pr ON p.product_id = pr.id
    """)
    for row in cur.fetchall():
        purchase_table.insert("", "end", values=row)
    conn.close()

form_purchase = ctk.CTkFrame(frame_purchases, fg_color="#424242")
form_purchase.pack(side="left", fill="y", padx=15, pady=15)
ctk.CTkLabel(form_purchase, text="Record Purchase", font=("Arial", 18, "bold")).pack(pady=10)
combo_product = ctk.CTkComboBox(form_purchase, values=[])
combo_product.pack(pady=8, padx=10)
entry_p_qty = ctk.CTkEntry(form_purchase, placeholder_text="Quantity")
entry_p_qty.pack(pady=8, padx=10)
entry_p_price = ctk.CTkEntry(form_purchase, placeholder_text="Price")
entry_p_price.pack(pady=8, padx=10)
ctk.CTkButton(form_purchase, text="Record Purchase", command=record_purchase).pack(pady=15)

table_frame_purchase = ctk.CTkFrame(frame_purchases, fg_color="#424242")
table_frame_purchase.pack(fill="both", expand=True, padx=15, pady=15)
ctk.CTkLabel(table_frame_purchase, text="Purchase History", font=("Arial", 16, "bold")).pack(pady=5)
purchase_table = ttk.Treeview(table_frame_purchase, columns=("ID","Product","Qty","Price","Total"), show="headings")
for col in purchase_table["columns"]:
    purchase_table.heading(col, text=col)
purchase_table.pack(fill="both", expand=True, padx=10, pady=10)

#SALES
def record_sale():
    try:
        conn = connect_db()
        cur = conn.cursor()
        cur.execute("SELECT id, quantity, buying_price FROM products WHERE name=%s", (combo_sales.get(),))
        pid, stock, buy = cur.fetchone()
        qty = int(entry_s_qty.get())
        price = float(entry_s_price.get())
        if qty > stock:
            messagebox.showerror("Error", "Not enough stock")
            return
        total = qty * price
        profit = (price - float(buy)) * qty
        cur.execute("INSERT INTO sales (product_id, quantity, selling_price, total_amount, profit) VALUES (%s,%s,%s,%s,%s)", (pid, qty, price, total, profit))
        cur.execute("UPDATE products SET quantity = quantity - %s WHERE id=%s", (qty, pid))
        conn.commit()
        conn.close()
        load_sales()
        load_products()
    except Exception as e:
        messagebox.showerror("Error", str(e))

def load_sales():
    for row in sales_table.get_children():
        sales_table.delete(row)
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("""
    SELECT s.id, p.name, s.quantity, s.total_amount, s.profit
    FROM sales s JOIN products p ON s.product_id = p.id
    """)
    for row in cur.fetchall():
        sales_table.insert("", "end", values=row)
    conn.close()

form_sales = ctk.CTkFrame(frame_sales, fg_color="#424242")
form_sales.pack(side="left", fill="y", padx=15, pady=15)
ctk.CTkLabel(form_sales, text="Record Sale", font=("Arial", 18, "bold")).pack(pady=10)
combo_sales = ctk.CTkComboBox(form_sales, values=[])
combo_sales.pack(pady=8, padx=10)
entry_s_qty = ctk.CTkEntry(form_sales, placeholder_text="Quantity")
entry_s_qty.pack(pady=8, padx=10)
entry_s_price = ctk.CTkEntry(form_sales, placeholder_text="Selling Price")
entry_s_price.pack(pady=8, padx=10)
ctk.CTkButton(form_sales, text="Record Sale", command=record_sale).pack(pady=15)

table_frame_sales = ctk.CTkFrame(frame_sales, fg_color="#424242")
table_frame_sales.pack(fill="both", expand=True, padx=15, pady=15)
ctk.CTkLabel(table_frame_sales, text="Sales Records", font=("Arial", 16, "bold")).pack(pady=5)
sales_table = ttk.Treeview(table_frame_sales, columns=("ID","Product","Qty","Total","Profit"), show="headings")
for col in sales_table["columns"]:
    sales_table.heading(col, text=col)
sales_table.pack(fill="both", expand=True, padx=10, pady=10)

#INIT
load_products()
load_products_combo()
load_purchases()
load_sales()

app.mainloop()