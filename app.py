from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import google.generativeai as genai
import re
import asyncio
import textwrap

app = FastAPI()

# aktifkan CORS supaya bisa diakses React
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# masukkan API key
genai.configure(api_key="AIzaSyBNsJSb-LMw3pxIDt7nJ0fY2jjydqG1ppc")

class ChatRequest(BaseModel):
    prompt: str

def clean_markdown(text: str) -> str:
    """
    Hapus ** dan ganti bullet '*' menjadi '-'.
    Tetap pertahankan numbering (1., 2., dst) dan tambahkan indentasi
    untuk baris lanjutan setelah bullet supaya rapi.
    """
    # hapus bold
    text = text.replace("**", "")
    # ganti '*' di awal baris dengan '-'
    text = re.sub(r"^\s*\*\s+", "- ", text, flags=re.MULTILINE)
    
    lines = text.splitlines()
    formatted_lines = []
    
    for line in lines:
        stripped = line.lstrip()
        # cek apakah baris diawali angka + titik (misal "1.") atau bullet "-"
        number_match = re.match(r"^(\d+\.)\s+(.*)", stripped)
        bullet_match = re.match(r"^-\s+(.*)", stripped)
        
        if number_match:
            num, content = number_match.groups()
            wrapped = textwrap.fill(content, width=80, subsequent_indent="    ")
            formatted_lines.append(f"{num} {wrapped}")
        elif bullet_match:
            content = bullet_match.group(1)
            wrapped = textwrap.fill(content, width=80, subsequent_indent="    ")
            formatted_lines.append(f"- {wrapped}")
        else:
            formatted_lines.append(line)
    
    return "\n".join(formatted_lines).strip()

@app.post("/chat")
async def chat(request: ChatRequest):
    model = genai.GenerativeModel("gemini-2.5-flash-lite")
    
    # panggil model secara async supaya FastAPI tidak hang
    response = await asyncio.to_thread(model.generate_content, request.prompt)
    
    # bersihkan markdown & format bullet rapi
    clean_text = clean_markdown(response.text)
    
    return {"reply": clean_text}
