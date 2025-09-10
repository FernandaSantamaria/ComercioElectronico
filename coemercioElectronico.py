# -*- coding: utf-8 -*-
"""
Created on Wed Sep 10 14:10:11 2025

@author: Santamaria

Jahir Alejandro Yepez Gonzalez
Gerardo Adriel Plascencia Ibarreche
María Fernanda Santamaría Meza

Tienda de comercio electrónico 
"""

from typing import List, Any, Dict
from functools import reduce
import re

# Funciones funcionales de consulta (map / filter / reduce)
def filtrar_por_palabra_clave(productos: List["Producto"], palabra: str) -> List["Producto"]:
    palabra_low = palabra.strip().lower()
    return list(filter(
        lambda p: any(palabra_low == kw.lower() or palabra_low in kw.lower() for kw in p.palabras_clave),
        productos
    ))

def buscar_por_nombre_productos(productos: List["Producto"], nombre: str) -> List["Producto"]:
    nombre_low = nombre.strip().lower()
    return list(filter(lambda p: nombre_low in p.nombre.lower(), productos))

def agrupar_por_categoria(productos: List["Producto"]) -> Dict[int, List["Producto"]]:
    return reduce(
        lambda acc, p: {**acc, p.id_categoria: acc.get(p.id_categoria, []) + [p]},
        productos,
        {}
    )

# Validaciones
def validar_stock(valor) -> bool:
    try:
        v = int(valor)
        return v >= 0
    except Exception:
        return False

def validar_precio(valor) -> bool:
    try:
        v = float(valor)
        return v >= 0.0
    except Exception:
        return False


def validar_id_existente(lista: List[Any], id_val) -> bool:
    return any(getattr(obj, "id", None) == id_val for obj in lista)

def validar_eliminacion_categoria(categoria_id, lista_productos: List[Any]) -> bool:
    return not any(getattr(p, "id_categoria", None) == categoria_id for p in lista_productos)

def validar_texto_letras(texto: str) -> bool:
    """
    Valida que el texto solo contenga letras (mayúsculas/minúsculas), espacios y acentos comunes en español.
    No se permiten números ni caracteres especiales.
    """
    return (
        isinstance(texto, str)
        and texto.strip() != ""
        and re.match(r'^[A-Za-zÁÉÍÓÚáéíóúÑñ\s]+$', texto.strip()) is not None
    )


# ---------------------------
# Clases POO 
# ---------------------------

class ValidationError(Exception):
    pass

class Producto:
    def __init__(self, id: int, nombre: str, descripcion: str, precio: float,
                 palabras_clave: List[str], stock: int, id_categoria: int):
        # Validaciones usando funciones puras externas
        if not validar_precio(precio):
            raise ValidationError(f"Precio inválido: {precio}. Debe ser numérico y >= 0.")
        if not validar_stock(stock):
            raise ValidationError(f"Stock inválido: {stock}. Debe ser entero y >= 0.")
        self.id = int(id)
        self.nombre = str(nombre)
        self.descripcion = str(descripcion)
        self.precio = float(precio)
        self.palabras_clave = list(palabras_clave) if palabras_clave else []
        self.stock = int(stock)
        self.id_categoria = int(id_categoria)

    # Los métodos actúan sobre repositorios pasados como argumentos 
    def agregar(self, repo_productos: Dict[int, "Producto"]):
        # delega la verificación de existencia a la función validar_id_existente o al repositorio directamente
        if self.id in repo_productos:
            raise ValidationError(f"Ya existe producto con id {self.id}")
        repo_productos[self.id] = self

    def actualizar(self, **kwargs):
        # usa las funciones puras para validar price/stock
        if "precio" in kwargs:
            if not validar_precio(kwargs["precio"]):
                raise ValidationError("Precio inválido al actualizar.")
            self.precio = float(kwargs["precio"])
        if "stock" in kwargs:
            if not validar_stock(kwargs["stock"]):
                raise ValidationError("Stock inválido al actualizar.")
            self.stock = int(kwargs["stock"])
        if "nombre" in kwargs:
            self.nombre = kwargs["nombre"]
        if "descripcion" in kwargs:
            self.descripcion = kwargs["descripcion"]
        if "palabras_clave" in kwargs:
            self.palabras_clave = list(kwargs["palabras_clave"])
        if "id_categoria" in kwargs:
            self.id_categoria = int(kwargs["id_categoria"])

    def eliminar(self, repo_productos: Dict[int, "Producto"]):
        if self.id in repo_productos:
            del repo_productos[self.id]
        else:
            raise ValidationError("Producto no encontrado para eliminar")

    def mostrar_stock(self) -> int:
        return self.stock

    # Estos métodos devuelven listas para mantener consistencia con funciones externas
    def buscar_por_palabra_clave(self, palabra: str) -> List["Producto"]:
        if any(palabra.strip().lower() == kw.lower() or palabra.strip().lower() in kw.lower() for kw in self.palabras_clave):
            return [self]
        return []

    def buscar_por_nombre(self, nombre: str) -> List["Producto"]:
        if nombre.strip().lower() in self.nombre.lower():
            return [self]
        return []

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "precio": self.precio,
            "palabras_clave": list(self.palabras_clave),
            "stock": self.stock,
            "id_categoria": self.id_categoria
        }

