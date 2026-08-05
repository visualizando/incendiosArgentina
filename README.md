# Incendios en Argentina

Dashboard histórico de detecciones de anomalías térmicas VIIRS en Argentina, construido con Observable Framework.

La aplicación procesa 1.651.166 detecciones entre 2019 y 2026 durante la compilación. El navegador recibe un resumen diario y cuadrículas espaciales anuales, no el CSV original de 136 MB.

## Desarrollo

```sh
cd dashboard
pnpm install
pnpm run dev
```

## Publicación

Cada cambio enviado a `main` construye y publica automáticamente `dashboard/dist` mediante GitHub Pages.

Sitio: https://visualizando.github.io/incendiosArgentina/

Notebook original: https://observablehq.com/@rusosnith/incendios-en-argentina-2020