# Our Little Rose

Rosa 3D de partículas generada con Python + NumPy y visualizada con Three.js + Vite.

## Requisitos
- Python 3.10+
- Node.js LTS

## Ejecutar

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install numpy
python python/generate_rose.py
npm install
npm run dev
```

Abre la URL local que Vite muestra en la terminal.

## Compilar

```bash
npm run build
npm run preview
```

La carpeta `dist/` contiene el sitio compilado. Para GitHub Pages, configura `base: './'` en `vite.config.js` y publica `dist/` con GitHub Actions o el flujo de Pages.
