"""Extract the canonical field PNGs from main.pptx for the Beamer build."""

from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

PPTX_DIR = Path(__file__).resolve().parent
PRESENTATION = "http://schemas.openxmlformats.org/presentationml/2006/main"
DRAWING = "http://schemas.openxmlformats.org/drawingml/2006/main"
RELATIONSHIP = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def main() -> None:
    output = PPTX_DIR / "build"
    output.mkdir(exist_ok=True)
    with ZipFile(PPTX_DIR.parent / "main.pptx") as deck:
        slides = ElementTree.fromstring(deck.read("ppt/presentation.xml"))
        slide_ids = slides.findall(f"./{{{PRESENTATION}}}sldIdLst/{{{PRESENTATION}}}sldId")
        presentation_rels = ElementTree.fromstring(deck.read("ppt/_rels/presentation.xml.rels"))
        slide_paths = {rel.attrib["Id"]: rel.attrib["Target"] for rel in presentation_rels}
        for number, slide_id in enumerate(slide_ids, start=1):
            path = Path(slide_paths[slide_id.attrib[f"{{{RELATIONSHIP}}}id"]])
            slide = ElementTree.fromstring(deck.read(f"ppt/{path}"))
            # Deck.slide inserts the field as the first picture on every slide.
            image = slide.find(f".//{{{PRESENTATION}}}pic//{{{DRAWING}}}blip")
            if image is None:
                raise ValueError(f"Slide {number} has no background picture")
            rel_id = image.attrib[f"{{{RELATIONSHIP}}}embed"]
            relationships = ElementTree.fromstring(deck.read(f"ppt/{path.parent}/_rels/{path.name}.rels"))
            target = next(rel.attrib["Target"] for rel in relationships if rel.attrib["Id"] == rel_id)
            (output / f"bg{number:02d}.png").write_bytes(deck.read(f"ppt/{target.removeprefix('../')}"))


if __name__ == "__main__":
    main()
