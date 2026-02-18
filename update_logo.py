import base64
import os
import re

# Caminhos
script_path = r'c:\Users\Giovanna Rodrigues\.gemini\antigravity\scratch\calculadora-consorcio\script.js'
# Voltando para a logo-clean.png que é a usada na Home
logo_path = r'c:\Users\Giovanna Rodrigues\.gemini\antigravity\scratch\calculadora-consorcio\logo-clean.png'

# Verificar existência
if not os.path.exists(script_path):
    print(f"Erro: {script_path} não encontrado.")
    exit(1)

if not os.path.exists(logo_path):
    print(f"Erro: {logo_path} não encontrado.")
    exit(1)

# Ler a nova imagem e converter para base64
with open(logo_path, "rb") as image_file:
    encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
    new_logo_line = f"const LOGO_BASE64 = 'data:image/png;base64,{encoded_string}';"

# Ler o script.js
with open(script_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Substituir a constante
pattern = r"const LOGO_BASE64\s*=\s*['\"].*?['\"];"
match = re.search(pattern, content, re.DOTALL)

if match:
    # Substituir
    new_content = content[:match.start()] + new_logo_line + content[match.end():]
    
    with open(script_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("Sucesso: LOGO_BASE64 restaurada para logo-clean.png.")
else:
    print("Erro: Constante LOGO_BASE64 não encontrada no arquivo.")
