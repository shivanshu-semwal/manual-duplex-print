import argparse
import os
from pypdf import PdfReader, PdfWriter

def create_duplex_files(input_path):
    reader = PdfReader(input_path)
    odd_writer = PdfWriter()
    even_writer = PdfWriter()

    pages = list(reader.pages)
    num_pages = len(pages)

    # Add blank page if odd so the last sheet has a back
    if num_pages % 2 != 0:
        print("Note: Odd page count. Adding blank page to the end of the 'Even' set.")
        # We don't append to 'pages' yet, we'll handle it in the loop logic
    
    # 1. Prepare EVEN pages [2, 4, 6...] 
    # Because your printer prints LAST to FIRST, we provide them in 
    # normal order so the printer outputs them as [...6, 4, 2]
    # This ensures Page 2 is on TOP of the stack.
    for i in range(1, num_pages, 2):
        page = pages[i]
        page.rotate(180) # Flip for the back side
        even_writer.add_page(page)
    
    # If the total count was odd, the last even page is a blank
    if num_pages % 2 != 0:
        last_page = pages[-1]
        even_writer.add_blank_page(
            width=last_page.mediabox.width, 
            height=last_page.mediabox.height
        )

    # 2. Prepare ODD pages [1, 3, 5...]
    # Printer will output them as [...5, 3, 1], putting Page 1 on top.
    for i in range(0, num_pages, 2):
        odd_writer.add_page(pages[i])

    # Generate Output Filenames
    base_name = os.path.splitext(input_path)[0]
    even_out = f"{base_name}_evens.pdf"
    odd_out = f"{base_name}_odds.pdf"

    with open(even_out, "wb") as f:
        even_writer.write(f)
    with open(odd_out, "wb") as f:
        odd_writer.write(f)

    print(f"Created: {even_out} (Print this FIRST)")
    print(f"Created: {odd_out} (Print this SECOND)")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Split PDF for 'Last-to-First' printers.")
    parser.add_argument("input", help="Path to the source PDF")
    args = parser.parse_args()
    
    if os.path.exists(args.input):
        create_duplex_files(args.input)
    else:
        print(f"Error: File '{args.input}' not found.")