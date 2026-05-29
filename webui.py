import gradio as gr
import os
from main import main

def run_extraction(keywords_str, scan_file_name, outlet_check, outlet_file_obj):
    # Parse keywords
    keywords = [k.strip() for k in keywords_str.split(',') if k.strip()]
    if not keywords:
        return "Error: Please provide at least one keyword.", None

    if not scan_file_name:
        return "Error: Please provide a scan file name.", None

    outlet_file_path = None
    if outlet_check:
        if not outlet_file_obj:
            return "Error: Outlet check is enabled but no outlet file was provided.", None
        outlet_file_path = outlet_file_obj

    try:
        output_path = main(
            search_keywords=keywords,
            scan_file=scan_file_name,
            outlet_check=outlet_check,
            outlet_file=outlet_file_path
        )
        return f"Success! File saved to {output_path}", output_path
    except Exception as e:
        return f"An error occurred: {str(e)}", None

with gr.Blocks(title="Google Maps Place Extractor") as demo:
    gr.Markdown("# Google Maps Place Extractor WebUI")
    gr.Markdown("Extract places from Google Maps using your custom keywords and scan areas.")

    with gr.Row():
        with gr.Column():
            keywords_input = gr.Textbox(
                label="Search Keywords",
                placeholder="e.g. Restaurant Food and Drink, Hotel or Guesthouse",
                info="Comma-separated list of keywords"
            )
            scan_file_input = gr.Textbox(
                label="Scan File Name",
                placeholder="e.g. scan_area_HORECA-KOH_RONG_AREA",
                info="The name of the CSV file in data/scan_area/ (without .csv)"
            )
            outlet_check_input = gr.Checkbox(label="Enable Outlet Check")
            outlet_file_input = gr.File(label="Outlet Data File (Excel)", file_types=[".xlsx", ".xls"])

            submit_btn = gr.Button("Run Extraction")

        with gr.Column():
            status_output = gr.Textbox(label="Status")
            file_output = gr.File(label="Download Output")

    submit_btn.click(
        fn=run_extraction,
        inputs=[keywords_input, scan_file_input, outlet_check_input, outlet_file_input],
        outputs=[status_output, file_output]
    )

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
