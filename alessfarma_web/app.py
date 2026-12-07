import time
from datetime import date
import pandas as pd
import streamlit as st
from modelo import (
    Proveedor,
    TipoMedicamento,
    Cliente,
    Medicamento,
    DetallePedido,
    Pedido,
    Delivery,
)
from servicios import conectar_supabase, seleccion_de_la_lista, GestorMed, GestorPed

st.set_page_config(page_title="AlessfarmaWeb - Farmacia Online", page_icon="💊", layout="wide")

DEFAULT_URL = "https://dahtrmgaquxjvocksrav.supabase.co"
DEFAULT_KEY = "sb_publishable_qGYob5UcbADt3SDWrnyuDg_H7b4Yvg5"

secret_url = ""
secret_key = ""
try:
    if "supabase" in st.secrets:
        secret_url = st.secrets["supabase"].get("url", "")
        secret_key = st.secrets["supabase"].get("key", "")
    else:
        secret_url = st.secrets.get("SUPABASE_URL", "")
        secret_key = st.secrets.get("SUPABASE_KEY", "")
except Exception:
    pass

st.sidebar.title("💊 AlessfarmaWeb")
st.sidebar.subheader("Conexión Supabase")
url_input = st.sidebar.text_input(
    "URL Supabase",
    value=secret_url or DEFAULT_URL,
    placeholder="https://xxxx.supabase.co",
)
key_input = st.sidebar.text_input(
    "API Key Supabase",
    value=secret_key or DEFAULT_KEY,
    type="password",
    placeholder="Tu clave de Supabase",
)

if not url_input.strip() or not key_input.strip():
    st.title("💊 AlessfarmaWeb - Sistema de Farmacia Online")
    st.info("Ingresa la **URL** y la **API Key** de tu proyecto Supabase en la barra lateral izquierda para comenzar.")
    st.stop()

if (
    "supabase_url" not in st.session_state
    or st.session_state.supabase_url != url_input.strip()
    or st.session_state.supabase_key != key_input.strip()
):
    try:
        supabase = conectar_supabase(url_input, key_input)
        gestor_med = GestorMed(supabase=supabase)
        gestor_ped = GestorPed(gestor_med, supabase=supabase)
        gestor_med.cargar_datos_iniciales()
        gestor_ped.cargar_datos_iniciales()
    except Exception as e:
        st.error(f"Error al conectar con Supabase: {e}")
        st.stop()

    st.session_state.supabase_url = url_input.strip()
    st.session_state.supabase_key = key_input.strip()
    st.session_state.gestor_med = gestor_med
    st.session_state.gestor_ped = gestor_ped
    st.session_state.carrito = []
    st.session_state.contador_pedidos = len(gestor_ped.pedidos) + 1

gestor_med = st.session_state.gestor_med
gestor_ped = st.session_state.gestor_ped

opcion = st.sidebar.radio(
    "Menú Principal",
    [
        "📦 Medicamentos y Proveedores",
        "👥 Clientes y Repartidores",
        "🛒 Generar Pedido (Carrito)",
        "🧾 Comprobante y Consultar Pedido",
        "❌ Cancelar Pedido",
        "📊 Reportes",
    ],
)

