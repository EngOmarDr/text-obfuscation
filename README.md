# Text & Document Obfuscation

A full-stack **Named Entity Recognition (NER)** and **Document Anonymization** application built with **FastAPI**, **React**, **PyTorch**, **Transformers**, and **GLiNER**. It automatically detects sensitive entities (names, organizations, locations, dates, and custom zero-shot categories) in raw text and documents (`.docx`, `.pdf`, `.txt`) and replaces them while preserving original document formatting and layout.

> **Academic Context:** This project was developed as a **Master's coursework assignment** for the **Smart Applications (تطبيقات ذكية)** course at **Damascus University (جامعة دمشق)** — supervised by **Dr. Wessam Al-Nabki**.

### Assignment & Documentation PDFs

- **[Assignment_Specification.pdf](./Assignment_Specification.pdf)** — Original assignment requirements and evaluation criteria.
- **[Project_Report.pdf](./Project_Report.pdf)** — Project technical report (architecture, model comparison, challenges, and examples).

---

## Key Features

- **Multi-Model NER Engine**
  - **`dslim/bert-base-NER`** (`bert`): Pre-trained English token-classification model (`PER`, `ORG`, `LOC`, `MISC`).
  - **`OmarMaqousi/ner-arabic-model`** (`arabic`): Fine-tuned Arabic NER model (`PER`, `ORG`, `LOC`).
  - **`urchade/gliner_multi-v2.1`** (`gliner`): Multilingual zero-shot NER supporting arbitrary user-defined labels on the fly.
- **Long-Document Chunking**
  - Sliding-window word-boundary chunker (`app/helpers/text_chunker.py`) with overlap deduplication so documents exceeding the 512-token Transformer limit are processed end-to-end without truncation.
- **Four Replacement Styles**
  - **Asterisks**: `*****`
  - **Redacted Tag**: `[REDACTED]`
  - **Entity Tag**: `[PER]`, `[ORG]`, `[LOC]`
  - **Smart Synthetic Data (`Faker`)**: Context-aware bilingual replacements (English & Arabic) for names, companies, major cities, months, days, years, emails, phone numbers, and currencies.
- **Format-Preserving Document Reconstruction**
  - **Word (`.docx`)**: Run-level replacement across body paragraphs, tables, headers, and footers, preserving bold, italic, font size, and styles.
  - **PDF (`.pdf`)**: PyMuPDF redaction with original font/color/baseline matching, overlap prevention, and Unicode TTF font support for Arabic text.
  - **Plain Text (`.txt`)**: Multi-encoding extraction (`utf-8-sig`, `cp1256`, `latin-1`) and UTF-8 export.
- **Interactive Web UI**
  - Built with React 19, Vite, and Tailwind CSS v4, served directly by FastAPI with side-by-side comparison, highlighted replacements, and a detailed entity-mapping table.

---

## Project Structure

```text
obfuscation/
├── app/
│   ├── api/
│   │   ├── router.py                  # Master /api router
│   │   └── endpoints/
│   │       ├── meta.py                # GET /api/meta
│   │       └── obfuscate.py           # POST /api/obfuscate/text, /file & GET /api/download/{file_id}
│   ├── helpers/
│   │   ├── extractors/
│   │   │   ├── docx_extractor.py      # .docx extraction & run-level reconstruction
│   │   │   ├── file_extractor.py      # Unified file extractor/reconstructor dispatcher
│   │   │   ├── pdf_extractor.py       # .pdf extraction & PyMuPDF redaction
│   │   │   └── txt_extractor.py       # .txt multi-encoding extraction & export
│   │   ├── fake_generator.py          # Context-aware bilingual Faker engine
│   │   ├── obfuscate_text.py          # Core entity filtering & replacement logic
│   │   └── text_chunker.py            # Word-safe sliding-window chunking & deduplication
│   ├── models/
│   │   └── entity.py                  # Entity dataclass
│   ├── ner_models/
│   │   ├── arabic_ner.py              # OmarMaqousi/ner-arabic-model wrapper
│   │   ├── bert_base_ner.py           # dslim/bert-base-NER wrapper
│   │   └── gliner_multi.py            # urchade/gliner_multi-v2.1 wrapper
│   └── services/
│       ├── ner_service.py             # Cached model loaders, warmup & chunked inference
│       └── storage_service.py         # Temporary storage management
├── benchmark/
│   ├── datasets/
│   │   └── nuner_100_sample.json      # English NER evaluation sample
│   ├── metrics.py                     # Precision, Recall, F1 & label normalization
│   ├── run_benchmark.py               # Model evaluation script
│   └── benchmark_report.md            # Benchmark report
├── frontend/
│   ├── src/
│   │   ├── App.jsx                    # Main React application
│   │   └── index.css                  # Tailwind CSS styles
│   ├── dist/                          # Production build served by FastAPI
│   └── package.json
├── .env.example                       # Environment variable template
├── Assignment_Specification.pdf       # Course assignment specification (Damascus University)
├── Project_Report.pdf                 # Final project report
├── main.py                            # FastAPI entrypoint
└── requirements.txt                   # Pinned Python dependencies
```

---

## Setup & Installation

### Prerequisites

- Python 3.10+ (Python 3.12 recommended)
- Node.js 18+ (only required if modifying the frontend)

### 1. Clone & Create Virtual Environment

```bash
git clone <your-repo-url>
cd obfuscation
python -m venv .venv
```

Activate the virtual environment:

- **Windows (PowerShell):**
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
- **Linux / macOS:**
  ```bash
  source .venv/bin/activate
  ```

### 2. Install Backend Dependencies

```bash
pip install -r requirements.txt
```

### 3. Build Frontend (if editing `frontend/src`)

```bash
cd frontend
npm install
npm run build
cd ..
```

### 4. Run the Application

```bash
uvicorn main:app --host 127.0.0.1 --port 8000
```

Open your browser at `http://127.0.0.1:8000` (API docs available at `http://127.0.0.1:8000/docs`).

---

## API Endpoints

| Method | Endpoint                  | Description                                                                     |
| ------ | ------------------------- | ------------------------------------------------------------------------------- |
| `GET`  | `/api/meta`               | Returns supported models, replacement styles, and file extensions               |
| `POST` | `/api/obfuscate/text`     | Anonymizes raw text (`text`, `model`, `style`, `categories`, `gliner_labels`)   |
| `POST` | `/api/obfuscate/file`     | Uploads and anonymizes `.docx`, `.pdf`, or `.txt` files (`multipart/form-data`) |
| `GET`  | `/api/download/{file_id}` | Downloads the reconstructed anonymized document                                 |

---
