#!/usr/bin/env python3
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


def create_test_pdf(output_path, num_pages=20):
    c = canvas.Canvas(output_path, pagesize=letter)
    width, height = letter
    
    for page_num in range(1, num_pages + 1):
        c.setFont("Helvetica-Bold", 48)
        c.drawCentredString(width / 2, height / 2 + 50, f"Page {page_num}")
        
        c.setFont("Helvetica", 24)
        c.drawCentredString(width / 2, height / 2, f"Test PDF Document")
        c.drawCentredString(width / 2, height / 2 - 40, f"Content for page {page_num}")
        
        c.setFont("Helvetica", 12)
        c.drawCentredString(width / 2, 100, f"This is page {page_num} of {num_pages}")
        c.drawCentredString(width / 2, 80, "Generated for PDF Tool Testing")
        
        c.showPage()
    
    c.save()
    print(f"Successfully created {num_pages}-page PDF: {output_path}")


if __name__ == '__main__':
    create_test_pdf('test_document.pdf', 20)
