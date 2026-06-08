# Claude Token Optimizer

A small tool to reduce the cost of sending PDF content to Claude by converting documents into clean Markdown before upload.

## Why this exists

The main pain point this project solves is that PDFs are expensive to send directly into Claude as file uploads. When Claude processes a PDF attachment, the document is treated like visual content, and the token cost is estimated from the raw file size rather than the extracted text.

That means a modest PDF can easily cost tens of thousands of tokens when uploaded directly, even though the actual readable text is much smaller. This project extracts the text, removes empty lines, and returns clean Markdown so you can use far fewer tokens for the same content.

## Pain points

- PDF attachments in Claude are processed page-by-page and can cost 1,500–3,000 tokens per page.
- Raw PDF bytes may seem small in KB, but document upload cost is roughly estimated as `file size ÷ 4` tokens for vision/document mode.
- Copy-pasting raw PDF text manually still includes formatting noise, extra whitespace, and irrelevant text artifacts.
- Without cleaning, the text can waste tokens on blank lines, headers, footers, and bad layout.
- Users want a fast way to turn a PDF or document into Markdown without losing the text.

## What this tool does

- Accepts uploaded files: `.pdf`, `.docx`, `.pptx`, `.html`, `.txt`, `.md`
- Extracts text from PDFs using `pdfminer`
- Converts other supported documents into Markdown using `MarkItDown`
- Cleans the output by removing empty lines
- Returns: cleaned Markdown, estimated raw upload token count, actual cleaned token count

## Why the token numbers matter

The UI shows two token estimates:

- `PDF upload (est.)`: an estimated token cost for uploading the original PDF directly to Claude in vision/document mode.
- `With tool`: the actual token count for the cleaned Markdown output.

That means if your raw PDF is 119.9 KB, the upload estimate can be around `119,900 / 4 = 29,975` tokens. After conversion and cleanup, the Markdown may only cost a few hundred tokens, which is the real savings this tool is designed to expose.

## Current architecture

- `app.py`: Flask backend that receives file uploads, extracts text, counts tokens, and returns cleaned Markdown.
- `frontend/index.html`: simple browser UI for drag/drop upload, conversion, preview, copy, and download.
- `uploads/`: temporary upload folder for processing files.

## Usage

1. Create and activate a Python virtual environment:
   - Windows:
     - `python -m venv venv`
     - `venv\Scripts\activate`
   - macOS / Linux:
     - `python3 -m venv venv`
     - `source venv/bin/activate`
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Start the backend:
   - `python app.py`
4. Open `frontend/index.html` in a browser.
5. Upload or drag a supported file.
6. Click `Convert to Markdown`.
7. Copy or download the cleaned Markdown output.

## Future enhancements

This project is designed to be a starting point for a Claude extension or a standalone utility.

Potential next steps:

- Add support for scanned/image-only PDFs via OCR
- Improve Markdown cleaning rules for better layout preservation
- Add bulk conversion and batch export
- Add Claude integration to directly send the cleaned Markdown into a chat prompt
- Build a browser extension or desktop app for one-click Claude upload prep

## Notes

- The token estimate for PDF upload is intentionally approximate. It is meant to represent the common real-world case where a PDF is uploaded as a document to Claude.
- The cleaned Markdown token count is computed using `cl100k_base` and reflects the actual text you would send in a plain-text prompt.

## License

This repository is provided as-is for experimentation and future enhancement.