if opcion == "📦 Medicamentos y Proveedores":
    st.header("📦 Gestión de Proveedores, Tipos y Medicamentos")
    tab1, tab2, tab3, tab4 = st.tabs(
        ["📋 Catálogo", "🏭 Proveedor / Tipo", "➕ Nuevo Medicamento", "✏️ Editar Medicamento"]
    )

    with tab1:
        if gestor_med.catalogo_meds:
            st.dataframe([m.to_dict() for m in gestor_med.catalogo_meds], use_container_width=True)
        else:
            st.info("Aún no hay medicamentos registrados.")

    with tab2:
        c1, c2 = st.columns(2)
        with c1:
            with st.form("form_prov", clear_on_submit=True):
                st.subheader("Registrar Proveedor")
                ruc = st.text_input("RUC")
                proc = st.text_input("Procedencia")
                if st.form_submit_button("Guardar Proveedor") and ruc.strip() and proc.strip():
                    gestor_med.agregar_proveedor(Proveedor(ruc.strip(), proc.strip()))
                    st.success("Proveedor guardado en Supabase.")
                    st.rerun()
        with c2:
            with st.form("form_tipo", clear_on_submit=True):
                st.subheader("Registrar Tipo de Medicamento")
                id_t = st.text_input("ID Tipo (Ej. TIPO-01)")
                nom_t = st.text_input("Nombre del Tipo")
                desc_t = st.text_input("Descripción")
                if st.form_submit_button("Guardar Tipo") and id_t.strip() and nom_t.strip():
                    gestor_med.agregar_tipo_medicamento(
                        TipoMedicamento(id_t.strip(), nom_t.strip(), desc_t.strip())
                    )
                    st.success("Tipo de medicamento guardado en Supabase.")
                    st.rerun()

    with tab3:
        if not gestor_med.proveedores or not gestor_med.tipos_med:
            st.warning("Regístrese primero al menos un proveedor y un tipo de medicamento.")
        else:
            with st.form("form_med", clear_on_submit=True):
                idx_p = st.selectbox(
                    "Proveedor",
                    range(len(gestor_med.proveedores)),
                    format_func=lambda i: f"{gestor_med.proveedores[i].ruc_proveedor} - {gestor_med.proveedores[i].procedencia_proveedor}",
                )
                idx_t = st.selectbox(
                    "Tipo de Medicamento",
                    range(len(gestor_med.tipos_med)),
                    format_func=lambda i: f"{gestor_med.tipos_med[i].ID_tipo} - {gestor_med.tipos_med[i].nombre_tipo}",
                )
                reg = st.text_input("Registro Sanitario")
                nom = st.text_input("Nombre del Medicamento")
                prin = st.text_input("Principio Activo")
                proc_m = st.text_input("Procedencia")
                sec = st.text_input("Sector")
                pre = st.number_input("Precio S/", min_value=0.01, step=0.50)
                stk = st.number_input("Stock Inicial", min_value=0, step=1)
                if st.form_submit_button("Guardar Medicamento") and reg.strip() and nom.strip():
                    prov_s = seleccion_de_la_lista(gestor_med.proveedores, idx_p)
                    tipo_s = seleccion_de_la_lista(gestor_med.tipos_med, idx_t)
                    med_n = Medicamento(
                        reg.strip(),
                        prov_s.ruc_proveedor,
                        tipo_s.ID_tipo,
                        prin.strip(),
                        proc_m.strip(),
                        sec.strip(),
                        pre,
                        nom.strip(),
                        int(stk),
                    )
                    gestor_med.agregar_medicamento(med_n)
                    st.success("Medicamento registrado en Supabase.")
                    st.rerun()

    with tab4:
        if not gestor_med.catalogo_meds:
            st.info("No hay medicamentos para editar.")
        else:
            idx_e = st.selectbox(
                "Seleccione medicamento a editar",
                range(len(gestor_med.catalogo_meds)),
                format_func=lambda i: f"[{gestor_med.catalogo_meds[i].registro_sanitario}] {gestor_med.catalogo_meds[i].nombre_medicamento} (Stock: {gestor_med.catalogo_meds[i].stock})",
            )
            med_e = seleccion_de_la_lista(gestor_med.catalogo_meds, idx_e)
            with st.form("form_editar_med"):
                n_nom = st.text_input("Nuevo Nombre", value=med_e.nombre_medicamento)
                n_pre = st.number_input(
                    "Nuevo Precio S/", min_value=0.01, step=0.50, value=float(med_e.precio)
                )
                n_stk = st.number_input("Nuevo Stock", min_value=0, step=1, value=int(med_e.stock))
                if st.form_submit_button("Actualizar en Supabase"):
                    gestor_med.editar_medicamento(med_e, n_nom.strip(), n_pre, int(n_stk))
                    st.success("Medicamento actualizado en Supabase.")
                    st.rerun()

elif opcion == "👥 Clientes y Repartidores":
    st.header("👥 Registro de Clientes y Repartidores")
    c1, c2 = st.columns(2)
    with c1:
        with st.form("form_cli", clear_on_submit=True):
            st.subheader("Nuevo Cliente")
            dni = st.text_input("DNI")
            nom = st.text_input("Nombre Completo")
            ubi = st.text_input("Ubicación")
            dir_c = st.text_input("Dirección de Entrega")
            tel = st.text_input("Teléfono")
            if st.form_submit_button("Guardar Cliente") and dni.strip() and nom.strip():
                gestor_ped.registrar_cliente(
                    Cliente(dni.strip(), nom.strip(), ubi.strip(), dir_c.strip(), tel.strip())
                )
                st.success("Cliente guardado en Supabase.")
                st.rerun()
    with c2:
        with st.form("form_rep", clear_on_submit=True):
            st.subheader("Nuevo Repartidor")
            rep = st.text_input("Nombre del Repartidor")
            if st.form_submit_button("Registrar Repartidor") and rep.strip():
                gestor_ped.registrar_repartidor(rep.strip())
                st.success("Repartidor registrado.")
                st.rerun()

    st.divider()
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Clientes Registrados")
        st.dataframe([c.to_dict() for c in gestor_ped.clientes], use_container_width=True)
    with col_b:
        st.subheader("Repartidores Registrados")
        st.dataframe([{"Repartidor": r} for r in gestor_ped.repartidores], use_container_width=True)

