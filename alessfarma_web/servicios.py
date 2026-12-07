from supabase import create_client, Client
from modelo import (
    Proveedor,
    TipoMedicamento,
    Cliente,
    Medicamento,
    DetallePedido,
    Pedido,
    Delivery,
)


def conectar_supabase(supabase_url: str, supabase_key: str) -> Client:
    return create_client(supabase_url.strip(), supabase_key.strip())


def seleccion_de_la_lista(lista_items, indice):
    if not lista_items or indice < 0 or indice >= len(lista_items):
        return None
    return lista_items[indice]


class GestorMed:
    def __init__(self, supabase: Client = None):
        self.supabase = supabase
        self.proveedores = []
        self.tipos_med = []
        self.catalogo_meds = []

    def cargar_datos_iniciales(self):
        if not self.supabase:
            return

        res_prov = self.supabase.table("Proveedor").select("*").execute().data or []
        self.proveedores = [
            Proveedor(
                row.get("ruc_proveedor", ""),
                row.get("procedencia_proveedor", ""),
            )
            for row in res_prov
        ]

        res_tipos = self.supabase.table("Tipo_Medicamento").select("*").execute().data or []
        self.tipos_med = [
            TipoMedicamento(
                row.get("ID_tipo", ""),
                row.get("nombre_tipo", ""),
                row.get("descripcion", "") or "",
            )
            for row in res_tipos
        ]

        res_meds = self.supabase.table("Medicamento").select("*").execute().data or []
        self.catalogo_meds = [
            Medicamento(
                row.get("registro_sanitario", ""),
                row.get("ruc_proveedor", ""),
                row.get("ID_tipo", ""),
                row.get("principio_activo", ""),
                row.get("procedencia", ""),
                row.get("sector", ""),
                row.get("precio", 0.0),
                row.get("nombre_medicamento", ""),
                row.get("stock", 0),
            )
            for row in res_meds
        ]

    def agregar_proveedor(self, proveedor: Proveedor):
        self.proveedores.append(proveedor)
        if self.supabase:
            return self.supabase.table("Proveedor").insert(proveedor.to_dict()).execute().data
        return None

    def agregar_tipo_medicamento(self, tipo_med: TipoMedicamento):
        self.tipos_med.append(tipo_med)
        if self.supabase:
            return self.supabase.table("Tipo_Medicamento").insert(tipo_med.to_dict()).execute().data
        return None

    def agregar_medicamento(self, med: Medicamento):
        self.catalogo_meds.append(med)
        if self.supabase:
            return self.supabase.table("Medicamento").insert(med.to_dict()).execute().data
        return None

    def editar_medicamento(self, med: Medicamento, nuevo_nombre, nuevo_precio, nuevo_stock):
        med.nombre_medicamento = str(nuevo_nombre).strip()
        med.precio = float(nuevo_precio)
        med.stock = int(nuevo_stock)
        if self.supabase:
            return (
                self.supabase.table("Medicamento")
                .update(
                    {
                        "nombre_medicamento": med.nombre_medicamento,
                        "precio": med.precio,
                        "stock": med.stock,
                    }
                )
                .eq("registro_sanitario", med.registro_sanitario)
                .execute()
                .data
            )
        return None

    def actualizar_stock_en_bd(self, med: Medicamento):
        if not self.supabase:
            return None
        return (
            self.supabase.table("Medicamento")
            .update({"stock": int(med.stock)})
            .eq("registro_sanitario", med.registro_sanitario)
            .execute()
            .data
        )