class Categoria:
    def __init__(self, id: int, nombre: str, descripcion: str):
        # validaciones delegadas a la función pura validar_texto_letras
        if not validar_texto_letras(nombre):
            raise ValidationError("Nombre de categoría inválido: solo letras y espacios permitidos.")
        if not validar_texto_letras(descripcion):
            raise ValidationError("Descripción de categoría inválida: solo letras y espacios permitidos.")
        self.id = int(id)
        self.nombre = str(nombre)
        self.descripcion = str(descripcion)

    def agregar(self, repo_categorias: Dict[int, "Categoria"]):
        if self.id in repo_categorias:
            raise ValidationError(f"Ya existe categoria con id {self.id}")
        repo_categorias[self.id] = self

    def actualizar(self, **kwargs):
        if "nombre" in kwargs:
            if not validar_texto_letras(kwargs["nombre"]):
                raise ValidationError("Nombre de categoría inválido al actualizar.")
            self.nombre = kwargs["nombre"]
        if "descripcion" in kwargs:
            if not validar_texto_letras(kwargs["descripcion"]):
                raise ValidationError("Descripción inválida al actualizar.")
            self.descripcion = kwargs["descripcion"]

    def eliminar(self, repo_categorias: Dict[int, "Categoria"], repo_productos: Dict[int, Producto]):
        productos = list(repo_productos.values())
        # valida eliminación usando la función pura validar_eliminacion_categoria
        if not validar_eliminacion_categoria(self.id, productos):
            raise ValidationError("No se puede eliminar la categoría: existen productos asociados.")
        if self.id in repo_categorias:
            del repo_categorias[self.id]
        else:
            raise ValidationError("Categoria no encontrada.")

    def mostrar_stock(self, repo_productos: Dict[int, Producto]) -> int:
        return sum(p.stock for p in repo_productos.values() if p.id_categoria == self.id)

    def buscar_por_nombre(self, nombre: str, repo_productos: Dict[int, Producto]) -> Dict[str, Any]:
        if nombre.strip().lower() in self.nombre.lower():
            productos = [p.to_dict() for p in repo_productos.values() if p.id_categoria == self.id]
            return {"categoria": {"id": self.id, "nombre": self.nombre, "descripcion": self.descripcion},
                    "productos": productos}
        return {}

    def to_dict(self) -> Dict[str, Any]:
        return {"id": self.id, "nombre": self.nombre, "descripcion": self.descripcion}

# ---------------------------
# MenuPrincipal (main) con auto-increment IDs
# ---------------------------

