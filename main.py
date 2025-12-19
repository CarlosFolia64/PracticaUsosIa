import json
import os
from dotenv import load_dotenv
from openai import OpenAI
from pypdf import PdfReader
from prompts import SYSTEM_PROMPT

load_dotenv()

PDF_FOLDER = "pdf"

def read_pdf_text(pdf_path: str) -> str:
    reader = PdfReader(pdf_path)
    parts = []
    for page in reader.pages:
        txt = page.extract_text() or ""
        if txt.strip():
            parts.append(txt)
    return "\n\n".join(parts).strip()

def read_text_from_terminal() -> str:
    print("Pega el texto (termina con FIN):")
    lines = []
    while True:
        line = input()
        if line.strip().upper() == "FIN":
            break
        lines.append(line)
    return "\n".join(lines).strip()

def analyze_text(text: str) -> dict:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("No se encontró OPENAI_API_KEY en el archivo .env")

    client = OpenAI(api_key=api_key)

    resp = client.responses.create(
        model="gpt-4.1-mini",
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
    )

    raw = resp.output_text
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"error": "La salida no fue JSON válido", "raw": raw}

def pick_input_mode() -> tuple[str, str]:
    print("\nElige modo:")
    print("1) Pegar texto (FIN para terminar)")
    print("2) Leer PDF desde carpeta 'pdf' (escribe el nombre del archivo)")
    option = input("Opción (1/2): ").strip()

    if option == "2":
        name = input("Nombre del PDF (ej: documento.pdf): ").strip()
        if not name.lower().endswith(".pdf"):
            name += ".pdf"

        pdf_path = os.path.join(PDF_FOLDER, name)

        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"No se encontró el PDF: {pdf_path}")

        text = read_pdf_text(pdf_path)
        if not text:
            raise ValueError("No se pudo extraer texto del PDF (puede ser escaneado o solo imagen).")

        return text, f"PDF: {pdf_path}"

    # default: modo texto
    text = read_text_from_terminal()
    if not text:
        raise ValueError("No se recibió texto.")
    return text, "Texto pegado por terminal"

def main():
    text, source = pick_input_mode()
    result = analyze_text(text)

    print(f"\nFUENTE: {source}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
