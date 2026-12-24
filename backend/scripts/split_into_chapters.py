import argparse
import re
from pathlib import Path
from pypdf import PdfReader, PdfWriter


def get_valid_filename(filename: str) -> str:
    # Remove invalid characters for filenames
    filename = re.sub(r'[\\/:*?"<>|]+', '', filename)
    return re.sub(r'\s+', '_', filename)

def get_chapters(reader: PdfReader) -> list[tuple[str, int]]:
    chapters = []
    for bookmark in reader.outline:
        if not isinstance(bookmark, list):
            page_number = reader.get_destination_page_number(bookmark)
            chapter = (bookmark.title.strip(), page_number)
            chapters.append(chapter)
    return chapters

def save_pdf_chapters(pdf_path: Path, chapters_path: Path):
    reader = PdfReader(pdf_path)
    chapters = get_chapters(reader)
    chapters_path.mkdir(parents=True, exist_ok=True)
    for index, (chapter_title, start_page_number) in enumerate(chapters):
        end_page_number = chapters[index + 1][1] if index + 1 < len(chapters) else len(reader.pages)
        writer = PdfWriter()

        for page_number in range(start_page_number, end_page_number):
            writer.add_page(reader.pages[page_number])
        chapter_file_path = chapters_path / f"{index + 1:02d}_{get_valid_filename(chapter_title)}.pdf"
        with open(chapter_file_path, "wb") as file_stream:
            writer.write(file_stream)

parser = argparse.ArgumentParser(
    description="Split a PDF into into PDF files based on bookmark chapters."
)
parser.add_argument(
    "--pdf-path", 
    type=Path,
    default=Path("data\\raw\\textbook\\Mathematics Textbook Grade 11.pdf"),
    help="Path to the PDF file."
)
parser.add_argument(
    "--chapters-path", 
    type=Path,
    default=Path("data\\processed\\textbook\\pdf"),
    help="Directory to save the split PDF chapter files."
)
args = parser.parse_args()
save_pdf_chapters(args.pdf_path, args.chapters_path)
