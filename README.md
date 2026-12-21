# DUNE Collaboration Meeting Poster (27 Jan 2027)

Póster **A0 vertical (841 × 1189 mm)** en LaTeX para el **DUNE Collaboration Meeting (enero 2027)**, basado en el paper NIM-A de sensores FBG recubiertos (*"Millikelvin-Precision Cryogenic Thermometry with Coated Fiber Bragg Gratings for DUNE"*).

Repositorio dedicado y sincronizado con **Overleaf** para coedición entre **V. García** y **S. Benítez**.

## Estructura

```text
poster-CM/
├── main.tex         # Código fuente completo del póster (1 página A0 exacta)
├── figures/
│   ├── fig0_calibration_workflow.pdf
│   ├── fig_sensitivity_vs_area_ratio.pdf
│   ├── fig2_peek4_and_peek2_repeatability.pdf
│   ├── fig_noise_reduction_benchmark.pdf
│   ├── peek4_vs_peek3_rms_histogram_overlaid.pdf
│   ├── setup.jpeg       # Foto del criostato presurizado de LN2 (en uso en tarjeta 1)
│   └── exp_setup.png    # Esquema técnico alternativo del setup (disponible en figures/)
├── .gitignore
└── README.md
```

## Compilar en local (lxplus / Antigravity IDE)

Solo usa paquetes estándar de TeX Live (`fix-cm`, `geometry`, `helvet`, `tikz`, `booktabs`, `enumitem`, etc.):

```bash
pdflatex -interaction=nonstopmode main.tex
```

## Sincronización con Overleaf y Sara Benítez

- En Overleaf, el proyecto ya está vinculado a `garpol/poster-CM` (**Menu → Compiler: pdfLaTeX**, **Main document: `main.tex`**).
- Para traer cambios nuevos hechos en Antigravity IDE / GitHub: **Menu → GitHub → Pull GitHub changes into Overleaf**.
- Para subir cambios hechos en Overleaf a GitHub: **Menu → GitHub → Push Overleaf changes to GitHub**.
- Para compartirlo con Sara: **Share** (arriba a la derecha) → permiso *Can edit*.

## Logos y esquema alternativo

- **Logos pendientes en cabecera:** guarda `dune_logo.png` e `ific_logo.png` (o `.pdf`) en `figures/` y descomenta las líneas `\includegraphics` en el bloque `HEADER BANNER` de `main.tex`.
- **Esquema en lugar de foto del criostato:** en `CARD L1` de `main.tex`, cambia `figures/setup.jpeg` por `figures/exp_setup.png`.
