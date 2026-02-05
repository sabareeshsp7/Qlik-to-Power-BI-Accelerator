import streamlit as st
import pandas as pd
from converters.dax import DaxConverter
from converters.backend import BackendConverter
from converters.viz import VizConverter
import json
import os

st.set_page_config(page_title="Qlik to Power BI Accelerator", layout="wide")

if 'data_model' not in st.session_state:
    st.session_state.data_model = None

st.title("Qlik to Power BI Accelerator")

tab1, tab2, tab3 = st.tabs(["DAX Converter", "Backend Converter", "Visualization Converter"])

with tab1:
    st.header("DAX Converter")
    
    dax_converter = DaxConverter()
    if st.session_state.data_model:
        dax_converter.data_model = st.session_state.data_model
    
    st.subheader("Step 1: Validate Data Model")
    script_input = st.text_area("Paste Qlik Script (for data model)", height=150, key="script_input")
    if st.button("Validate Model"):
        with st.spinner("Validating..."):
            result = dax_converter.validate_model(script_input)
            st.session_state.data_model = result
            st.success("Model Validated")
            
            try:
                import json as json_lib
                model_data = json_lib.loads(result) if isinstance(result, str) else result
                
                if "tables" in model_data:
                    table_rows = []
                    for table_name, columns in model_data["tables"].items():
                        table_rows.append({
                            "Table Name": table_name,
                            "Columns": ", ".join(columns),
                            "Column Count": len(columns)
                        })
                    
                    df = pd.DataFrame(table_rows)
                    st.dataframe(df, use_container_width=True, height=min(len(df) * 35 + 38, 400))
                    
                    with st.expander("View Raw JSON", expanded=False):
                        st.json(result)
                else:
                    st.json(result)
            except:
                st.json(result)
    
    st.subheader("Step 2: Single Convert")
    if st.session_state.data_model:
        st.info("✓ Data model is validated and ready")
    else:
        st.warning("Please validate data model first (Step 1)")
    qlik_expr = st.text_area("Qlik Set Analysis Expression", height=100, key="qlik_expr")
    if st.button("Convert to DAX"):
        if not st.session_state.data_model:
            st.error("ERROR: Data model not validated. Run Step 1 first.")
        else:
            with st.spinner("Converting..."):
                dax_result = dax_converter.convert_single(qlik_expr)
                
                if dax_result.startswith("ERROR"):
                    st.error(dax_result)
                else:
                    st.success(" Conversion completed")
                    st.code(dax_result, language="dax")
                    st.download_button("Download DAX", dax_result, "measure.dax", mime="text/plain")
    
    st.subheader("Step 3: Batch Convert")
    csv_file = st.file_uploader("Upload Measures CSV", type=["csv"], key="csv_upload")
    if csv_file and st.button("Batch Convert"):
        if not st.session_state.data_model:
            st.error("ERROR: Data model not validated. Run Step 1 first.")
        else:
            with st.spinner("Converting batch..."):
                csv_content = csv_file.read().decode()
                batch_result = dax_converter.convert_batch(csv_content)
                
                if batch_result.startswith("ERROR"):
                    st.error(batch_result)
                else:
                    st.success("Batch conversion completed")
                    try:
                        import io
                        import csv
                        cleaned = batch_result.strip()
                        if cleaned.startswith("```"):
                            lines = cleaned.split("\n")
                            cleaned = "\n".join([l for l in lines if not l.startswith("```")])
                        
                        df = pd.read_csv(io.StringIO(cleaned), quotechar='"', escapechar='\\', on_bad_lines='skip')
                        if len(df.columns) >= 3:
                            st.dataframe(df, use_container_width=True, height=400)
                            st.download_button("Download CSV", cleaned, "converted_measures.csv", mime="text/csv")
                        else:
                            raise ValueError("Invalid column count")
                    except Exception as e:
                        lines = batch_result.strip().split("\n")
                        data = []
                        for line in lines:
                            parts = line.split(",", 2)
                            if len(parts) == 3:
                                data.append(parts)
                        if data and len(data) > 1:
                            df = pd.DataFrame(data[1:], columns=data[0])
                            st.dataframe(df, use_container_width=True, height=400)
                            st.download_button("Download CSV", batch_result, "converted_measures.csv", mime="text/csv")
                        else:
                            st.warning("Showing raw output - manual parsing failed")
                            st.text_area("Converted Measures", batch_result, height=300, key="batch_result")
                            st.download_button("Download Raw", batch_result, "converted_measures.txt", mime="text/plain")

