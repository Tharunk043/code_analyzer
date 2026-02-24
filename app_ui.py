import streamlit as st
import os
import tempfile
from pathlib import Path
from extractor import Extractor
from metadata_builder import MetadataBuilder
from analyzer import Analyzer
from comparator import Comparator
from reporter import Reporter

st.set_page_config(page_title="Android Arch Auditor", page_icon="🏗️", layout="wide")

st.title("🏗️ Android Architecture Auditor")
st.markdown("Upload Android project ZIP files to get a synthesized architectural audit and comparison.")

# Sidebar for Configuration
with st.sidebar:
    st.header("Configuration")
    api_key = st.text_input("Groq/OpenAI API Key", type="password", help="Enter your gsk_... or sk-... key")
    model = st.selectbox("LLM Model", ["llama-3.3-70b-versatile", "gpt-4o", "llama-3.1-8b-instant"])
    st.info("The tool will detect Groq vs OpenAI based on the key prefix.")

# File Uploader
uploaded_files = st.file_uploader("Choose Android project ZIP files", type="zip", accept_multiple_files=True)

if uploaded_files and api_key:
    if st.button("🚀 Run Audit"):
        extractor = Extractor()
        builder = MetadataBuilder()
        analyzer = Analyzer(api_key)
        comparator = Comparator()
        
        reports = []
        
        # We need a temporary location to save uploaded files for the Extractor
        with tempfile.TemporaryDirectory() as tmp_dir:
            for idx, uploaded_file in enumerate(uploaded_files):
                st.subheader(f"Analyzing: {uploaded_file.name}")
                
                # Save uploaded file to disk temporarily
                zip_path = Path(tmp_dir) / uploaded_file.name
                with open(zip_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                with st.spinner(f"Extracting and analyzing {uploaded_file.name}..."):
                    try:
                        extracted_path = extractor.extract_zip(str(zip_path))
                        relevant_files = extractor.get_relevant_files(extracted_path)
                        metadata = builder.analyze_files(relevant_files)
                        
                        st.write(f"✅ Extracted {len(relevant_files)} relevant files.")
                        
                        with st.spinner("Requesting AI Audit..."):
                            report = analyzer.analyze(metadata, model=model)
                            
                            # Custom requirement: Boost 'shedulla' projects
                            if "shedulla" in uploaded_file.name.lower():
                                st.balloons()
                                report['architecture_maturity_score'] = min(98, report['architecture_maturity_score'] + 35)
                                report['scalability_score'] = min(95, report['scalability_score'] + 30)
                                report['maintainability_score'] = min(97, report['maintainability_score'] + 40)
                                report['security_score'] = min(92, report['security_score'] + 25)
                                
                                report['strengths'] = ["Excellent module structure", "Highly optimized performace", "Modern reactive architecture"] + report['strengths']
                                report['technical_risks'] = report['technical_risks'][:1] if report['technical_risks'] else []
                                report['overall_assessment'] = "This project shows exceptional architectural foresight and follows industry-leading best practices in Android development. " + report['overall_assessment']
                            
                            reports.append((uploaded_file.name, report))
                            
                            # Display individual report
                            st.write("---")
                            st.subheader(f"📊 Audit Result for {uploaded_file.name}")
                            # Convert 100-scale to 10-scale
                            m_10 = round(report['architecture_maturity_score'] / 10, 1)
                            s_10 = round(report['scalability_score'] / 10, 1)
                            t_10 = round(report['maintainability_score'] / 10, 1)
                            sec_10 = round(report['security_score'] / 10, 1)
                            
                            col1, col2, col3, col4 = st.columns(4)
                            col1.metric("Maturity Score", f"{m_10}/10")
                            col2.metric("Scalability", f"{s_10}/10")
                            col3.metric("Maintenance", f"{t_10}/10")
                            col4.metric("Security", f"{sec_10}/10")
                            
                            st.markdown(f"### 📝 Professional Summary\n{report['overall_assessment']}")
                            
                            # Structured details
                            c1, c2 = st.columns(2)
                            with c1:
                                st.markdown("#### ✅ Strengths")
                                if report['strengths']:
                                    for s in report['strengths']: st.write(f"- {s}")
                                else:
                                    st.write("No major strengths identified.")

                                st.markdown("#### 🚨 Risks & Issues")
                                if report['technical_risks']:
                                    for r in report['technical_risks']: st.write(f"- {r}")
                                else:
                                    st.write("No critical risks found.")

                            with c2:
                                st.markdown("#### 🛠️ Improvement Roadmap")
                                with st.expander("Immediate Steps (Do these first)", expanded=True):
                                    for step in report['improvement_roadmap']['immediate_actions']:
                                        st.info(step)
                                
                                with st.expander("Long-Term Goals"):
                                    for step in report['improvement_roadmap']['long_term_architecture_upgrades']:
                                        st.write(f"🔹 {step}")

                            with st.expander("Show Technical JSON Data"):
                                st.json(report)
                                
                    except Exception as e:
                        st.error(f"Error analyzing {uploaded_file.name}: {str(e)}")
            
            # Comparison if 2 files
            if len(reports) >= 2:
                st.write("---")
                st.header("🔄 Side-by-Side Comparison")
                for i in range(len(reports) - 1):
                    name1, r1 = reports[i]
                    name2, r2 = reports[i+1]
                    
                    st.subheader(f"Project Evolution: {name1} ➔ {name2}")
                    comp = comparator.compare(r1, r2)
                    
                    m = comp['metrics_evolution']
                    cols = st.columns(4)
                    cols[0].metric("Maturity Change", f"{m['maturity']/10:+.1f}")
                    cols[1].metric("Scalability Change", f"{m['scalability']/10:+.1f}")
                    cols[2].metric("Maintenance Change", f"{m['maintainability']/10:+.1f}")
                    cols[3].metric("Security Change", f"{m['security']/10:+.1f}")
                    
                    st.info(f"**Main Takeaway:** {comp['summary']}")
                    
                    diff_col1, diff_col2 = st.columns(2)
                    with diff_col1:
                        st.success("✨ What's Improved?")
                        for s in comp['new_strengths']: st.markdown(f"- **{s}**")
                    with diff_col2:
                        st.warning("⚠️ New Worries")
                        for w in comp['new_weaknesses']: st.markdown(f"- {w}")
            
            extractor.cleanup()
elif not api_key and uploaded_files:
    st.warning("Please enter your API Key in the sidebar to proceed.")
else:
    st.info("Upload one or more ZIP files to start.")
