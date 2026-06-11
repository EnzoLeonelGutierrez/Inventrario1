import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

DATA_FILE = "inventory_data.json"

class Product:
    def __init__(self, name, quantity, price):
        self.name = name
        self.quantity = quantity
        self.price = price

    def __repr__(self):
        return f"Product(name='{self.name}', quantity={self.quantity}, price={self.price})"

    def to_dict(self):
        return {"name": self.name, "quantity": self.quantity, "price": self.price}

    @staticmethod
    def from_dict(data):
        return Product(data["name"], data["quantity"], data["price"])

def save_products(products):
    with open(DATA_FILE, "w") as f:
        json.dump([p.to_dict() for p in products], f, indent=4)

def load_products():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            try:
                data = json.load(f)
                return [Product.from_dict(d) for d in data]
            except json.JSONDecodeError:
                return [] # Return empty list if file is corrupted
    return []

class LoginApp(ttk.Frame):
    def __init__(self, master, app_controller):
        super().__init__(master, padding="20")
        self.master = master
        self.app_controller = app_controller

        self.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        ttk.Label(self, text="Usuario:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.username_entry = ttk.Entry(self, width=30)
        self.username_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5)

        ttk.Label(self, text="Contraseña:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.password_entry = ttk.Entry(self, width=30, show="*")
        self.password_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)

        self.login_button = ttk.Button(self, text="Iniciar Sesión", command=self.login)
        self.login_button.grid(row=2, column=0, columnspan=2, pady=10)

        # Hardcoded credentials for demonstration
        self.valid_users = {"admin": "admin123", "user": "password"}

    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        if username in self.valid_users and self.valid_users[username] == password:
            messagebox.showinfo("Éxito", f"Bienvenido, {username}!")
            self.app_controller.show_inventory_view(username)
        else:
            messagebox.showerror("Error de Inicio de Sesión", "Usuario o contraseña incorrectos.")

