# Portadas de Historias Destacadas (SVG)

6 íconos coherentes con la marca "Vive Viajando". Mismo fondo, mismo trazo, mismo acento amarillo.

| Archivo | Destacada | Nombre sugerido en Instagram |
|---|---|---|
| `01-cancun.svg` | Cancún | `Cancún` |
| `02-punta-cana.svg` | Punta Cana | `Punta Cana` |
| `03-miami.svg` | Miami | `Miami` |
| `04-buenos-aires.svg` | Buenos Aires | `Buenos Aires` |
| `05-testimonios.svg` | Testimonios | `Testimonios` |
| `06-como-reservo.svg` | Cómo reservar | `Cómo reservo` |

## Cómo subirlos a Instagram

Instagram no acepta SVG directamente. Hay que convertir cada archivo a **PNG o JPG cuadrado de 1080 × 1080**.

### Opción A — desde el navegador (sin instalar nada)

1. Abre https://cloudconvert.com/svg-to-png
2. Sube el SVG.
3. En "Options" pon **Width: 1080**, **Height: 1080**.
4. Convierte y descarga el PNG.
5. Repite con los 6 archivos.

### Opción B — desde línea de comandos (si tienes ImageMagick o Inkscape)

```bash
# Con Inkscape (mejor calidad)
for f in branding/instagram/highlights-covers/*.svg; do
  inkscape "$f" --export-type=png --export-width=1080 --export-height=1080
done

# Con ImageMagick
for f in branding/instagram/highlights-covers/*.svg; do
  magick -background none -density 300 "$f" -resize 1080x1080 "${f%.svg}.png"
done
```

### Opción C — desde el celular

1. Abre el SVG en **Canva** (puedes importar SVG).
2. Descarga como PNG 1080×1080.

## Cómo aplicarlos como portada

1. En la app de Instagram → perfil → toca una destacada existente → **...** (menú) → **Editar destacada**.
2. En **Portada**, toca **Editar portada** → pestaña del ícono de imagen → elige la foto del PNG convertido desde tu galería.
3. Centra la imagen (no hace falta recortar — ya está diseñada para el círculo).
4. Guarda.

Para crear una destacada nueva: Perfil → **+ Nueva** → elige stories (si no hay, publica una story temporal) → selecciona portada desde galería.

## Vista previa rápida

Abre cualquier `.svg` directamente en el navegador (Chrome, Firefox) arrastrándolo a una pestaña — se renderiza al instante sin conversión.
