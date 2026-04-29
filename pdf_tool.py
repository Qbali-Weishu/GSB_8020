#!/usr/bin/env python3
import argparse
import os
import sys
import shutil
import re
from PyPDF2 import PdfReader, PdfWriter, errors


def clean_page_range_str(page_range_str):
    cleaned = re.sub(r'[^\d\-\,\;\s]', '', page_range_str)
    cleaned = cleaned.replace(';', ',')
    return cleaned


def parse_page_range(page_range_str, total_pages):
    original_has_content = bool(page_range_str.strip())
    
    cleaned_str = clean_page_range_str(page_range_str)
    pages = []
    seen = set()
    
    ranges = cleaned_str.split(',')
    for r in ranges:
        r = r.strip()
        if not r:
            continue
            
        if '-' in r:
            parts = r.split('-')
            if len(parts) != 2:
                raise ValueError(f"Invalid page range format: {r}")
            
            try:
                start = int(parts[0].strip())
                end = int(parts[1].strip())
            except ValueError:
                raise ValueError(f"Invalid page number in range: {r}")
            
            if start < 1 or end > total_pages:
                raise ValueError(f"Page range {r} is out of bounds. Valid range: 1-{total_pages}")
            if start > end:
                raise ValueError(f"Invalid page range: {r} (start must be <= end)")
            
            for page in range(start, end + 1):
                if page not in seen:
                    pages.append(page)
                    seen.add(page)
        else:
            try:
                page = int(r.strip())
            except ValueError:
                raise ValueError(f"Invalid page number: {r}")
            
            if page < 1 or page > total_pages:
                raise ValueError(f"Page number {page} is out of bounds. Valid range: 1-{total_pages}")
            
            if page not in seen:
                pages.append(page)
                seen.add(page)
    
    if not pages and original_has_content:
        raise ValueError(f"Invalid page range format: '{page_range_str}'. Please use format like '1-5,8,10-12'")
    
    return pages


def confirm_overwrite(file_path):
    if os.path.exists(file_path):
        while True:
            response = input(f"File '{file_path}' already exists. Overwrite? (y/n): ").strip().lower()
            if response in ['y', 'yes']:
                return True
            elif response in ['n', 'no']:
                return False
            else:
                print("Please enter 'y' or 'n'.")
    return True


def prepare_output_directory(output_dir, mode='ask'):
    if os.path.exists(output_dir):
        files = os.listdir(output_dir)
        if files:
            if mode == 'ask':
                while True:
                    print(f"\nDirectory '{output_dir}' exists and contains {len(files)} files.")
                    print("What would you like to do?")
                    print("1. Clear existing files and continue")
                    print("2. Create a new subdirectory")
                    print("3. Cancel operation")
                    response = input("Enter your choice (1/2/3): ").strip()
                    
                    if response == '1':
                        for file_name in files:
                            file_path = os.path.join(output_dir, file_name)
                            try:
                                if os.path.isfile(file_path):
                                    os.remove(file_path)
                                elif os.path.isdir(file_path):
                                    shutil.rmtree(file_path)
                            except Exception as e:
                                print(f"Warning: Could not remove '{file_path}': {e}")
                        return output_dir
                    elif response == '2':
                        base_dir = output_dir.rstrip('/')
                        counter = 1
                        while True:
                            new_dir = f"{base_dir}_{counter:03d}"
                            if not os.path.exists(new_dir):
                                os.makedirs(new_dir)
                                print(f"Created new directory: {new_dir}")
                                return new_dir
                            counter += 1
                    elif response == '3':
                        print("Operation cancelled.")
                        sys.exit(0)
                    else:
                        print("Invalid choice. Please enter 1, 2, or 3.")
            elif mode == 'clear':
                for file_name in files:
                    file_path = os.path.join(output_dir, file_name)
                    try:
                        if os.path.isfile(file_path):
                            os.remove(file_path)
                        elif os.path.isdir(file_path):
                            shutil.rmtree(file_path)
                    except Exception as e:
                        print(f"Warning: Could not remove '{file_path}': {e}")
                return output_dir
            elif mode == 'new':
                base_dir = output_dir.rstrip('/')
                counter = 1
                while True:
                    new_dir = f"{base_dir}_{counter:03d}"
                    if not os.path.exists(new_dir):
                        os.makedirs(new_dir)
                        print(f"Created new directory: {new_dir}")
                        return new_dir
                    counter += 1
    else:
        os.makedirs(output_dir)
        return output_dir


def show_progress(current, total, description="Processing"):
    percent = (current / total) * 100
    bar_length = 40
    filled = int(bar_length * current / total)
    bar = '=' * filled + '-' * (bar_length - filled)
    print(f'\r{description}: [{bar}] {percent:.1f}% ({current}/{total})', end='', flush=True)
    if current == total:
        print()


def extract_text_from_page(page):
    try:
        text = page.extract_text()
        if text and text.strip():
            return text, None
    except Exception as e:
        pass
    
    try:
        if '/Annots' in page:
            annots = page['/Annots']
            text_parts = []
            for annot in annots:
                try:
                    annot_obj = annot.get_object()
                    if '/Contents' in annot_obj:
                        text_parts.append(str(annot_obj['/Contents']))
                except:
                    pass
            if text_parts:
                return ' '.join(text_parts), "Using annotation text (primary extraction failed)"
    except Exception as e:
        pass
    
    return None, "Text extraction failed - page may be image-based or protected"


