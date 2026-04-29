#!/usr/bin/env python3
import argparse
import os
import sys
from PyPDF2 import PdfReader, PdfWriter


def parse_page_range(page_range_str, total_pages):
    pages = set()
    ranges = page_range_str.split(',')
    for r in ranges:
        r = r.strip()
        if '-' in r:
            start, end = r.split('-')
            start = int(start.strip())
            end = int(end.strip())
            if start < 1 or end > total_pages or start > end:
                raise ValueError(f"Invalid page range: {r}")
            for page in range(start, end + 1):
                pages.add(page)
        else:
            page = int(r.strip())
            if page < 1 or page > total_pages:
                raise ValueError(f"Invalid page number: {page}")
            pages.add(page)
    return sorted(pages)


def extract_pages(input_path, output_path, page_range_str):
    reader = PdfReader(input_path)
    total_pages = len(reader.pages)
    pages = parse_page_range(page_range_str, total_pages)
    
    writer = PdfWriter()
    for page_num in pages:
        writer.add_page(reader.pages[page_num - 1])
    
    with open(output_path, 'wb') as output_file:
        writer.write(output_file)
    
    print(f"Successfully extracted pages {page_range_str} to {output_path}")
    print(f"Total pages in output: {len(pages)}")


def split_pdf(input_path, output_dir):
    reader = PdfReader(input_path)
    total_pages = len(reader.pages)
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    base_name = os.path.splitext(os.path.basename(input_path))[0]
    
    for i in range(total_pages):
        writer = PdfWriter()
        writer.add_page(reader.pages[i])
        
        output_path = os.path.join(output_dir, f"{base_name}_page_{i+1:03d}.pdf")
        with open(output_path, 'wb') as output_file:
            writer.write(output_file)
        
        print(f"Created: {output_path}")
    
    print(f"\nSuccessfully split PDF into {total_pages} files in {output_dir}")


def main():
    parser = argparse.ArgumentParser(
        description='PDF Tool - Extract pages or split PDF files'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    extract_parser = subparsers.add_parser('extract', help='Extract specific pages from PDF')
    extract_parser.add_argument('input', help='Input PDF file path')
    extract_parser.add_argument('output', help='Output PDF file path')
    extract_parser.add_argument('pages', help='Page range to extract (e.g., 1-5,8,10-12)')
    
    split_parser = subparsers.add_parser('split', help='Split PDF into individual pages')
    split_parser.add_argument('input', help='Input PDF file path')
    split_parser.add_argument('output_dir', help='Output directory for split pages')
    
    args = parser.parse_args()
    
    if args.command == 'extract':
        if not os.path.exists(args.input):
            print(f"Error: Input file '{args.input}' does not exist.")
            sys.exit(1)
        extract_pages(args.input, args.output, args.pages)
    
    elif args.command == 'split':
        if not os.path.exists(args.input):
            print(f"Error: Input file '{args.input}' does not exist.")
            sys.exit(1)
        split_pdf(args.input, args.output_dir)
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
