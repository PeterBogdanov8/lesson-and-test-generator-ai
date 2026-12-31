import argparse
import pymupdf
import base64
import requests
import re

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
PROMPT_DIR = ROOT_DIR / "backend" / "prompts" / "preprocessing" / "pdf_to_markdown.md"
OLLAMA_URL = "http://localhost:11434/api/chat"
LLM_MODEL = "qwen2.5vl:7b"

def santise_markdown(markdown: str) -> str:
    markdown = re.sub(r"^```(?:markdown)?\s*\n", "", markdown.strip())
    markdown = re.sub(r"\n?```\s*(?:This markdown.*)?$", "", markdown, flags=re.DOTALL)
    markdown = re.sub(r"\n```\s*$", "", markdown.strip())
    markdown = markdown.replace(r"\[", "$$").replace(r"\]", "$$")
    markdown = markdown.replace(r"\(", "$").replace(r"\)", "$")
    return markdown.strip()

def convert_markdown(pdf_path: Path, markdown_path: Path, prompt: str) -> str:
    chapter = pymupdf.open(pdf_path)
    markdown_pages = []

    for page_number, page in enumerate(chapter, start=1):
        pix_map = page.get_pixmap(dpi=200)
        image_bytes = pix_map.tobytes("png")
        image_base64 = base64.b64encode(image_bytes).decode("utf-8")

        payload = {
            "model": LLM_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                    "images": [image_base64]
                }
            ],
            "stream": False,
            "options": {
                "num_ctx": 4096,
                "temperature": 0.0,
                "repetition_penalty": 1.5,
            }
        }

        response = requests.post(OLLAMA_URL, json=payload, timeout=300)
        response.raise_for_status()
        markdown_page = response.json()["message"]["content"]
        markdown_page = santise_markdown(markdown_page)

        if "[FIGURE:" in markdown_page:
            filename = f"{pdf_path.stem}_p{page_number}.png"
            figure_path = markdown_path / "figures" / filename
            figure_path.write_bytes(image_bytes)
            markdown_page += f"\n\n![Page {page_number} Figure](figures/{filename})"

        markdown_pages.append(markdown_page)
        print(f"Processed page {page_number}/{len(chapter)} of {pdf_path.name}")
    return "\n\n".join(markdown_pages)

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
    parser.add_argument(
        "--chapters",
        nargs="+",
        default=None,
        help="List of chapter names/keywords to convert (e.g., --chapters CH_1 CH_8). Default to all chapters will being converted."
    )
    args = parser.parse_args()

    prompt = PROMPT_DIR.read_text(encoding="utf-8").strip()
    pdfs = list(args.pdfs_path.glob("*.pdf"))
    if args.chapters:
        pdfs = [
            pdf for pdf in pdfs 
            if any(chapter.lower() in pdf.name.lower() for chapter in args.chapters)
        ]
    for index, pdf_path in enumerate(pdfs, start=1):
        chapter_path = args.markdowns_path / f"{pdf_path.stem}.md"
        chapter_content = convert_markdown(pdf_path, args.markdowns_path, prompt)
        chapter_path.write_text(chapter_content, encoding="utf-8")
        print(f"Converted {index}/{len(pdfs)}: {pdf_path.name} to {chapter_path.name}")
    print("All PDF files have been converted to Markdown format.")