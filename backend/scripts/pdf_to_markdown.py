import argparse

from pathlib import Path
from marker.converters.pdf import PdfConverter
from marker.models import create_model_dict
from marker.output import text_from_rendered
from marker.config.parser import ConfigParser


def convert_markdown(pdf_path: Path, markdown_path: Path):
    markdown_path.mkdir(parents=True, exist_ok=True)
    pdf_paths = list(pdf_path.glob("*.pdf"))
    options = ConfigParser({
        "output_format": "markdown",
        "mode": "balanced", 
        "force_ocr": True,
        "disable_image_extraction": True,
        "redo_inline_math": True,
        "use_llm": True,
        "llm_service": "marker.services.ollama.OllamaService",
        "ollama_base_url": "http://localhost:11434",
        "ollama_model": "qwen2.5vl:7b",
        "timeout": 180,
        "max_concurrency": 1,
        "max_tokens": 8192
    })
    converter = PdfConverter(
        config=options.generate_config_dict(),
        artifact_dict=create_model_dict(),
        processor_list=options.get_processors(),
        renderer=options.get_renderer(),
        llm_service=options.get_llm_service()
    )

    for pdf_path in pdf_paths:
        markdown_file_path = markdown_path / f"{pdf_path.stem}.md"
        conversion_result = converter(str(pdf_path))
        markdown_text, _, images = text_from_rendered(conversion_result)
        markdown_file_path.write_text(markdown_text, encoding="utf-8")

        image_items = images.items() if images else []
        if (len(image_items) > 0):
            image_path = markdown_path / f"{pdf_path.stem}_images"
            image_path.mkdir(parents=True, exist_ok=True)
            for image_name, image_object in image_items:
                image_object.save(image_path / image_name)

        print(f"Converted {pdf_path} to {markdown_file_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Convert PDF files to Markdown format."
    )

    parser.add_argument(
        "--pdfs-path",
        type=Path,
        default=Path("data\\processed\\textbook\\pdf"),
        help="Path to the directory containing PDF files to convert."
    )
    parser.add_argument(
        "--markdowns-path",
        type=Path,
        default=Path("data\\processed\\textbook\\markdown"),
        help="Path to the directory where Markdown files will be saved."
    )

    args = parser.parse_args()
    convert_markdown(args.pdfs_path, args.markdowns_path)