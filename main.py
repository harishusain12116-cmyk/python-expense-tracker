import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

# Database connection
conn = sqlite3.connect("expenses.db")
cursor = conn.cursor()

# Create database table
cursor.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_type TEXT NOT NULL,
    amount REAL NOT NULL,
    category TEXT NOT NULL,
    description TEXT
)
""")

conn.commit()


# Add income or expense
def add_transaction():
    transaction_type = type_box.get()
    amount = amount_entry.get().strip()
    category = category_box.get()
    description = description_entry.get().strip()

    if not amount:
        messagebox.showwarning("Warning", "Enter amount.")
        return

    try:
        amount = float(amount)
        if amount <= 0:
            raise ValueError
    except ValueError:
        messagebox.showerror(
            "Error", "Enter a valid positive amount."
        )
        return

    if not category:
        messagebox.showwarning("Warning", "Select category.")
        return

    cursor.execute("""
    INSERT INTO transactions
    (transaction_type, amount, category, description)
    VALUES (?, ?, ?, ?)
    """, (transaction_type, amount, category, description))

    conn.commit()

    amount_entry.delete(0, tk.END)
    description_entry.delete(0, tk.END)

    load_transactions()


# Display transactions and calculate balance
def load_transactions():
    for item in transaction_table.get_children():
        transaction_table.delete(item)

    cursor.execute("SELECT * FROM transactions ORDER BY id DESC")
    records = cursor.fetchall()

    total_income = 0
    total_expense = 0

    for record in records:
        transaction_id, transaction_type, amount, category, description = record

        if transaction_type == "Income":
            total_income += amount
        else:
            total_expense += amount

        transaction_table.insert(
            "",
            tk.END,
            values=(
                transaction_id,
                transaction_type,
                f"₹{amount:.2f}",
                category,
                description
            )
        )

    balance = total_income - total_expense

    income_label.config(
        text=f"Total Income: ₹{total_income:.2f}"
    )

    expense_label.config(
        text=f"Total Expenses: ₹{total_expense:.2f}"
    )

    balance_label.config(
        text=f"Balance: ₹{balance:.2f}"
    )


# Delete selected transaction
def delete_transaction():
    selected = transaction_table.selection()

    if not selected:
        messagebox.showwarning(
            "Warning", "Select a transaction first."
        )
        return

    transaction_id = transaction_table.item(
        selected[0]
    )["values"][0]

    confirm = messagebox.askyesno(
        "Confirm", "Delete this transaction?"
    )

    if confirm:
        cursor.execute(
            "DELETE FROM transactions WHERE id = ?",
            (transaction_id,)
        )
        conn.commit()
        load_transactions()


# Main application window
root = tk.Tk()
root.title("Personal Expense Tracker")
root.geometry("850x600")
root.configure(bg="#f0f4f8")

heading = tk.Label(
    root,
    text="PERSONAL EXPENSE TRACKER",
    font=("Arial", 22, "bold"),
    bg="#f0f4f8",
    fg="#164e63"
)
heading.pack(pady=15)

# Summary labels
summary_frame = tk.Frame(root, bg="#f0f4f8")
summary_frame.pack(pady=10)

income_label = tk.Label(
    summary_frame,
    text="Total Income: ₹0.00",
    font=("Arial", 12, "bold"),
    bg="#f0f4f8",
    fg="green"
)
income_label.grid(row=0, column=0, padx=15)

expense_label = tk.Label(
    summary_frame,
    text="Total Expenses: ₹0.00",
    font=("Arial", 12, "bold"),
    bg="#f0f4f8",
    fg="red"
)
expense_label.grid(row=0, column=1, padx=15)

balance_label = tk.Label(
    summary_frame,
    text="Balance: ₹0.00",
    font=("Arial", 12, "bold"),
    bg="#f0f4f8",
    fg="#164e63"
)
balance_label.grid(row=0, column=2, padx=15)

# Input form
form_frame = tk.Frame(root, bg="#f0f4f8")
form_frame.pack(pady=15)

tk.Label(
    form_frame, text="Type:", bg="#f0f4f8"
).grid(row=0, column=0, padx=5, pady=5)

type_box = ttk.Combobox(
    form_frame,
    values=["Income", "Expense"],
    state="readonly",
    width=15
)
type_box.set("Expense")
type_box.grid(row=0, column=1, padx=5, pady=5)

tk.Label(
    form_frame, text="Amount:", bg="#f0f4f8"
).grid(row=0, column=2, padx=5, pady=5)

amount_entry = tk.Entry(form_frame, width=18)
amount_entry.grid(row=0, column=3, padx=5, pady=5)

tk.Label(
    form_frame, text="Category:", bg="#f0f4f8"
).grid(row=1, column=0, padx=5, pady=5)

category_box = ttk.Combobox(
    form_frame,
    values=[
        "Salary", "Food", "Travel",
        "Shopping", "Bills", "Other"
    ],
    state="readonly",
    width=15
)
category_box.set("Food")
category_box.grid(row=1, column=1, padx=5, pady=5)

tk.Label(
    form_frame, text="Description:", bg="#f0f4f8"
).grid(row=1, column=2, padx=5, pady=5)

description_entry = tk.Entry(form_frame, width=18)
description_entry.grid(row=1, column=3, padx=5, pady=5)

tk.Button(
    form_frame,
    text="Add Transaction",
    command=add_transaction,
    bg="#0f766e",
    fg="white",
    width=20
).grid(row=2, column=1, columnspan=2, pady=15)

# Transactions table
columns = (
    "ID", "Type", "Amount",
    "Category", "Description"
)

transaction_table = ttk.Treeview(
    root,
    columns=columns,
    show="headings",
    height=12
)

for column in columns:
    transaction_table.heading(column, text=column)

transaction_table.column("ID", width=50, anchor="center")
transaction_table.column("Type", width=100, anchor="center")
transaction_table.column("Amount", width=120, anchor="center")
transaction_table.column("Category", width=120, anchor="center")
transaction_table.column("Description", width=300)

transaction_table.pack(
    padx=20, pady=10, fill="both", expand=True
)

# Delete button
tk.Button(
    root,
    text="Delete Selected Transaction",
    command=delete_transaction,
    bg="#dc2626",
    fg="white",
    width=30
).pack(pady=10)

# Load saved records
load_transactions()


# Close database when application closes
def close_app():
    conn.close()
    root.destroy()


root.protocol("WM_DELETE_WINDOW", close_app)

root.mainloop()
