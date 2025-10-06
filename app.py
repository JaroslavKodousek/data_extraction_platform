"""
Document Attribute Extraction Platform
Main Streamlit Application
"""

import os
import streamlit as st
import pandas as pd
from datetime import datetime
import streamlit.components.v1 as components
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Import services
from services import DocumentProcessor, OpenRouterClient, DocumentHighlighter

# Import configuration
from config import get_model_options, get_model_by_id, estimate_cost, build_extraction_prompt

# Import utilities
from utils import (
    init_session_state,
    validate_attribute_definition,
    check_duplicate_attributes,
    sanitize_attribute_name,
    parse_examples_input,
    extraction_results_to_json,
    extraction_results_to_csv,
    extraction_results_to_table,
    format_file_size,
    format_cost,
    create_download_filename,
    is_ready_for_extraction,
    get_extraction_summary,
    format_confidence_color,
    count_attributes,
    add_attribute,
    delete_attribute,
    clear_results,
    create_attribute_template
)

# Page configuration
st.set_page_config(
    page_title="Document Attribute Extraction Platform",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
init_session_state()

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .attribute-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #dee2e6;
        margin-bottom: 0.5rem;
    }
    .success-badge {
        background-color: #d4edda;
        color: #155724;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-weight: bold;
    }
    .warning-badge {
        background-color: #fff3cd;
        color: #856404;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-weight: bold;
    }
    .error-badge {
        background-color: #f8d7da;
        color: #721c24;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">📄 Document Attribute Extraction Platform</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Transform documents into structured data using AI</div>', unsafe_allow_html=True)

# Sidebar - Configuration
with st.sidebar:
    st.header("⚙️ Configuration")

    # API Configuration
    st.subheader("OpenRouter API")

    # Show info if API key is loaded from .env
    if os.getenv('OPENROUTER_API_KEY'):
        st.info("ℹ️ API key loaded from .env file")

    api_key = st.text_input(
        "API Key",
        type="password",
        value=st.session_state.api_key,
        help="Enter your OpenRouter API key or add it to .env file"
    )

    if api_key != st.session_state.api_key:
        st.session_state.api_key = api_key
        st.session_state.api_key_valid = False

    if api_key and not st.session_state.api_key_valid:
        if st.button("Validate API Key"):
            with st.spinner("Validating..."):
                client = OpenRouterClient(api_key)
                is_valid, message = client.validate_api_key()
                st.session_state.api_key_valid = is_valid
                if is_valid:
                    st.success(message)
                else:
                    st.error(message)

    if st.session_state.api_key_valid:
        st.success("✓ API Key Valid")

    # Model Selection
    st.subheader("Model Selection")
    model_options = get_model_options()

    selected_model = st.selectbox(
        "Select Model",
        options=list(model_options.keys()),
        format_func=lambda x: model_options[x],
        index=list(model_options.keys()).index(st.session_state.selected_model)
        if st.session_state.selected_model in model_options else 0
    )
    st.session_state.selected_model = selected_model

    # Show model details
    model_config = get_model_by_id(selected_model)
    if model_config:
        st.caption(f"Context: {model_config.context_window:,} tokens")
        cost_in = format_cost(model_config.cost_per_1k_input)
        cost_out = format_cost(model_config.cost_per_1k_output)
        st.caption(f"Cost: {cost_in}/1K input, {cost_out}/1K output")

    # Custom model option
    with st.expander("Use Custom Model"):
        custom_model = st.text_input("Model ID", placeholder="e.g., provider/model-name")
        if custom_model:
            if st.button("Use Custom Model"):
                st.session_state.selected_model = custom_model
                st.success(f"Using custom model: {custom_model}")

    st.divider()

    # Extraction Settings
    st.subheader("Extraction Settings")

    extraction_strategy = st.radio(
        "Strategy",
        options=["single-shot", "multi-pass"],
        index=0 if st.session_state.extraction_strategy == "single-shot" else 1,
        help="Single-shot: Faster, one API call. Multi-pass: More accurate, validation step."
    )
    st.session_state.extraction_strategy = extraction_strategy

    confidence_threshold = st.slider(
        "Confidence Threshold",
        min_value=0.0,
        max_value=1.0,
        value=st.session_state.confidence_threshold,
        step=0.05,
        help="Minimum confidence to display results"
    )
    st.session_state.confidence_threshold = confidence_threshold

    st.divider()

    # About
    with st.expander("About"):
        st.markdown("""
        **Document Extraction Platform v1.0**

        Extract specific attributes from documents using AI models via OpenRouter.

        **Supported Formats:**
        - PDF (text and scanned)
        - DOCX
        - TXT

        **Features:**
        - Multiple AI model support
        - Custom attribute definition
        - Document highlighting
        - Export to JSON/CSV
        """)

# Main Content - Tabs
tab1, tab2 = st.tabs(["📤 Setup & Extract", "📊 Results"])

# Tab 1: Setup & Extract
with tab1:
    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("1. Upload Document")

        uploaded_file = st.file_uploader(
            "Choose a file",
            type=['pdf', 'docx', 'txt'],
            help="Maximum file size: 50MB"
        )

        if uploaded_file:
            # Show file info
            file_size = len(uploaded_file.getvalue())
            st.info(f"**{uploaded_file.name}** ({format_file_size(file_size)})")

            # Process document button
            if st.button("Process Document", type="primary"):
                processor = DocumentProcessor()

                # Validate file
                is_valid, message = processor.validate_file(uploaded_file.name, uploaded_file.getvalue())

                if not is_valid:
                    st.error(message)
                else:
                    with st.spinner("Processing document..."):
                        result = processor.process_document(uploaded_file.name, uploaded_file.getvalue())

                        if result['status'] == 'error':
                            st.error(f"Error: {result.get('error', 'Unknown error')}")
                        else:
                            st.session_state.processed_document = result
                            st.session_state.uploaded_file = uploaded_file.name
                            st.success("Document processed successfully!")

                            # Show document info
                            doc_info = processor.get_document_info(result)
                            cols = st.columns(len(doc_info))
                            for i, (key, value) in enumerate(doc_info.items()):
                                cols[i].metric(key, value)

                            if result.get('warning'):
                                st.warning(result['warning'])

            # Show processed document info
            if st.session_state.processed_document:
                st.success("✓ Document ready for extraction")

                # Preview document text
                with st.expander("Preview Document"):
                    preview_text = st.session_state.processed_document['text'][:1000]
                    st.text_area("Document Preview (first 1000 chars)", preview_text, height=200)

    with col2:
        st.subheader("2. Define Attributes")

        # Template selection
        template_option = st.selectbox(
            "Start from template (optional)",
            options=["None", "Invoice", "Resume"],
            help="Load pre-defined attributes for common documents"
        )

        if template_option != "None":
            if st.button(f"Load {template_option} Template"):
                template_name = template_option.lower()
                template_attrs = create_attribute_template(template_name)
                for attr in template_attrs:
                    add_attribute(attr)
                st.success(f"Loaded {len(template_attrs)} attributes from {template_option} template")
                st.rerun()

        # Add new attribute form
        with st.expander("➕ Add New Attribute", expanded=count_attributes() == 0):
            with st.form("add_attribute_form"):
                attr_name = st.text_input(
                    "Attribute Name*",
                    placeholder="e.g., invoice_number",
                    help="Lowercase, alphanumeric, and underscores only"
                )

                attr_description = st.text_area(
                    "Description*",
                    placeholder="Describe what to extract...",
                    help="Clear description helps AI understand what to look for",
                    height=100
                )

                attr_type = st.selectbox(
                    "Data Type",
                    options=["string", "number", "date", "boolean", "list"],
                    help="Expected data type of the attribute"
                )

                attr_examples = st.text_area(
                    "Examples (optional, one per line)",
                    placeholder="Example 1\nExample 2\nExample 3",
                    height=80
                )

                attr_neg_examples = st.text_area(
                    "Negative Examples (optional, one per line)",
                    placeholder="NOT this\nNOT that",
                    height=68
                )

                submit_button = st.form_submit_button("Add Attribute", type="primary")

                if submit_button:
                    # Parse examples
                    examples = parse_examples_input(attr_examples)
                    neg_examples = parse_examples_input(attr_neg_examples)

                    # Sanitize name
                    clean_name = sanitize_attribute_name(attr_name)

                    # Create attribute dict
                    new_attr = {
                        'name': clean_name,
                        'description': attr_description,
                        'data_type': attr_type,
                        'examples': examples,
                        'negative_examples': neg_examples
                    }

                    # Validate
                    is_valid, errors = validate_attribute_definition(new_attr)

                    if not is_valid:
                        for error in errors:
                            st.error(error)
                    else:
                        # Check for duplicates
                        all_attrs = st.session_state.attributes + [new_attr]
                        is_unique, duplicates = check_duplicate_attributes(all_attrs)

                        if not is_unique:
                            st.error(f"Attribute name '{clean_name}' already exists!")
                        else:
                            add_attribute(new_attr)
                            st.success(f"Added attribute: {clean_name}")
                            st.rerun()

        # Display defined attributes
        st.subheader(f"Defined Attributes ({count_attributes()})")

        if count_attributes() == 0:
            st.info("No attributes defined yet. Add at least one attribute to start extraction.")
        else:
            for idx, attr in enumerate(st.session_state.attributes):
                with st.container():
                    col_attr, col_delete = st.columns([5, 1])

                    with col_attr:
                        with st.expander(f"**{attr['name']}** ({attr['data_type']})"):
                            st.write(f"**Description:** {attr['description']}")
                            if attr.get('examples'):
                                st.write(f"**Examples:** {', '.join(attr['examples'][:3])}")
                            if attr.get('negative_examples'):
                                st.write(f"**Not:** {', '.join(attr['negative_examples'][:3])}")

                    with col_delete:
                        if st.button("🗑️", key=f"delete_{idx}", help="Delete attribute"):
                            delete_attribute(attr['name'])
                            clear_results()
                            st.rerun()

            # Clear all button
            if st.button("Clear All Attributes"):
                st.session_state.attributes = []
                clear_results()
                st.rerun()

    st.divider()

    # Extraction button
    st.subheader("3. Extract Attributes")

    col_extract, col_status = st.columns([1, 2])

    with col_extract:
        extract_button = st.button(
            "🚀 Extract Attributes",
            type="primary",
            disabled=not is_ready_for_extraction(),
            use_container_width=True
        )

    with col_status:
        if not st.session_state.api_key_valid:
            st.warning("⚠ Validate API key first")
        elif not st.session_state.processed_document:
            st.warning("⚠ Upload and process a document first")
        elif count_attributes() == 0:
            st.warning("⚠ Define at least one attribute")
        else:
            st.success("✓ Ready to extract")

    # Perform extraction
    if extract_button:
        with st.spinner("Extracting attributes..."):
            # Build prompt
            prompt = build_extraction_prompt(
                st.session_state.processed_document['text'],
                st.session_state.attributes,
                st.session_state.extraction_strategy
            )

            # Call API
            client = OpenRouterClient(st.session_state.api_key)
            result = client.extract_attributes(
                prompt,
                st.session_state.selected_model,
                temperature=0.1
            )

            if result['success']:
                st.session_state.extraction_results = result
                st.session_state.last_extraction_time = datetime.now()
                st.success("✓ Extraction completed successfully!")
                st.rerun()
            else:
                st.error(f"Extraction failed: {result.get('error', 'Unknown error')}")

                # Show raw response for debugging
                if result.get('raw_response'):
                    with st.expander("Debug: Raw Response"):
                        st.code(result['raw_response'])

# Tab 2: Results
with tab2:
    if not st.session_state.extraction_results:
        st.info("No extraction results yet. Go to the Setup & Extract tab to process a document.")
    else:
        results = st.session_state.extraction_results
        data = results.get('data', {})

        # Summary metrics
        st.subheader("Extraction Summary")
        summary = get_extraction_summary()

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Attributes", summary['total_attributes'])
        col2.metric("Extracted", summary['extracted_count'])
        col3.metric("High Confidence", summary['high_confidence'])
        col4.metric("Tokens Used", f"{summary['tokens_used']:,}")

        # Estimate cost
        if results.get('tokens_used'):
            cost = estimate_cost(
                st.session_state.selected_model,
                results['tokens_used']['prompt'],
                results['tokens_used']['completion']
            )
            st.caption(f"Estimated cost: {format_cost(cost)}")

        st.divider()

        # Results table and document viewer
        col_table, col_doc = st.columns([1, 1])

        with col_table:
            st.subheader("Extracted Attributes")

            # Convert to table format
            table_data = extraction_results_to_table(data)

            if table_data:
                # Create DataFrame
                df = pd.DataFrame(table_data)

                # Filter by confidence threshold
                df_filtered = df[df['Confidence_Raw'] >= st.session_state.confidence_threshold]

                if df_filtered.empty:
                    st.warning(f"No results above confidence threshold ({st.session_state.confidence_threshold})")
                else:
                    # Add color indicator column
                    def get_confidence_indicator(conf_raw, conf_str):
                        if conf_raw >= 0.8:
                            return "🟢 " + conf_str
                        elif conf_raw >= 0.6:
                            return "🟡 " + conf_str
                        else:
                            return "🔴 " + conf_str

                    # Display table without the Confidence_Raw column
                    display_df = df_filtered[['Attribute', 'Value', 'Confidence', 'Context']].copy()

                    # Add visual indicators to confidence using Confidence_Raw from df_filtered
                    for idx in display_df.index:
                        conf_raw = df_filtered.loc[idx, 'Confidence_Raw']
                        conf_str = display_df.loc[idx, 'Confidence']
                        display_df.loc[idx, 'Confidence'] = get_confidence_indicator(conf_raw, conf_str)

                    st.dataframe(
                        display_df,
                        hide_index=True,
                        use_container_width=True,
                        column_config={
                            "Attribute": st.column_config.TextColumn("Attribute", width="medium"),
                            "Value": st.column_config.TextColumn("Value", width="large"),
                            "Confidence": st.column_config.TextColumn("Confidence", width="small"),
                            "Context": st.column_config.TextColumn("Context", width="large"),
                        }
                    )

                    # Export options
                    st.subheader("Export Results")

                    col_json, col_csv = st.columns(2)

                    with col_json:
                        json_data = extraction_results_to_json(data)
                        st.download_button(
                            label="📥 Download JSON",
                            data=json_data,
                            file_name=create_download_filename("extraction_results", "json"),
                            mime="application/json",
                            use_container_width=True
                        )

                    with col_csv:
                        csv_data = extraction_results_to_csv(data)
                        st.download_button(
                            label="📥 Download CSV",
                            data=csv_data,
                            file_name=create_download_filename("extraction_results", "csv"),
                            mime="text/csv",
                            use_container_width=True
                        )
            else:
                st.info("No attributes were extracted from the document.")

        with col_doc:
            st.subheader("Document with Highlights")

            # Create highlighted document
            processor = DocumentProcessor()
            highlighter = DocumentHighlighter()

            html_content = processor.convert_to_html(st.session_state.processed_document)
            highlighted_html, color_legend = highlighter.highlight_document(html_content, data)

            # Create complete HTML document
            legend_html = highlighter.generate_legend_html(color_legend)
            full_html = highlighter.create_complete_html_document(
                highlighted_html,
                legend_html,
                f"Extracted: {st.session_state.uploaded_file}"
            )

            # Display in iframe
            components.html(full_html, height=600, scrolling=True)

        # Show raw response for debugging (optional)
        with st.expander("🔧 Debug Information"):
            st.json(results)

# Footer
st.divider()
col1, col2 = st.columns([3, 1])
with col1:
    st.caption("Document Attribute Extraction Platform v1.1 | Powered by OpenRouter")
with col2:
    st.caption("© 2025 [Jaroslav Koďousek](https://www.linkedin.com/in/jaroslav-kodousek/)")