class MenuPrincipal:
    def __init__(self):
        self.productos: Dict[int, Producto] = {}
        self.categorias: Dict[int, Categoria] = {}
        self.next_product_id = 1
        self.next_category_id = 1
        self._cargar_ejemplos()

    def _cargar_ejemplos(self):
        try:
        
            c1 = Categoria(1, "Ropa", "Prendas de vestir")
            c2 = Categoria(2, "Electronica", "Dispositivos y accesorios")
            c1.agregar(self.categorias)
            c2.agregar(self.categorias)
            p1 = Producto(1, "Camiseta Basica", "Algodon 100", 250.0, ["algodon", "basica"], 10, 1)
            p2 = Producto(2, "Sudadera Azul", "Con capucha", 750.0, ["frio", "capucha"], 0, 1)
            p3 = Producto(3, "Auriculares X", "Inalambricos", 1200.0, ["audio", "inalambrico"], 5, 2)
            p1.agregar(self.productos)
            p2.agregar(self.productos)
            p3.agregar(self.productos)

            self.next_product_id = max(self.productos.keys()) + 1
            self.next_category_id = max(self.categorias.keys()) + 1
        except ValidationError:
            pass

    def run(self):
        while True:
            try:
                print("\n=== Menu Principal ===")
                print("1) Menu productos")
                print("2) Menu categorias")
                print("3) Catalogo (mostrar todo)")
                print("4) Salir")
                opt = input("Selecciona opción: ").strip()
                if opt == "1":
                    self.menu_productos()
                elif opt == "2":
                    self.menu_categorias()
                elif opt == "3":
                    self.mostrar_catalogo()
                elif opt == "4":
                    print("Saliendo...")
                    break
                else:
                    print("Opción inválida.")
            except KeyboardInterrupt:
                print("\nInterrupción por teclado. Saliendo.")
                break

    def menu_productos(self):
        while True:
            print("\n--- Menu Productos ---")
            print("1) Agregar producto")
            print("2) Actualizar producto")
            print("3) Eliminar producto")
            print("4) Buscar por palabra clave")
            print("5) Buscar por nombre")
            print("6) Buscar por categoria (ID)")
            print("7) Listar todos los productos")
            print("8) Volver al menu principal")
            opt = input("Selecciona opción: ").strip()
            try:
                if opt == "1":
                    self._ui_agregar_producto()
                elif opt == "2":
                    self._ui_actualizar_producto()
                elif opt == "3":
                    self._ui_eliminar_producto()
                elif opt == "4":
                    kw = input("Palabra clave: ").strip()
                    encontrados = filtrar_por_palabra_clave(list(self.productos.values()), kw)
                    print(f"Encontrados {len(encontrados)} productos:")
                    for p in encontrados:
                        print(p.to_dict())
                elif opt == "5":
                    nombre = input("Nombre (o fragmento): ").strip()
                    encontrados = buscar_por_nombre_productos(list(self.productos.values()), nombre)
                    print(f"Encontrados {len(encontrados)} productos:")
                    for p in encontrados:
                        print(p.to_dict())
                elif opt == "6":
                    idc = int(input("ID categoria: ").strip())
                    prods = [p.to_dict() for p in self.productos.values() if p.id_categoria == idc]
                    print(f"Productos en categoria {idc}: {prods if prods else '[]'}")
                elif opt == "7":
                    for p in self.productos.values():
                        print(p.to_dict())
                elif opt == "8":
                    break
                else:
                    print("Opción inválida.")
            except ValidationError as e:
                print("Error:", e)
            except Exception as e:
                print("Ocurrió un error:", e)

    def _ui_agregar_producto(self):
        try:
            idp = self.next_product_id
            nombre = input("Nombre: ").strip()
            descripcion = input("Descripcion: ").strip()
            precio_in = input("Precio (número >=0): ").strip()
            if not validar_precio(precio_in):
                print("Precio inválido.")
                return
            precio = float(precio_in)
            palabras = input("Palabras clave (separadas por comas): ").strip()
            palabras_list = [w.strip() for w in palabras.split(",")] if palabras else []
            stock_in = input("Stock (entero >=0): ").strip()
            if not validar_stock(stock_in):
                print("Stock inválido.")
                return
            stock = int(stock_in)
            id_cat = int(input("ID categoria (int): ").strip())
            if id_cat not in self.categorias:
                print("Categoria inexistente. Crea la categoria primero.")
                return
            prod = Producto(idp, nombre, descripcion, precio, palabras_list, stock, id_cat)
            prod.agregar(self.productos)
            self.next_product_id += 1
            print(f"Producto agregado con ID {idp}.")
        except ValueError:
            print("Entrada numérica inválida.")
        except ValidationError as e:
            print("Error:", e)

    def _ui_actualizar_producto(self):
        try:
            idp = int(input("ID producto a actualizar: ").strip())
            prod = self.productos.get(idp)
            if not prod:
                print("Producto no encontrado.")
                return
            print("Dejar en blanco para no cambiar el campo.")
            nombre = input(f"Nombre [{prod.nombre}]: ").strip()
            descripcion = input(f"Descripcion [{prod.descripcion}]: ").strip()
            precio_in = input(f"Precio [{prod.precio}]: ").strip()
            stock_in = input(f"Stock [{prod.stock}]: ").strip()
            palabras = input(f"Palabras clave (coma) [{', '.join(prod.palabras_clave)}]: ").strip()
            id_cat_in = input(f"ID categoria [{prod.id_categoria}]: ").strip()

            updates = {}
            if nombre:
                updates["nombre"] = nombre
            if descripcion:
                updates["descripcion"] = descripcion
            if precio_in:
                if not validar_precio(precio_in):
                    print("Precio inválido.")
                    return
                updates["precio"] = float(precio_in)
            if stock_in:
                if not validar_stock(stock_in):
                    print("Stock inválido.")
                    return
                updates["stock"] = int(stock_in)
            if palabras:
                updates["palabras_clave"] = [w.strip() for w in palabras.split(",")]
            if id_cat_in:
                idc = int(id_cat_in)
                if idc not in self.categorias:
                    print("Categoria nueva no existe.")
                    return
                updates["id_categoria"] = idc

            prod.actualizar(**updates)
            print("Producto actualizado.")
        except ValueError:
            print("Entrada numérica inválida.")
        except ValidationError as e:
            print("Error:", e)

    def _ui_eliminar_producto(self):
        try:
            idp = int(input("ID producto a eliminar: ").strip())
            prod = self.productos.get(idp)
            if not prod:
                print("Producto no encontrado.")
                return
            confirm = input(f"Confirmar borrar producto {prod.nombre} (s/n): ").strip().lower()
            if confirm == "s":
                prod.eliminar(self.productos)
                print("Producto eliminado.")
            else:
                print("Eliminación cancelada.")
        except ValueError:
            print("ID inválido.")
        except ValidationError as e:
            print("Error:", e)

    def menu_categorias(self):
        while True:
            print("\n--- Menu Categorias ---")
            print("1) Agregar categoria")
            print("2) Actualizar categoria")
            print("3) Eliminar categoria")
            print("4) Buscar categoria por nombre (muestra categoria + sus productos)")
            print("5) Listar todas las categorias")
            print("6) Volver al menu principal")
            opt = input("Selecciona opción: ").strip()
            try:
                if opt == "1":
                    self._ui_agregar_categoria()
                elif opt == "2":
                    self._ui_actualizar_categoria()
                elif opt == "3":
                    self._ui_eliminar_categoria()
                elif opt == "4":
                    nombre = input("Nombre (o fragmento): ").strip()
                    encontrados = self.buscar_categorias_por_nombre(nombre)
                    if encontrados:
                        for bloque in encontrados:
                            print("Categoria:", bloque["categoria"]["nombre"])
                            for p in bloque["productos"]:
                                print("  -", p["nombre"], "| stock:", p["stock"], "| precio:", p["precio"])
                    else:
                        print("No se encontraron categorias.")
                elif opt == "5":
                    for c in self.categorias.values():
                        print(c.to_dict())
                elif opt == "6":
                    break
                else:
                    print("Opción inválida.")
            except ValidationError as e:
                print("Error:", e)
            except Exception as e:
                print("Ocurrió un error:", e)

    def _ui_agregar_categoria(self):
        try:
            idc = self.next_category_id
            nombre = input("Nombre: ").strip()
            descripcion = input("Descripcion: ").strip()
            # validar texto solo letras para nombre y descripcion
            if not validar_texto_letras(nombre):
                print("Nombre inválido. Solo letras y espacios permitidos.")
                return
            if not validar_texto_letras(descripcion):
                print("Descripción inválida. Solo letras y espacios permitidos.")
                return
            cat = Categoria(idc, nombre, descripcion)
            cat.agregar(self.categorias)
            self.next_category_id += 1
            print(f"Categoria agregada con ID {idc}.")
        except ValueError:
            print("ID inválido.")
        except ValidationError as e:
            print("Error:", e)

    def _ui_actualizar_categoria(self):
        try:
            idc = int(input("ID categoria a actualizar: ").strip())
            cat = self.categorias.get(idc)
            if not cat:
                print("Categoria no encontrada.")
                return
            nombre = input(f"Nombre [{cat.nombre}]: ").strip()
            descripcion = input(f"Descripcion [{cat.descripcion}]: ").strip()
            updates = {}
            if nombre:
                if not validar_texto_letras(nombre):
                    print("Nombre inválido. Solo letras y espacios permitidos.")
                    return
                updates["nombre"] = nombre
            if descripcion:
                if not validar_texto_letras(descripcion):
                    print("Descripción inválida. Solo letras y espacios permitidos.")
                    return
                updates["descripcion"] = descripcion
            cat.actualizar(**updates)
            print("Categoria actualizada.")
        except ValueError:
            print("ID inválido.")
        except ValidationError as e:
            print("Error:", e)

    def _ui_eliminar_categoria(self):
        try:
            idc = int(input("ID categoria a eliminar: ").strip())
            cat = self.categorias.get(idc)
            if not cat:
                print("Categoria no encontrada.")
                return
            confirm = input(f"Confirmar borrar categoria {cat.nombre} (s/n): ").strip().lower()
            if confirm != "s":
                print("Eliminación cancelada.")
                return
            cat.eliminar(self.categorias, self.productos)
            print("Categoria eliminada.")
        except ValueError:
            print("ID inválido.")
        except ValidationError as e:
            print("Error:", e)

    def buscar_categorias_por_nombre(self, nombre: str) -> List[Dict[str, Any]]:
        nombre_low = nombre.strip().lower()
        resultado = []
        for cat in self.categorias.values():
            if nombre_low in cat.nombre.lower():
                productos = [p.to_dict() for p in self.productos.values() if p.id_categoria == cat.id]
                resultado.append({"categoria": cat.to_dict(), "productos": productos})
        return resultado

    def mostrar_catalogo(self):
        print("\n=== Catalogo: Productos y Categorias ===")
        #  Productos -> Nombre y stock
        print("\n-- Productos (Nombre | Stock) --")
        for p in self.productos.values():
            print(f"{p.nombre} | stock: {p.stock}")
        #  Categorias -> Nombre y productos que contiene & total stock
        print("\n-- Categorias (Nombre | Productos que contiene | Stock total de la categoria) --")
        agrupado = agrupar_por_categoria(list(self.productos.values()))
        for cat in self.categorias.values():
            prods = agrupado.get(cat.id, [])
            nombres = [p.nombre for p in prods]
            stock_total = sum(p.stock for p in prods)
            print(f"{cat.nombre} | Productos: {nombres if nombres else '[]'} | Stock total: {stock_total}")

# ---------------------------
# Punto de entrada
# ---------------------------

if __name__ == "__main__":
    menu = MenuPrincipal()
    menu.run()
