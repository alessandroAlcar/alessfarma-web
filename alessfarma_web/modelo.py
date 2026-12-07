class Proveedor:
    def __init__(
        self,
        ruc_proveedor,
        procedencia_proveedor,
        tipo_proveedor="Laboratorio Farmaceutico",
    ):
        self.ruc_proveedor = str(ruc_proveedor).strip()
        self.ruc = self.ruc_proveedor
        self.procedencia_proveedor = str(procedencia_proveedor).strip()
        self.tipo_proveedor = tipo_proveedor

    def to_dict(self):
        return {
            "ruc_proveedor": self.ruc_proveedor,
            "procedencia_proveedor": self.procedencia_proveedor,
        }

    def suministrar(self, med, cant):
        med.stock = int(med.stock) + int(cant)


class TipoMedicamento:
    def __init__(self, ID_tipo, nombre_tipo, descripcion=""):
        self.ID_tipo = str(ID_tipo).strip()
        self.nombre_tipo = str(nombre_tipo).strip()
        self.descripcion = str(descripcion).strip()

    def to_dict(self):
        return {
            "ID_tipo": self.ID_tipo,
            "nombre_tipo": self.nombre_tipo,
            "descripcion": self.descripcion,
        }


class Cliente:
    def __init__(self, dni_cliente, nombre, ubicacion, direccion_cliente, telefono):
        self.dni_cliente = str(dni_cliente).strip()
        self.dni = self.dni_cliente
        self.nombre = str(nombre).strip()
        self.ubicacion = str(ubicacion).strip()
        self.direccion_cliente = str(direccion_cliente).strip()
        self.telefono = str(telefono).strip()

    def to_dict(self):
        return {
            "DNI_Cliente": self.dni_cliente,
            "nombre_cliente": self.nombre,
            "ubicacion": self.ubicacion,
            "direccion_cliente": self.direccion_cliente,
            "telefono": self.telefono,
        }


class Medicamento:
    def __init__(
        self,
        registro_sanitario,
        ruc_proveedor,
        ID_tipo,
        principio_activo,
        procedencia,
        sector,
        precio,
        nombre_medicamento,
        stock,
    ):
        self.registro_sanitario = str(registro_sanitario).strip()
        self.ruc_proveedor = str(ruc_proveedor).strip()
        self.ID_tipo = str(ID_tipo).strip()
        self.principio_activo = str(principio_activo).strip()
        self.procedencia = str(procedencia).strip()
        self.sector = str(sector).strip()
        self.precio = float(precio)
        self.nombre_medicamento = str(nombre_medicamento).strip()
        self.stock = int(stock)

    def to_dict(self):
        return {
            "registro_sanitario": self.registro_sanitario,
            "ruc_proveedor": self.ruc_proveedor,
            "ID_tipo": self.ID_tipo,
            "principio_activo": self.principio_activo,
            "procedencia": self.procedencia,
            "sector": self.sector,
            "precio": self.precio,
            "nombre_medicamento": self.nombre_medicamento,
            "stock": self.stock,
        }

    def actualizar_stock(self, cant_vendida):
        cant_vendida = int(cant_vendida)
        if 0 < cant_vendida <= self.stock:
            self.stock -= cant_vendida
            return True
        return False

    def devolver_stock(self, cant_devuelta):
        self.stock += int(cant_devuelta)


class DetallePedido:
    def __init__(self, id_detalle_pedido, n_pedido, registro_sanitario, med, cant):
        self.id_detalle_pedido = int(id_detalle_pedido)
        self.id_detallepedido = self.id_detalle_pedido
        self.n_pedido = str(n_pedido).strip()
        self.registro_sanitario = str(registro_sanitario).strip()
        self.med = med
        self.cant = int(cant)
        self.subtotal = round(float(self.med.precio) * self.cant, 2)

    def to_dict(self):
        return {
            "id_detalle_pedido": self.id_detalle_pedido,
            "n_pedido": self.n_pedido,
            "registro_sanitario": self.registro_sanitario,
            "cantidad": self.cant,
            "subtotal": self.subtotal,
        }


class Delivery:
    def __init__(
        self,
        codigo_seguimiento,
        n_pedido,
        nombre_repartidor,
        costo_envio,
        direccion_destino,
        direccion_envio="Almacen Central Chosica",
    ):
        self.codigo_seguimiento = str(codigo_seguimiento).strip()
        self.n_pedido = str(n_pedido).strip()
        self.nombre_repartidor = str(nombre_repartidor).strip()
        self.costo_envio = float(costo_envio)
        self.direccion_destino = str(direccion_destino).strip()
        self.direccion_envio = str(direccion_envio).strip()
        self.estado_delivery = "empacando"

    def to_dict(self):
        return {
            "codigo_seguimiento": self.codigo_seguimiento,
            "n_pedido": self.n_pedido,
            "nombre_repartidor": self.nombre_repartidor,
            "costo_envio": self.costo_envio,
            "direccion_destino": self.direccion_destino,
        }

    def actualizar_estado(self, nuevo_estado):
        self.estado_delivery = nuevo_estado


class Pedido:
    def __init__(self, n_pedido, dni_cliente, fecha_pedido, cliente, delivery):
        self.n_pedido = str(n_pedido).strip()
        self.dni_cliente = str(dni_cliente).strip()
        self.fecha_pedido = str(fecha_pedido)
        self.cliente = cliente
        self.delivery = delivery
        self.lista_det = []
        self.subtotal_meds = 0.0
        self.monto_total = 0.0
        self.estado_pedido = "Pendiente"

    def agregar_det(self, det):
        self.lista_det.append(det)
        self.subtotal_meds = round(sum(float(item.subtotal) for item in self.lista_det), 2)

    def calcular_total(self):
        self.subtotal_meds = round(sum(float(item.subtotal) for item in self.lista_det), 2)
        costo_env = float(self.delivery.costo_envio) if self.delivery else 0.0
        self.monto_total = round(self.subtotal_meds + costo_env, 2)

    def confirmar_pedido(self):
        self.estado_pedido = "Confirmado"

    def cancelar_pedido(self):
        self.estado_pedido = "Cancelado"

    def to_dict(self):
        return {
            "n_pedido": self.n_pedido,
            "DNI_cliente": self.dni_cliente,
            "fecha_pedido": self.fecha_pedido,
            "monto_total": self.monto_total,
            "estado_pedido": self.estado_pedido,
        }