class InventoryApp(ttk.Frame):
    def __init__(self, master, logged_in_user, app_controller):
        super().__init__(master, padding="10")
        self.master = master
        self.logged_in_user = logged_in_user
        self.app_controller = app_controller
        self.products = load_products() # Load products at startup

        self.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # User info and logout
        self.user_info_frame = ttk.Frame(self)
        self.user_info_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E))
        
        ttk.Label(self.user_info_frame, text=f"Usuario: {self.logged_in_user}").pack(side=tk.LEFT, padx=5, pady=5)
        self.logout_button = ttk.Button(self.user_info_frame, text="Cerrar Sesión", command=self.app_controller.show_login_view)
        self.logout_button.pack(side=tk.RIGHT, padx=5, pady=5)

        # Product list display
        self.product_list_frame = ttk.LabelFrame(self, text="Lista de Productos", padding="10")
        self.product_list_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)

        self.tree = ttk.Treeview(self.product_list_frame, columns=("Name", "Quantity", "Price"), show="headings")
        self.tree.heading("Name", text="Nombre")
        self.tree.heading("Quantity", text="Cantidad")
        self.tree.heading("Price", text="Precio")
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        self.scrollbar = ttk.Scrollbar(self.product_list_frame, orient="vertical", command=self.tree.yview)
        self.scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.tree.configure(yscrollcommand=self.scrollbar.set)

        # Input frame
        self.input_frame = ttk.LabelFrame(self, text="Añadir/Actualizar Producto", padding="10")
        self.input_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)

        ttk.Label(self.input_frame, text="Nombre:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.name_entry = ttk.Entry(self.input_frame, width=30)
        self.name_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5)

        ttk.Label(self.input_frame, text="Cantidad:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.quantity_entry = ttk.Entry(self.input_frame, width=30)
        self.quantity_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)

        ttk.Label(self.input_frame, text="Precio:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.price_entry = ttk.Entry(self.input_frame, width=30)
        self.price_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)

        self.add_button = ttk.Button(self.input_frame, text="Añadir Producto", command=self.add_product)
        self.add_button.grid(row=3, column=0, columnspan=2, pady=10)

        self.update_button = ttk.Button(self.input_frame, text="Actualizar Producto", command=self.update_product)
        self.update_button.grid(row=4, column=0, columnspan=2, pady=5)
        self.update_button.state(['disabled']) # Initially disabled

        # Buttons frame
        self.buttons_frame = ttk.Frame(self, padding="10")
        self.buttons_frame.grid(row=2, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)

        self.delete_button = ttk.Button(self.buttons_frame, text="Eliminar Producto", command=self.delete_product)
        self.delete_button.grid(row=0, column=0, pady=5)
        self.delete_button.state(['disabled']) # Initially disabled

        # Bind selection to treeview
        self.tree.bind("<<TreeviewSelect>>", self.load_selected_product)

        # self.load_sample_products() # No longer needed, data is loaded from file
        if not self.products:
            self.load_sample_products() # Load sample products only if no data is loaded
            save_products(self.products)

        self.update_product_list()
        self.apply_role_permissions()

    def apply_role_permissions(self):
        if self.logged_in_user == "user":
            self.add_button.state(['disabled'])
            self.delete_button.state(['disabled'])
            self.name_entry.config(state='disabled')
            self.price_entry.config(state='disabled')
        else: # admin
            self.add_button.state(['!disabled'])
            self.delete_button.state(['!disabled'])
            self.name_entry.config(state='normal')
            self.price_entry.config(state='normal')

    def add_product(self):
        if self.logged_in_user == "user":
            messagebox.showwarning("Permiso Denegado", "No tienes permiso para añadir productos.")
            return

        name = self.name_entry.get()
        quantity_str = self.quantity_entry.get()
        price_str = self.price_entry.get()

        if not name or not quantity_str or not price_str:
            messagebox.showwarning("Entrada Inválida", "Todos los campos son obligatorios.")
            return

        try:
            quantity = int(quantity_str)
            price = float(price_str)
            if quantity < 0 or price < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Entrada Inválida", "Cantidad debe ser un número entero positivo y Precio un número positivo.")
            return

        product = Product(name, quantity, price)
        self.products.append(product)
        save_products(self.products) # Save after adding
        self.clear_entries()
        self.update_product_list()
        messagebox.showinfo("Éxito", f"Producto '{name}' añadido.")

    def update_product(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Selección", "Por favor, selecciona un producto para actualizar.")
            return

        item_index = self.tree.index(selected_item[0])
        
        name = self.name_entry.get()
        quantity_str = self.quantity_entry.get()
        price_str = self.price_entry.get()

        if not name or not quantity_str or not price_str:
            messagebox.showwarning("Entrada Inválida", "Todos los campos son obligatorios.")
            return

        try:
            quantity = int(quantity_str)
            price = float(price_str)
            if quantity < 0 or price < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Entrada Inválida", "Cantidad debe ser un número entero positivo y Precio un número positivo.")
            return

        if self.logged_in_user == "user":
            # Only allow quantity update for 'user'
            self.products[item_index].quantity = quantity
            messagebox.showinfo("Éxito", f"Cantidad del producto '{self.products[item_index].name}' actualizada.")
        else: # admin
            self.products[item_index].name = name
            self.products[item_index].quantity = quantity
            self.products[item_index].price = price
            messagebox.showinfo("Éxito", f"Producto '{name}' actualizado.")
        
        save_products(self.products) # Save after updating
        self.clear_entries()
        self.update_product_list()
        self.add_button.state(['!disabled'])
        self.update_button.state(['disabled'])
        self.delete_button.state(['disabled'])
        self.apply_role_permissions() # Reapply permissions after update

    def delete_product(self):
        if self.logged_in_user == "user":
            messagebox.showwarning("Permiso Denegado", "No tienes permiso para eliminar productos.")
            return

        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Selección", "Por favor, selecciona un producto para eliminar.")
            return

        confirm = messagebox.askyesno("Confirmar Eliminación", "¿Estás seguro de que quieres eliminar el producto seleccionado?")
        if confirm:
            item_index = self.tree.index(selected_item[0])
            product_name = self.products[item_index].name
            del self.products[item_index]
            save_products(self.products) # Save after deleting
            self.clear_entries()
            self.update_product_list()
            self.add_button.state(['!disabled'])
            self.update_button.state(['disabled'])
            self.delete_button.state(['disabled'])
            self.apply_role_permissions() # Reapply permissions after delete
            messagebox.showinfo("Éxito", f"Producto '{product_name}' eliminado.")

    def load_selected_product(self, event):
        selected_item = self.tree.selection()
        if selected_item:
            item_index = self.tree.index(selected_item[0])
            product = self.products[item_index]
            self.name_entry.config(state='normal') # Temporarily enable for loading
            self.price_entry.config(state='normal') # Temporarily enable for loading

            self.name_entry.delete(0, tk.END)
            self.name_entry.insert(0, product.name)
            self.quantity_entry.delete(0, tk.END)
            self.quantity_entry.insert(0, str(product.quantity))
            self.price_entry.delete(0, tk.END)
            self.price_entry.insert(0, str(product.price))
            
            self.add_button.state(['disabled'])
            self.update_button.state(['!disabled'])
            self.delete_button.state(['!disabled'])
            self.apply_role_permissions() # Reapply permissions after loading
        else:
            self.clear_entries()
            self.add_button.state(['!disabled'])
            self.update_button.state(['disabled'])
            self.delete_button.state(['disabled'])
            self.apply_role_permissions() # Reapply permissions after clearing

    def update_product_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for product in self.products:
            self.tree.insert("", tk.END, values=(product.name, product.quantity, product.price))

    def clear_entries(self):
        self.name_entry.config(state='normal') # Temporarily enable for clearing
        self.price_entry.config(state='normal') # Temporarily enable for clearing
        self.name_entry.delete(0, tk.END)
        self.quantity_entry.delete(0, tk.END)
        self.price_entry.delete(0, tk.END)
        self.apply_role_permissions() # Reapply permissions after clearing

    def load_sample_products(self):
        self.products.append(Product("Laptop", 10, 1200.00))
        self.products.append(Product("Mouse", 50, 25.50))
        self.products.append(Product("Teclado", 30, 75.00))
        self.products.append(Product("Monitor", 15, 300.00))

class MainApplication:
    def __init__(self, root):
        self.root = root
        self.root.geometry("800x600") # Set a default size
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing) # Handle window close

        self.current_view = None
        self.logged_in_user = None

        self.show_login_view()

    def show_login_view(self):
        if self.current_view:
            self.current_view.destroy()
        self.root.title("Iniciar Sesión")
        self.current_view = LoginApp(self.root, self)
        self.current_view.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

    def show_inventory_view(self, username):
        if self.current_view:
            self.current_view.destroy()
        self.logged_in_user = username
        self.root.title("Inventario de Productos")
        self.current_view = InventoryApp(self.root, self.logged_in_user, self)
        self.current_view.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

    def on_closing(self):
        if messagebox.askokcancel("Salir", "¿Deseas salir de la aplicación?"):
            # Ensure products are saved before closing
            if isinstance(self.current_view, InventoryApp):
                save_products(self.current_view.products)
            self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = MainApplication(root)
    root.mainloop()