def extract_pages(input_path, output_path, page_range_str, verify=True):
    try:
        if not os.path.exists(input_path):
            print(f"Error: Input file '{input_path}' does not exist.")
            return False
        
        if not confirm_overwrite(output_path):
            print("Operation cancelled by user.")
            return False
        
        print(f"Reading PDF: {input_path}")
        try:
            reader = PdfReader(input_path)
        except errors.PdfReadError as e:
            print(f"Error: Failed to read PDF file. The file may be corrupted or password protected.")
            print(f"Details: {e}")
            return False
        except Exception as e:
            print(f"Error: Unexpected error while reading PDF: {e}")
            return False
        
        total_pages = len(reader.pages)
        print(f"Total pages in PDF: {total_pages}")
        
        try:
            pages = parse_page_range(page_range_str, total_pages)
        except ValueError as e:
            print(f"Error: Invalid page range - {e}")
            return False
        
        if not pages:
            print("Error: No valid pages specified.")
            return False
        
        print(f"Pages to extract (in order): {pages}")
        print(f"Number of pages to extract: {len(pages)}")
        
        writer = PdfWriter()
        extracted_pages_info = []
        
        print("\nExtracting pages...")
        for idx, page_num in enumerate(pages, 1):
            show_progress(idx, len(pages), "Extracting")
            
            try:
                page = reader.pages[page_num - 1]
                writer.add_page(page)
                
                if verify:
                    text, warning = extract_text_from_page(page)
                    if warning:
                        print(f"\nWarning: Page {page_num} - {warning}")
                    
                    page_info = {
                        'page_num': page_num,
                        'text': text
                    }
                    extracted_pages_info.append(page_info)
                    
            except Exception as e:
                print(f"\nError: Failed to extract page {page_num}: {e}")
                return False
        
        print("\nWriting output PDF...")
        try:
            with open(output_path, 'wb') as output_file:
                writer.write(output_file)
        except PermissionError:
            print(f"Error: Permission denied. Cannot write to '{output_path}'.")
            return False
        except Exception as e:
            print(f"Error: Failed to write output file: {e}")
            return False
        
        print(f"\n✓ Successfully extracted {len(pages)} pages to: {output_path}")
        print(f"  Extracted pages (in order): {pages}")
        
        if verify and extracted_pages_info:
            print("\nVerifying extracted pages...")
            all_correct = True
            for info in extracted_pages_info:
                page_num = info['page_num']
                text = info['text']
                
                if text:
                    if f"Page {page_num}" in text or f"page {page_num}" in text:
                        print(f"  ✓ Page {page_num}: Content verified")
                    else:
                        print(f"  ? Page {page_num}: Could not verify page number in content")
                        print(f"    Content preview: {text[:100] if len(text) > 100 else text}")
                else:
                    print(f"  ⚠ Page {page_num}: No text content found (may be image-based)")
        
        return True
        
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        return False
    except Exception as e:
        print(f"\nError: Unexpected error occurred: {e}")
        import traceback
        traceback.print_exc()
        return False


def split_pdf(input_path, output_dir, dir_mode='ask'):
    try:
        if not os.path.exists(input_path):
            print(f"Error: Input file '{input_path}' does not exist.")
            return False
        
        output_dir = prepare_output_directory(output_dir, mode=dir_mode)
        if not output_dir:
            return False
        
        print(f"Reading PDF: {input_path}")
        try:
            reader = PdfReader(input_path)
        except errors.PdfReadError as e:
            print(f"Error: Failed to read PDF file. The file may be corrupted or password protected.")
            print(f"Details: {e}")
            return False
        except Exception as e:
            print(f"Error: Unexpected error while reading PDF: {e}")
            return False
        
        total_pages = len(reader.pages)
        print(f"Total pages in PDF: {total_pages}")
        
        base_name = os.path.splitext(os.path.basename(input_path))[0]
        
        print("\nSplitting PDF...")
        for i in range(total_pages):
            show_progress(i + 1, total_pages, "Splitting")
            
            try:
                writer = PdfWriter()
                writer.add_page(reader.pages[i])
                
                output_path = os.path.join(output_dir, f"{base_name}_page_{i+1:03d}.pdf")
                
                with open(output_path, 'wb') as output_file:
                    writer.write(output_file)
                    
            except Exception as e:
                print(f"\nError: Failed to process page {i + 1}: {e}")
                return False
        
        print(f"\n✓ Successfully split PDF into {total_pages} files")
        print(f"  Output directory: {output_dir}")
        
        return True
        
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        return False
    except Exception as e:
        print(f"\nError: Unexpected error occurred: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    parser = argparse.ArgumentParser(
        description='PDF Tool - Extract pages or split PDF files with enhanced features'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    extract_parser = subparsers.add_parser('extract', help='Extract specific pages from PDF')
    extract_parser.add_argument('input', help='Input PDF file path')
    extract_parser.add_argument('output', help='Output PDF file path')
    extract_parser.add_argument('pages', help='Page range to extract (e.g., "1-5, 8, 10-12")')
    extract_parser.add_argument('--no-verify', action='store_true', help='Skip content verification')
    extract_parser.add_argument('--force', action='store_true', help='Force overwrite without asking')
    
    split_parser = subparsers.add_parser('split', help='Split PDF into individual pages')
    split_parser.add_argument('input', help='Input PDF file path')
    split_parser.add_argument('output_dir', help='Output directory for split pages')
    split_parser.add_argument('--dir-mode', choices=['ask', 'clear', 'new'], default='ask',
                              help='How to handle existing directory: ask (default), clear, or new')
    
    args = parser.parse_args()
    
    if args.command == 'extract':
        success = extract_pages(
            args.input, 
            args.output, 
            args.pages, 
            verify=not args.no_verify
        )
        sys.exit(0 if success else 1)
    
    elif args.command == 'split':
        success = split_pdf(args.input, args.output_dir, dir_mode=args.dir_mode)
        sys.exit(0 if success else 1)
    
    else:
        parser.print_help()
        sys.exit(0)


if __name__ == '__main__':
    main()
