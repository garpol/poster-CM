# DUNE Collaboration Meeting Poster (27 Jan 2027) — v2.0

Póster **A0 vertical (841 × 1189 mm)** en LaTeX con diseño **DUNE Editorial Asymmetric** y paleta oficial del logo DUNE (Navy `#0D253F`, Sky/LAr `#5C9AD2`, Orange `#EC7024`, Amber `#F5A236`), basado en el paper NIM-A de sensores FBG recubiertos.

Coautoras principales: **V. García** y **S. Benítez** (IFIC, CSIC–Universitat de València).

## Estructura

```text
poster-CM/
├── main.tex                         # Póster A0 vertical v2.0 (solo paquetes estándar LaTeX)
├── scripts/
│   └── generate_poster_figures.py   # Regenera las 5 figuras vectoriales "modo póster" (paleta DUNE)
├── figures/
│   ├── dune_logo.png                # Logo oficial DUNE
│   ├── ific_csic_uv_so_banner.png   # Banner oficial CSIC · UV · IFIC · Severo Ochoa
│   ├── setup.jpeg                   # Foto real del criostato de LN2
│   ├── exp_setup.png                # Esquema técnico del setup
│   ├── fig0_calibration_workflow.pdf
│   ├── fig_sensitivity_vs_area_ratio.pdf
│   ├── fig_noise_reduction_benchmark.pdf
│   ├── peek4_vs_peek3_rms_histogram_overlaid.pdf
│   └── fig2_peek4_and_peek2_repeatability.pdf
├── .gitignore
└── README.md
```

## Regenerar las 5 figuras en "modo póster"

El script lee (en modo solo lectura) los datos canónicos de `dune-tms-ana/FBG_Sensitivity_Analysis/` y escribe únicamente dentro de `poster-CM/figures/`:

```bash
/afs/cern.ch/work/v/vgarciap/dune-tms-ana/FBG_Sensitivity_Analysis/.venv-fbg/bin/python \
  scripts/generate_poster_figures.py
```

## Compilar en local y sincronizar con Overleaf

```bash
pdflatex -interaction=nonstopmode main.tex
```

- **Subir cambios a GitHub:** `git push origin main`
- **Traerlos en Overleaf:** **Menu → GitHub → Pull GitHub changes into Overleaf**
- *(Antes de enviar a imprenta en A0, conviene sustituir `figures/dune_logo.png` por una versión vectorial PDF/EPS o PNG de alta resolución si está disponible.)*
