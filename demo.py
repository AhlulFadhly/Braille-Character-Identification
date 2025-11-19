import streamlit as st
from PIL import Image
import numpy as np
import cv2
from translate import detect_braille    
from spellchecker import autocorrect_paragraph_smart

st.set_page_config(page_title="Braille Character Identifier", layout="wide")

st.markdown(
    """
    <h1 style='text-align: center; margin-bottom: 2rem;'>Braille Character Identification</h1>
    """,
    unsafe_allow_html=True
)

# Layout 3 kolom
col1, col2= st.columns([2, 5], gap="large")

with col1:
    st.header("Image Input")
    uploaded_file = st.file_uploader("Drag and drop file here", type=["jpg", "jpeg", "png"], label_visibility="collapsed")

    if uploaded_file is not None:
        input_img = Image.open(uploaded_file).convert("RGB")
        st.image(input_img, caption="Input Image", use_container_width=True)

        with st.spinner("Detecting Braille..."):
            img_np = np.array(input_img)
            img_cv2 = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)

            try:
                result_img, braille_text = detect_braille(img_cv2)
            except Exception as e:
                result_img = img_cv2
                braille_text = ""
                st.warning("No Braille detected or detection failed.")

            result_img_rgb = cv2.cvtColor(result_img, cv2.COLOR_BGR2RGB)
            st.session_state["result_img"] = result_img_rgb
            st.session_state["braille_result"] = braille_text

with col2:
    st.header("Detection Result")
    if "result_img" in st.session_state:
        st.image(st.session_state["result_img"], caption="Detected Braille Characters", use_container_width=True)


out_col1, out_col2 = st.columns(2)

with out_col1:
    st.header("Translation Output")
    braille_text = st.session_state.get("braille_result", "").strip()
    st.markdown(
    f"<div style='font-size: 32px; padding: 1rem; background-color: #1A1C24; color: #fff; border-radius: 8px;'>{braille_text.replace(' ', '&nbsp;').replace('\n', '<br>')}</div>",
    unsafe_allow_html=True)


with out_col2:
    st.header("Autocorrect Output")
    if braille_text:
        if st.button("Run Autocorrect"):
            corrected_text = autocorrect_paragraph_smart(braille_text)
            st.markdown(
            f"<div style='font-size: 32px; padding: 1rem; background-color: #1A1C24; color: #fff; border-radius: 8px;'>{corrected_text.replace(' ', '&nbsp;').replace('\n', '<br>')}</div>",
            unsafe_allow_html=True)