elif opcion == "🛒 Generar Pedido (Carrito)":
    st.header("🛒 Generar Pedido y Carrito de Compras")
    if not gestor_ped.clientes or not gestor_ped.repartidores or not gestor_med.catalogo_meds:
        st.warning("Necesita al menos 1 cliente, 1 repartidor y 1 medicamento registrado.")
    else:
        c1, c2, c3 = st.columns(3)
        with c1:
            idx_c = st.selectbox(
                "Cliente",
                range(len(gestor_ped.clientes)),
                format_func=lambda i: f"{gestor_ped.clientes[i].nombre} ({gestor_ped.clientes[i].dni_cliente})",
            )
        with c2:
            idx_r = st.selectbox(
                "Repartidor",
                range(len(gestor_ped.repartidores)),
                format_func=lambda i: gestor_ped.repartidores[i],
            )
        with c3:
            costo_env = st.number_input("Costo de Envío S/", min_value=0.0, step=0.50, value=8.50)

        cli_sel = seleccion_de_la_lista(gestor_ped.clientes, idx_c)
        rep_sel = seleccion_de_la_lista(gestor_ped.repartidores, idx_r)

        st.subheader("Agregar Medicamento al Carrito")
        m1, m2, m3 = st.columns([3, 1, 1])
        with m1:
            idx_m = st.selectbox(
                "Medicamento",
                range(len(gestor_med.catalogo_meds)),
                format_func=lambda i: f"{gestor_med.catalogo_meds[i].nombre_medicamento} - S/{gestor_med.catalogo_meds[i].precio:.2f} (Stock: {gestor_med.catalogo_meds[i].stock})",
            )
        med_sel = seleccion_de_la_lista(gestor_med.catalogo_meds, idx_m)
        with m2:
            cant_sel = st.number_input(
                "Cantidad", min_value=1, max_value=max(med_sel.stock, 1), step=1
            )
        with m3:
            st.write("")
            st.write("")
            if st.button("Agregar al carrito") and med_sel.stock >= cant_sel:
                st.session_state.carrito.append(
                    {
                        "med": med_sel,
                        "cant": int(cant_sel),
                        "subtotal": float(med_sel.precio * cant_sel),
                    }
                )
                st.rerun()

        if st.session_state.carrito:
            st.subheader("Carrito Actual")
            st.dataframe(
                [
                    {
                        "Medicamento": i["med"].nombre_medicamento,
                        "Cantidad": i["cant"],
                        "Subtotal S/": i["subtotal"],
                    }
                    for i in st.session_state.carrito
                ],
                use_container_width=True,
            )
            quiere_mas = st.radio("¿Quiere comprar más medicina?", ["Sí", "No"], horizontal=True)
            if quiere_mas == "No":
                if st.button("Generar Factura y Procesar Pedido", type="primary"):
                    n_ped = f"PED-{date.today().year}-{st.session_state.contador_pedidos:03d}"
                    cod_seg = f"TRACK-{st.session_state.contador_pedidos:04d}"
                    del_obj = Delivery(cod_seg, n_ped, rep_sel, costo_env, cli_sel.direccion_cliente)
                    ped_obj = Pedido(
                        n_ped, cli_sel.dni_cliente, str(date.today()), cli_sel, del_obj
                    )
                    for item in st.session_state.carrito:
                        item["med"].actualizar_stock(item["cant"])
                        det = DetallePedido(
                            gestor_ped.cont_det,
                            n_ped,
                            item["med"].registro_sanitario,
                            item["med"],
                            item["cant"],
                        )
                        gestor_ped.cont_det += 1
                        ped_obj.agregar_det(det)
                    ped_obj.calcular_total()
                    ped_obj.confirmar_pedido()
                    gestor_ped.guardar_en_supabase(ped_obj, del_obj)
                    gestor_ped.pedidos.append(ped_obj)
                    st.session_state.carrito = []
                    st.session_state.contador_pedidos += 1
                    estado_box = st.empty()
                    for est in ["empacando", "en camino", "entregado"]:
                        del_obj.actualizar_estado(est)
                        if est == "entregado":
                            ped_obj.estado_pedido = "Entregado"
                            gestor_ped.actualizar_estado_pedido_bd(ped_obj)
                        estado_box.info(
                            f"Estado actual del pedido **{ped_obj.n_pedido}**: **{ped_obj.estado_pedido}** | Delivery: **{del_obj.estado_delivery}**"
                        )
                        time.sleep(1.0)
                    st.success(
                        f"Comprobante generado para {ped_obj.n_pedido} por S/ {ped_obj.monto_total:.2f}"
                    )