class GestorPed:
    def __init__(self, gestor_med: GestorMed, supabase: Client = None):
        self.gestor_med = gestor_med
        self.supabase = supabase
        self.clientes = []
        self.repartidores = []
        self.pedidos = []
        self.cont_det = 1

    def cargar_datos_iniciales(self):
        if not self.supabase:
            return

        res_cli = self.supabase.table("Cliente").select("*").execute().data or []
        self.clientes = [
            Cliente(
                row.get("DNI_Cliente", ""),
                row.get("nombre_cliente", ""),
                row.get("ubicacion", ""),
                row.get("direccion_cliente", ""),
                row.get("telefono", ""),
            )
            for row in res_cli
        ]

        res_del_all = self.supabase.table("Delivery").select("*").execute().data or []
        delivery_por_pedido = {}
        for drow in res_del_all:
            n_ped = str(drow.get("n_pedido", "")).strip()
            delivery_por_pedido[n_ped] = drow
            rep = (drow.get("nombre_repartidor") or "").strip()
            if rep and rep not in self.repartidores:
                self.repartidores.append(rep)

        res_det_all = self.supabase.table("Detalle_Pedido").select("*").execute().data or []
        detalles_por_pedido = {}
        for det_row in res_det_all:
            n_ped = str(det_row.get("n_pedido", "")).strip()
            detalles_por_pedido.setdefault(n_ped, []).append(det_row)
            id_det = int(det_row.get("id_detalle_pedido") or 0)
            if id_det >= self.cont_det:
                self.cont_det = id_det + 1

        res_ped = self.supabase.table("Pedido").select("*").execute().data or []
        for row in res_ped:
            n_ped = str(row.get("n_pedido", "")).strip()
            dni_row = str(row.get("DNI_cliente", "")).strip()
            cli = next(
                (c for c in self.clientes if c.dni_cliente == dni_row),
                Cliente(dni_row, "Cliente Registrado", "", "", ""),
            )

            del_obj = None
            if n_ped in delivery_por_pedido:
                drow = delivery_por_pedido[n_ped]
                del_obj = Delivery(
                    drow.get("codigo_seguimiento", ""),
                    n_ped,
                    drow.get("nombre_repartidor", ""),
                    drow.get("costo_envio", 0.0),
                    drow.get("direccion_destino", ""),
                )
                del_obj.estado_delivery = row.get("estado_pedido", "Pendiente")

            ped = Pedido(n_ped, dni_row, row.get("fecha_pedido", ""), cli, del_obj)
            ped.monto_total = float(row.get("monto_total") or 0.0)
            ped.estado_pedido = row.get("estado_pedido", "Pendiente")

            for det_row in detalles_por_pedido.get(n_ped, []):
                reg_san = str(det_row.get("registro_sanitario", "")).strip()
                cant_val = int(det_row.get("cantidad") or 1)
                sub_val = float(det_row.get("subtotal") or 0.0)
                med = next(
                    (
                        m
                        for m in self.gestor_med.catalogo_meds
                        if m.registro_sanitario == reg_san
                    ),
                    Medicamento(
                        reg_san,
                        "",
                        "",
                        "",
                        "",
                        "",
                        sub_val / max(cant_val, 1),
                        reg_san,
                        0,
                    ),
                )
                det_obj = DetallePedido(
                    det_row.get("id_detalle_pedido", self.cont_det),
                    n_ped,
                    reg_san,
                    med,
                    cant_val,
                )
                ped.agregar_det(det_obj)

            self.pedidos.append(ped)

    def registrar_cliente(self, cliente: Cliente):
        self.clientes.append(cliente)
        if self.supabase:
            return self.supabase.table("Cliente").insert(cliente.to_dict()).execute().data
        return None

    def registrar_repartidor(self, nombre_repartidor: str):
        nombre_limpio = nombre_repartidor.strip()
        if nombre_limpio and nombre_limpio not in self.repartidores:
            self.repartidores.append(nombre_limpio)
        return nombre_limpio

    def guardar_en_supabase(self, ped: Pedido, del_obj: Delivery):
        if not self.supabase:
            return
        self.supabase.table("Pedido").insert(ped.to_dict()).execute()
        for det in ped.lista_det:
            self.supabase.table("Detalle_Pedido").insert(det.to_dict()).execute()
            self.gestor_med.actualizar_stock_en_bd(det.med)
        if del_obj:
            self.supabase.table("Delivery").insert(del_obj.to_dict()).execute()

    def actualizar_estado_pedido_bd(self, ped: Pedido):
        if not self.supabase:
            return
        self.supabase.table("Pedido").update({"estado_pedido": ped.estado_pedido}).eq(
            "n_pedido", ped.n_pedido
        ).execute()

    def cancelar_pedido_por_numero(self, n_pedido: str):
        ped = next((p for p in self.pedidos if p.n_pedido == n_pedido), None)
        if not ped or ped.estado_pedido == "Cancelado":
            return False
        for det in ped.lista_det:
            det.med.devolver_stock(det.cant)
            self.gestor_med.actualizar_stock_en_bd(det.med)
        ped.cancelar_pedido()
        if ped.delivery:
            ped.delivery.actualizar_estado("cancelado")
        self.actualizar_estado_pedido_bd(ped)
        return True