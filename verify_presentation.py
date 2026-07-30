import pptx
from pptx import Presentation

def main():
    prs = Presentation("KrishiMitra_AI_Presentation.pptx")
    print(f"==================================================")
    print(f"VERIFYING GENERATED PRESENTATION: {len(prs.slides)} SLIDES FOUND")
    print(f"==================================================")

    assert len(prs.slides) == 9, f"Expected 9 slides, got {len(prs.slides)}"

    for i, slide in enumerate(prs.slides):
        print(f"\nSlide {i+1} Verification:")

        # Count shapes
        shapes_count = len(slide.shapes)
        print(f"  Total shapes: {shapes_count}")
        assert shapes_count > 0, f"Slide {i+1} has no shapes!"

        # Check text content
        text_runs = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                for paragraph in shape.text_frame.paragraphs:
                    if paragraph.text.strip():
                        text_runs.append(paragraph.text.strip())

        print(f"  Text snippets: {text_runs[:3]} ... (total {len(text_runs)} paragraphs with text)")
        assert len(text_runs) > 0, f"Slide {i+1} has no text content!"

    print(f"\n==================================================")
    print(f"VERIFICATION SUCCESSFUL: PPTX IS STRUCTURALLY VALID")
    print(f"==================================================")

if __name__ == "__main__":
    main()
