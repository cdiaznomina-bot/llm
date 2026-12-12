"""
Interfaz web (Streamlit) del asistente de atención a clientes.

Autor: Cesar X. Diaz

Uso:
    streamlit run app.py
"""

import contextlib
import io

import streamlit as st

import asistente

st.set_page_config(page_title="Sol de Casa Energía — Atención a clientes", page_icon="☀️")

ETIQUETAS = {
    "faq": "Duda frecuente",
    "estatus": "Estatus de instalación",
    "garantia": "Garantía",
    "queja": "Queja",
    "otro": "Otro",
}

if "historial" not in st.session_state:
    st.session_state.historial = []  # mensajes que se muestran en pantalla
if "contrato" not in st.session_state:
    st.session_state.contrato = ""


def mostrar_etiquetas(mensaje):
    """Etiqueta de categoría y de escalamiento debajo de cada respuesta."""
    texto = f"Categoría: **{ETIQUETAS.get(mensaje['categoria'], mensaje['categoria'])}**"
    texto += "  ·  🔴 **Escalado a un asesor humano**" if mensaje["escalado"] else "  ·  🟢 Resuelto por el asistente"
    st.caption(texto)
    if mensaje.get("acciones"):
        with st.expander("Acciones del sistema (simuladas)"):
            st.code(mensaje["acciones"], language=None)


# ----- Barra lateral: contrato -----
with st.sidebar:
    st.header("Tu contrato")
    contrato = st.text_input("Número de contrato", placeholder="SOL-1003", help="Formato SOL-1234. Es opcional para dudas generales.")
    contrato = asistente.normalizar_contrato(contrato)

    if contrato != st.session_state.contrato:
        # Si cambia el contrato se empieza una conversación nueva (no se mezclan datos de dos clientes)
        st.session_state.contrato = contrato
        st.session_state.historial = []

    if contrato:
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                cliente = asistente.buscar_cliente(contrato)
        except asistente.ErrorAsistente as error:
            cliente = None
            st.error(str(error))
        if cliente:
            st.success(f"{cliente['nombre']}\n\nEstatus: {cliente['estatus']}")
        else:
            st.warning(f"No encontré el contrato {contrato}. Revisa el número; mientras tanto puedo contestar dudas generales.")

    st.divider()
    st.caption("Contratos de ejemplo (datos ficticios): SOL-1001 a SOL-1007")
    st.caption(f"Modelo: {asistente.MODELO}")
    if st.button("Nueva conversación"):
        st.session_state.historial = []
        st.rerun()

# ----- Chat -----
st.title("☀️ Sol de Casa Energía")
st.write("Asistente virtual de atención a clientes. Pregunta por tu instalación, tus fechas de visita o tu garantía.")

for mensaje in st.session_state.historial:
    with st.chat_message(mensaje["role"]):
        st.write(mensaje["content"])
        if mensaje["role"] == "assistant":
            mostrar_etiquetas(mensaje)

pregunta = st.chat_input("Escribe tu mensaje…")
if pregunta:
    with st.chat_message("user"):
        st.write(pregunta)

    # Historial en el formato que espera la API (solo rol y contenido)
    historial_api = [{"role": m["role"], "content": m["content"]} for m in st.session_state.historial]

    with st.chat_message("assistant"):
        salida = io.StringIO()  # aquí se capturan los print de las acciones simuladas
        try:
            with st.spinner("Consultando…"), contextlib.redirect_stdout(salida):
                resultado = asistente.responder(pregunta, st.session_state.contrato, historial_api)
        except asistente.ErrorAsistente as error:
            st.error(str(error))
        else:
            respuesta = {
                "role": "assistant",
                "content": resultado["respuesta"],
                "categoria": resultado["categoria"],
                "escalado": resultado["escalado"],
                "acciones": salida.getvalue().strip(),
            }
            st.write(respuesta["content"])
            mostrar_etiquetas(respuesta)
            st.session_state.historial.append({"role": "user", "content": pregunta})
            st.session_state.historial.append(respuesta)
