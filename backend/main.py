
from pathlib import Path
from natsort import natsorted

def select_chapter(chapters_folder: Path) -> Path:
    chapters = natsorted(chapters_folder.glob("*.md"), key=lambda path: path.name)
    print("Selected one of the following chapters options:")
    for index, chapter in enumerate(chapters, start=1):
        print(f"{index}. {chapter.stem}")
    chosen_chapter = input("Enter the selected option: ")
    while True:
        if chosen_chapter.isdigit() and 1 <= int(chosen_chapter) <= len(chapters):
            chosen_chapter_path = chapters[int(chosen_chapter) - 1]
            return chosen_chapter_path
        else:
            chosen_chapter = input(f"Invalid selection. Please enter a valid option number between 1 and {len(chapters)}: ")

if __name__ == "__main__":
    CHAPTERS_FOLDER = Path("data/processed/textbook/markdown")
    chosen_chapter_path = select_chapter(CHAPTERS_FOLDER)
    print(f"You selected: {chosen_chapter_path.stem}")
