# Presentación en HTML

Versión animada de la [presentación en PowerPoint](../assets/presentation/Fabric_as_Code_SDD_Fabric_Christmas_Presents_2026.pptx). Se publica en <https://davidop.github.io/fabric-as-code-sdd/> con el workflow [`pages`](../.github/workflows/pages.yml).

No hay compilación ni dependencias que instalar, y funciona sin conexión:

```bash
python -m http.server 8000 --directory slides
```

| Tecla | Acción |
|---|---|
| `→` / `←` | Paso siguiente o anterior |
| `S` | Vista del orador, con las notas |
| `O` | Todas las diapositivas |
| `F` | Pantalla completa |

Las bombillas de la guirnalda también llevan a cada diapositiva. Para guardar un PDF, abre la página con `?print-pdf` e imprime desde Chrome o Edge.

## Cómo está hecha

- `index.html`: el contenido y las notas. `data-steps="3"` en una sección añade tres pasos, y `data-at="2"` activa un elemento en el segundo.
- `styles.css`: diseño y animaciones. Respeta la preferencia de movimiento reducido del sistema.
- `deck.js`: pasos, guirnalda, nieve y efectos de texto.
- `vendor/reveal/`: [reveal.js](https://revealjs.com) 5.2.1, licencia MIT.
- `fonts/`: Gabarito y Atkinson Hyperlegible, licencia OFL.

El PowerPoint y el HTML son dos archivos independientes: si cambias el contenido de uno, cambia también el otro.