elif opcion == "🧾 Comprobante y Consultar Pedido":
    st.header("🧾 Comprobante y Consultar Pedido por Número")
    num_buscar = st.text_input("Ingrese el N° de Pedido (Ej. PED-2026-001)")
    if num_buscar.strip():
        ped_hallado = next((p for p in gestor_ped.pedidos if p.n_pedido == num_buscar.strip()), None)
        if not ped_hallado:
            st.warning("No se encontró ese número de pedido.")
        else:
            st.subheader(f"Comprobante — Pedido {ped_hallado.n_pedido}")
            st.write(
                f"**Cliente:** {ped_hallado.cliente.nombre} (DNI: {ped_hallado.dni_cliente})"
            )
            st.write(
                f"**Fecha:** {ped_hallado.fecha_pedido} | **Estado:** {ped_hallado.estado_pedido}"
            )
            if ped_hallado.delivery:
                st.write(
                    f"**Repartidor:** {ped_hallado.delivery.nombre_repartidor} | **Seguimiento:** {ped_hallado.delivery.codigo_seguimiento} | **Costo Envío:** S/ {ped_hallado.delivery.costo_envio:.2f}"
                )
            st.dataframe(
                [
                    {
                        "ID Detalle": d.id_detalle_pedido,
                        "Registro": d.registro_sanitario,
                        "Medicamento": d.med.nombre_medicamento,
                        "Cantidad": d.cant,
                        "Subtotal S/": d.subtotal,
                    }
                    for d in ped_hallado.lista_det
                ],
                use_container_width=True,
            )
            st.metric("Monto Total (S/)", f"{ped_hallado.monto_total:.2f}")

elif opcion == "❌ Cancelar Pedido":
    st.header("❌ Cancelar Pedido y Reponer Stock")
    num_cancelar = st.text_input("Ingrese el N° de Pedido a cancelar")
    if st.button("Cancelar Pedido") and num_cancelar.strip():
        if gestor_ped.cancelar_pedido_por_numero(num_cancelar.strip()):
            st.success("Pedido cancelado y stock repuesto en Supabase.")
        else:
            st.error("No se pudo cancelar (verifica el número o si ya estaba cancelado).")

