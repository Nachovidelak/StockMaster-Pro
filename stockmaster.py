import sqlite3
import random

def inicializar_db():
    conn = sqlite3.connect("sistema_negocio.db")
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    cursor.execute('''CREATE TABLE IF NOT EXISTS categorias (
        id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL UNIQUE)''')

    cursor.execute('''CREATE TABLE IF NOT EXISTS productos (
        id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL, 
        precio REAL NOT NULL, stock INTEGER NOT NULL, categoria_id INTEGER,
        FOREIGN KEY (categoria_id) REFERENCES categorias (id) ON DELETE CASCADE)''')

    cursor.execute('''CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL, email TEXT UNIQUE)''')

    cursor.execute('''CREATE TABLE IF NOT EXISTS ventas (
        id INTEGER PRIMARY KEY AUTOINCREMENT, producto_id INTEGER, cliente_id INTEGER,
        cantidad INTEGER NOT NULL, fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (producto_id) REFERENCES productos (id),
        FOREIGN KEY (cliente_id) REFERENCES clientes (id))''')

    cats = ['Electronica', 'Hogar', 'Alimentos', 'Deportes', 'Oficina']
    for c in cats:
        cursor.execute("INSERT OR IGNORE INTO categorias (nombre) VALUES (?)", (c,))

    cursor.execute("SELECT COUNT(*) FROM productos")
    if cursor.fetchone()[0] < 200:
        adj = ['Pro', 'Max', 'Ultra', 'Elite', 'Eco', 'Smart', 'Neo', 'Prime', 'Advance', 'Zenith', 'Hyper', 'Delta', 'Sigma', 'Omega', 'Vortex']
        items = {
            1: ['Mouse', 'Teclado', 'Monitor', 'Laptop', 'Tablet', 'Router', 'GPU', 'CPU', 'RAM', 'SSD', 'Webcam', 'Parlante'],
            2: ['Silla', 'Mesa', 'Sofa', 'Cama', 'Estante', 'Reloj', 'Lampara', 'Espejo', 'Cuadro', 'Alfombra', 'Escritorio', 'Sillon'],
            3: ['Arroz', 'Leche', 'Cafe', 'Harina', 'Aceite', 'Fideos', 'Azucar', 'Te', 'Pan', 'Jugo', 'Cereal', 'Galletas'],
            4: ['Pelota', 'Raqueta', 'Pesas', 'Casco', 'Mochila', 'Botella', 'Cuerda', 'Guantes', 'Red', 'Bici', 'Inflador', 'Cronometro'],
            5: ['Lapiz', 'Carpeta', 'Agenda', 'Papel', 'Tijera', 'Regla', 'Folio', 'Sobre', 'Clip', 'Pizarra', 'Calculadora', 'Post-it']
        }
        pool_productos = []
        for i in range(200):
            c_id = random.randint(1, 5)
            nombre = f"{random.choice(items[c_id])} {random.choice(adj)} #{i+1}"
            precio = round(random.uniform(10.0, 1500.0), 2)
            stock = random.randint(5, 150)
            pool_productos.append((nombre, precio, stock, c_id))
        cursor.executemany("INSERT INTO productos (nombre, precio, stock, categoria_id) VALUES (?,?,?,?)", pool_productos)

    cursor.execute("INSERT OR IGNORE INTO clientes (id, nombre, email) VALUES (1, 'Consumidor Final', 'final@mail.com')")
    conn.commit()
    conn.close()

def reabastecer_stock(p_id, cantidad):
    conn = sqlite3.connect("sistema_negocio.db")
    cursor = conn.cursor()
    cursor.execute("SELECT stock FROM productos WHERE id = ?", (p_id,))
    res = cursor.fetchone()
    if res:
        cursor.execute("UPDATE productos SET stock = stock + ? WHERE id = ?", (cantidad, p_id))
        conn.commit()
        conn.close()
        return True
    conn.close()
    return False

def registrar_venta(p_id, c_id, cant):
    conn = sqlite3.connect("sistema_negocio.db")
    cursor = conn.cursor()
    cursor.execute("SELECT stock FROM productos WHERE id = ?", (p_id,))
    res = cursor.fetchone()
    if res and res[0] >= cant:
        cursor.execute("INSERT INTO ventas (producto_id, cliente_id, cantidad) VALUES (?, ?, ?)", (p_id, c_id, cant))
        cursor.execute("UPDATE productos SET stock = stock - ? WHERE id = ?", (cant, p_id))
        conn.commit()
        conn.close()
        return True
    conn.close()
    return False

def mostrar_inventario():
    conn = sqlite3.connect("sistema_negocio.db")
    cursor = conn.cursor()
    cursor.execute("SELECT p.id, p.nombre, p.precio, p.stock, cat.nombre FROM productos p JOIN categorias cat ON p.categoria_id = cat.id ORDER BY p.id ASC")
    print(f"\n{'ID':<4} | {'PRODUCTO':<28} | {'PRECIO':<9} | {'STOCK':<6} | {'CATEGORIA'}")
    print("-" * 80)
    for r in cursor.fetchall():
        print(f"{r[0]:<4} | {r[1]:<28} | ${r[2]:<8} | {r[3]:<6} | {r[4]}")
    conn.close()

def menu():
    inicializar_db()
    while True:
        print("\n--- STOCKMASTER-PRO ---")
        print("1. Agregar Categoria")
        print("2. Agregar Producto Nuevo")
        print("3. Ver Inventario Completo")
        print("4. Registrar Venta")
        print("5. Reabastecer Stock (+)")
        print("6. Salir")
        
        op = input("Seleccione una opcion: ")

        if op == "1":
            n = input("Nombre categoria: ")
            conn = sqlite3.connect("sistema_negocio.db"); c = conn.cursor()
            try:
                c.execute("INSERT INTO categorias (nombre) VALUES (?)", (n,))
                conn.commit()
            except: pass
            conn.close()
        
        elif op == "2":
            n = input("Nombre: "); p = float(input("Precio: "))
            s = int(input("Stock: ")); cid = int(input("ID Cat: "))
            conn = sqlite3.connect("sistema_negocio.db"); c = conn.cursor()
            try:
                c.execute("INSERT INTO productos (nombre, precio, stock, categoria_id) VALUES (?,?,?,?)", (n,p,s,cid))
                conn.commit()
            except: print("Error de ID.")
            conn.close()
            
        elif op == "3":
            mostrar_inventario()
                
        elif op == "4":
            pid = int(input("ID Producto: ")); cid = int(input("ID Cliente (1): ")); cant = int(input("Cantidad: "))
            if registrar_venta(pid, cid, cant): print("Venta procesada.")
            else: print("Error: Stock insuficiente.")

        elif op == "5":
            pid = int(input("ID del producto a reabastecer: "))
            cant = int(input("Cantidad a sumar al stock: "))
            if reabastecer_stock(pid, cant): print("Stock actualizado correctamente.")
            else: print("Error: Producto no encontrado.")
                
        elif op == "6":
            break

if __name__ == "__main__":
    menu()