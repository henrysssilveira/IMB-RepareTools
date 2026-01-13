import streamlit as st
from pathlib import Path
import cleanup  # <-- importa cleanup.py

st.set_page_config(page_title="Limpeza TEMP", layout="wide")
st.title("Limpeza de %TEMP%")

# Estado (para manter preview entre cliques)
if "temp_preview_files" not in st.session_state:
    st.session_state.temp_preview_files = []
if "temp_preview_total" not in st.session_state:
    st.session_state.temp_preview_total = 0
if "temp_folder" not in st.session_state:
    st.session_state.temp_folder = None

# Detecta TEMP do usuário
try:
    temp_folder = cleanup.get_user_temp_folder()
except Exception as e:
    st.error(str(e))
    st.stop()

ok, reason = cleanup.is_safe_temp_folder(temp_folder)
if not ok:
    st.error(f"TEMP detectado: {temp_folder}\n\nMotivo: {reason}")
    st.stop()

st.caption(f"TEMP detectado: {temp_folder}")

with st.sidebar:
    st.header("Configuração")

    recursive = st.checkbox("Buscar em subpastas", value=True)
    older_only = st.checkbox("Apagar somente arquivos mais antigos que X horas", value=True)
    older_than_hours = None
    if older_only:
        older_than_hours = st.number_input("Horas", min_value=0.0, value=24.0, step=1.0)

    max_items = st.number_input("Limite de arquivos na prévia", min_value=100, value=5000, step=100)

    st.divider()
    btn_preview = st.button("🔎 Prévia", use_container_width=True)
    btn_run = st.button("🧹 Executar limpeza", use_container_width=True)
    btn_clear = st.button("🧼 Limpar prévia", use_container_width=True)

# Ações
if btn_clear:
    st.session_state.temp_preview_files = []
    st.session_state.temp_preview_total = 0

if btn_preview:
    files, total = cleanup.preview_files(
        folder=temp_folder,
        older_than_hours=older_than_hours,
        recursive=recursive,
        max_items=int(max_items),
    )
    st.session_state.temp_preview_files = files
    st.session_state.temp_preview_total = total

# UI
colA, colB = st.columns([2, 1], gap="large")

with colA:
    st.subheader("Prévia (o que será apagado)")
    if st.session_state.temp_preview_files:
        st.write(f"Arquivos encontrados: **{len(st.session_state.temp_preview_files)}**")
        st.write(f"Tamanho estimado: **{cleanup.bytes_to_human(st.session_state.temp_preview_total)}**")

        st.dataframe(
            st.session_state.temp_preview_files[:300],
            use_container_width=True,
            hide_index=True,
        )
        st.caption("Mostrando até 300 itens.")
    else:
        st.info("Clique em **Prévia** para listar arquivos.")

with colB:
    st.subheader("Execução / Logs")

    if btn_run:
        if not st.session_state.temp_preview_files:
            st.warning("Rode a **Prévia** primeiro.")
        else:
            with st.spinner("Apagando arquivos..."):
                deleted, failed, freed = cleanup.delete_files(st.session_state.temp_preview_files)

            st.success("Limpeza concluída!")
            st.metric("Apagados", str(len(deleted)))
            st.metric("Falharam", str(len(failed)))
            st.metric("Espaço liberado", cleanup.bytes_to_human(freed))

            with st.expander("✅ Apagados (primeiros 200)", expanded=True):
                st.code("\n".join(x["path"] for x in deleted[:200]) or "Nada apagado.")

            if failed:
                with st.expander("❌ Falhas (primeiras 50)", expanded=False):
                    st.write(failed[:50])

            # Reseta preview após execução (opcional)
            st.session_state.temp_preview_files = []
            st.session_state.temp_preview_total = 0