elif opcion == "📊 Reportes":
    st.header("📊 Reportes Gerenciales y Analítica — AlessfarmaWeb")

    pedidos_data = [
        {
            "n_pedido": p.n_pedido,
            "DNI_cliente": p.dni_cliente,
            "cliente": p.cliente.nombre if p.cliente else p.dni_cliente,
            "fecha_pedido": str(p.fecha_pedido),
            "estado_pedido": p.estado_pedido,
            "monto_total": float(p.monto_total),
            "repartidor": p.delivery.nombre_repartidor if p.delivery and p.delivery.nombre_repartidor else "Sin asignar",
            "costo_envio": float(p.delivery.costo_envio) if p.delivery else 0.0,
        }
        for p in gestor_ped.pedidos
    ]

    detalles_data = []
    for p in gestor_ped.pedidos:
        for d in p.lista_det:
            detalles_data.append(
                {
                    "id_detalle_pedido": d.id_detalle_pedido,
                    "n_pedido": d.n_pedido,
                    "estado_pedido": p.estado_pedido,
                    "registro_sanitario": d.registro_sanitario,
                    "nombre_medicamento": d.med.nombre_medicamento if d.med else d.registro_sanitario,
                    "cantidad": int(d.cant),
                    "subtotal": float(d.subtotal),
                }
            )

    medicamentos_data = [m.to_dict() for m in gestor_med.catalogo_meds]

    df_pedidos = pd.DataFrame(pedidos_data)
    df_detalles = pd.DataFrame(detalles_data)
    df_meds = pd.DataFrame(medicamentos_data)

    if df_pedidos.empty:
        st.info("Aún no hay pedidos registrados para generar reportes.")
    else:
        st.subheader("🔎 Filtros Automáticos")
        f1, f2, f3 = st.columns(3)
        estados_disp = sorted(df_pedidos["estado_pedido"].dropna().unique().tolist())
        repartidores_disp = sorted(df_pedidos["repartidor"].dropna().unique().tolist())

        with f1:
            estado_sel = st.multiselect("Estado del Pedido", estados_disp, default=estados_disp)
        with f2:
            rep_sel = st.multiselect("Repartidor", repartidores_disp, default=repartidores_disp)
        with f3:
            umbral_stock = st.slider("Alerta de Stock Crítico (menor a)", min_value=1, max_value=30, value=5)

        df_ped_filtrado = df_pedidos[
            df_pedidos["estado_pedido"].isin(estado_sel) & df_pedidos["repartidor"].isin(rep_sel)
        ].copy()

        df_ped_activos = df_ped_filtrado[df_ped_filtrado["estado_pedido"] != "Cancelado"]

        total_ingresos = round(float(df_ped_activos["monto_total"].sum()), 2) if not df_ped_activos.empty else 0.0
        cantidad_pedidos = int(len(df_ped_activos))
        ticket_promedio = round(total_ingresos / cantidad_pedidos, 2) if cantidad_pedidos > 0 else 0.0
        total_envios = round(float(df_ped_activos["costo_envio"].sum()), 2) if not df_ped_activos.empty else 0.0

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Ingresos Totales (S/)", f"S/ {total_ingresos:.2f}")
        k2.metric("Cantidad de Pedidos / Facturas", cantidad_pedidos)
        k3.metric("Ticket Promedio (S/)", f"S/ {ticket_promedio:.2f}")
        k4.metric("Total Envíos Delivery (S/)", f"S/ {total_envios:.2f}")

        st.divider()

        st.subheader("🚚 Desempeño y Ventas por Repartidor")
        if not df_ped_activos.empty:
            resumen_rep = (
                df_ped_activos.groupby("repartidor", as_index=False)
                .agg(
                    Cantidad_Pedidos=("n_pedido", "count"),
                    Total_Vendido_S=("monto_total", "sum"),
                    Promedio_Pedido_S=("monto_total", "mean"),
                )
                .sort_values("Total_Vendido_S", ascending=False)
            )
            resumen_rep["Total_Vendido_S"] = resumen_rep["Total_Vendido_S"].round(2)
            resumen_rep["Promedio_Pedido_S"] = resumen_rep["Promedio_Pedido_S"].round(2)

            col_t1, col_g1 = st.columns([1.3, 1])
            with col_t1:
                st.dataframe(resumen_rep, use_container_width=True)
            with col_g1:
                st.bar_chart(resumen_rep.set_index("repartidor")["Total_Vendido_S"])
        else:
            resumen_rep = pd.DataFrame()
            st.info("No hay pedidos activos con los filtros seleccionados.")

        st.divider()

        st.subheader("💊 Medicamentos Más Vendidos")
        if not df_detalles.empty:
            pedidos_validos = set(df_ped_activos["n_pedido"].tolist())
            df_det_val = df_detalles[df_detalles["n_pedido"].isin(pedidos_validos)]

            if not df_det_val.empty:
                ranking_meds = (
                    df_det_val.groupby(["registro_sanitario", "nombre_medicamento"], as_index=False)
                    .agg(
                        Unidades_Vendidas=("cantidad", "sum"),
                        Total_Generado_S=("subtotal", "sum"),
                    )
                    .sort_values("Unidades_Vendidas", ascending=False)
                )
                ranking_meds["Total_Generado_S"] = ranking_meds["Total_Generado_S"].round(2)
                st.dataframe(ranking_meds, use_container_width=True)
            else:
                ranking_meds = pd.DataFrame()
                st.info("No hay detalles de venta para los filtros elegidos.")
        else:
            ranking_meds = pd.DataFrame()
            st.info("Aún no hay detalles de pedidos registrados.")

        st.divider()

        st.subheader("⚠️ Stock Crítico y Descarga de Reportes (CSV)")
        if not df_meds.empty:
            df_critico = df_meds[df_meds["stock"] < umbral_stock]
            if not df_critico.empty:
                st.warning(f"Medicamentos con stock menor a {umbral_stock} unidades:")
                st.dataframe(df_critico[["registro_sanitario", "nombre_medicamento", "stock", "precio"]], use_container_width=True)
            else:
                st.success(f"Todos los medicamentos tienen stock igual o mayor a {umbral_stock} unidades.")

        d1, d2 = st.columns(2)
        with d1:
            csv_pedidos = df_ped_filtrado.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                label="⬇️ Descargar Reporte de Pedidos (CSV)",
                data=csv_pedidos,
                file_name="reporte_pedidos_alessfarma.csv",
                mime="text/csv",
            )
        with d2:
            df_export_meds = ranking_meds if not ranking_meds.empty else df_meds
            csv_meds = df_export_meds.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                label="⬇️ Descargar Reporte de Medicamentos (CSV)",
                data=csv_meds,
                file_name="reporte_medicamentos_alessfarma.csv",
                mime="text/csv",
            )