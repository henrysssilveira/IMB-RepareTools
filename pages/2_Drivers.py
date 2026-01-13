import streamlit as st
from pathlib import Path
import drivers

st.title("Drivers - Verificar e Atualizar")

scan_cmd = st.text_input("Comando SCAN", value=r'"C:\Ferramentas\Tool\tool.exe" /scan /report "C:\Ferramentas\Tool\report.json"')
apply_cmd = st.text_input("Comando APPLY", value=r'"C:\Ferramentas\Tool\tool.exe" /apply /silent')
report_path = st.text_input("Report path", value=r"C:\Ferramentas\Tool\report.json")

col1, col2 = st.columns(2)

if "scan_payload" not in st.session_state:
    st.session_state.scan_payload = None

with col1:
    if st.button("🔎 Verificar"):
        payload = drivers.scan_drivers(scan_cmd, report_path)
        log = drivers.save_json_log(payload, "driver_scan", base_dir=Path.cwd())
        st.session_state.scan_payload = payload
        st.success(f"Scan OK. Log: {log}")

with col2:
    disabled = not st.session_state.scan_payload or not st.session_state.scan_payload.get("ok")
    if st.button("✅ Aprovar atualização", disabled=disabled):
        payload = drivers.apply_drivers(apply_cmd)
        log = drivers.save_json_log(payload, "driver_apply", base_dir=Path.cwd())
        st.success(f"Apply OK. Log: {log}")

scan = st.session_state.scan_payload
if scan:
    st.subheader("Resultado")
    if scan.get("updates"):
        st.dataframe(scan["updates"], use_container_width=True)
    with st.expander("stdout/stderr"):
        st.code(scan["result"]["stdout"] or "(sem stdout)")
        if scan["result"]["stderr"]:
            st.code(scan["result"]["stderr"])