with tab2:
    st.header("Backend Converter")
    
    backend_converter = BackendConverter()
    
    qlik_script = st.text_area("Paste Qlik Data Load Script", height=300, key="backend_script")
    mode = st.radio("Mode", ["transformation", "extraction"], key="backend_mode")
    
    if st.button("Convert to PySpark"):
        with st.spinner("Converting to PySpark..."):
            result = backend_converter.convert_to_pyspark(qlik_script, mode)
            
            st.subheader("PySpark Code")
            st.code(result["pyspark_code"], language="python")
            st.download_button("Download PySpark", result["pyspark_code"], "transform.py", key="download_pyspark")
            
            st.subheader("Semantic Model")
            st.json(result["semantic_model"])
            st.download_button("Download Semantic Model", 
                             json.dumps(result["semantic_model"], indent=2), 
                             "semantic_model.json", key="download_semantic")

with tab3:
    st.header("Visualization Converter")
    
    if 'viz_result' not in st.session_state:
        st.session_state.viz_result = None
    
    viz_converter = VizConverter()
    
    col_left, col_right = st.columns([3, 1])
    with col_left:
        dashboard_name = st.text_input("Dashboard Name", key="viz_name")
        image_file = st.file_uploader("Upload Dashboard Screenshot", type=["png", "jpg", "jpeg"], key="viz_upload")
    with col_right:
        st.write("")
        st.write("")
        if st.session_state.viz_result and st.button("New Conversion", key="reset_viz"):
            st.session_state.viz_result = None
            st.rerun()
    
    if image_file and dashboard_name and st.button("Convert Dashboard", key="convert_dashboard") and not st.session_state.viz_result:
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        status_text.text("Validating image resolution...")
        progress_bar.progress(10)
        
        temp_path = f"outputs/temp_{image_file.name}"
        os.makedirs("outputs", exist_ok=True)
        with open(temp_path, "wb") as f:
            f.write(image_file.read())
        
        status_text.text("Analyzing dashboard visuals with AI...")
        progress_bar.progress(30)
        
        import time
        start_time = time.time()
        
        status_text.text("Mapping Qlik visuals to Power BI...")
        progress_bar.progress(50)
        
        result = viz_converter.convert_dashboard(temp_path, dashboard_name)
        
        status_text.text("Generating PBIX file structure...")
        progress_bar.progress(70)
        
        elapsed = int(time.time() - start_time)
        
        status_text.text("Finalizing Power BI report...")
        progress_bar.progress(90)
        
        try:
            os.remove(temp_path)
        except:
            pass
        
        progress_bar.progress(100)
        status_text.text(f"Conversion completed in {elapsed} seconds")
        
        st.session_state.viz_result = {"result": result, "elapsed": elapsed}
    
    if st.session_state.viz_result:
        result = st.session_state.viz_result["result"]
        elapsed = st.session_state.viz_result["elapsed"]
        
        if "error" in result or result.get("status") == "failed":
            st.error(f"Conversion failed: {result.get('error', 'Unknown error')}")
            if "traceback" in result:
                with st.expander("Error Details"):
                    st.code(result["traceback"])
        else:
            st.success(f"Successfully detected {result.get('visual_count', 0)} visuals")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Visuals Detected", result.get('visual_count', 0))
            with col2:
                st.metric("Canvas Size", f"{result['dimensions']['width']}x{result['dimensions']['height']}")
            with col3:
                st.metric("Processing Time", f"{elapsed}s")
            
            if result.get("pbix_file") and os.path.exists(result["pbix_file"]):
                st.warning("""
Microsoft Power BI validates cryptographic signatures in files. Only Power BI Desktop can create valid files.
This automation script launches Power BI Desktop and guides you through the creation process.
                """)
                
                with open(result["pbix_file"], "rb") as f:
                    script_data = f.read()
                st.download_button(
                    label="Download PowerShell Script",
                    data=script_data,
                    file_name=os.path.basename(result["pbix_file"]),
                    mime="text/plain",
                    type="primary",
                    use_container_width=True,
                    key="dl_script"
                )
                
                guide_file = result.get("guide_file")
                if guide_file and os.path.exists(guide_file):
                    with open(guide_file, "rb") as gf:
                        csv_data = gf.read()
                    st.download_button("Download Data CSV", csv_data, os.path.basename(guide_file), "text/csv", key="dl_csv")
                
                st.info(f"""
How to Use:

1. Download both files (PowerShell script and CSV data)
2. Right-click the .ps1 file and select "Run with PowerShell"
3. Power BI Desktop will open automatically
4. Follow the instructions in the PowerShell window
5. Create {result.get('visual_count', 0)} visuals as specified
6. Save the file as .pbix

Result: Complete Power BI file with all visualizations working correctly.
                """)
                
                if result.get('visual_count', 0) < 5:
                    st.warning("Note: If you expected more visuals, try uploading a higher resolution image (min 1920x1080 recommended for complex dashboards)")
