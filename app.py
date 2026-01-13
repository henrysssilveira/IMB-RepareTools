import streamlit as st
from pathlib import Path
import drivers  # <-- importa o arquivo drivers.py
import chat  # <-- importa chat.py

st.set_page_config(page_title="ImbRepareTools", layout="wide")
st.title("ImbRepareTools")

# EXEMPLO: “tela” de Drivers dentro do app.py (se quiser tudo em um arquivo)
st.header("Drivers")

scan_cmd = st.text_input("Comando SCAN", value=r'"C:\Ferramentas\Tool\tool.exe" /scan /report "C:\Ferramentas\Tool\report.json"')
apply_cmd = st.text_input("Comando APPLY", value=r'"C:\Ferramentas\Tool\tool.exe" /apply /silent')
report_path = st.text_input("Report path (opcional)", value=r"C:\Ferramentas\Tool\report.json")

col1, col2 = st.columns(2)

if "scan_payload" not in st.session_state:
    st.session_state.scan_payload = None

with col1:
    if st.button("🔎 Verificar drivers"):
        payload = drivers.scan_drivers(scan_cmdline=scan_cmd, report_path=report_path)
        log = drivers.save_json_log(payload, prefix="driver_scan", base_dir=Path.cwd())
        st.session_state.scan_payload = payload
        st.success(f"Scan finalizado. Log: {log}")

with col2:
    disabled = not st.session_state.scan_payload or not st.session_state.scan_payload.get("ok")
    if st.button("✅ Aprovar atualização", disabled=disabled):
        payload = drivers.apply_drivers(apply_cmdline=apply_cmd)
        log = drivers.save_json_log(payload, prefix="driver_apply", base_dir=Path.cwd())
        st.success(f"Apply finalizado. Log: {log}")

if st.session_state.scan_payload:
    st.subheader("Resultado do Scan")
    scan = st.session_state.scan_payload
    if scan.get("updates"):
        st.dataframe(scan["updates"], use_container_width=True)
    else:
        st.info("Sem updates parseados do report. Veja stdout/stderr abaixo.")
    with st.expander("Logs (stdout/stderr)"):
        st.code(scan["result"]["stdout"] or "(sem stdout)")
        if scan["result"]["stderr"]:
            st.code(scan["result"]["stderr"])
