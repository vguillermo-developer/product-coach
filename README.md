# Product Coach

De una idea a un cambio aceptado: un conjunto de instrucciones, roles y herramientas
de IA para definir, construir, revisar y validar productos. Hablas con Product Coach;
él coordina el equipo.

## Entender cómo funciona

**[Guía visual en la web](https://vguillermo-developer.github.io/product-coach/)**
— disponible cuando se active y publique GitHub Pages según los pasos siguientes.

La guía explica el flujo, los roles, PID y PRD y un ejemplo. Es una sola página,
sin JavaScript, dependencias ni compilación.

Para verla **sin publicar**, descarga o clona este repositorio y abre
[`docs/guide/index.html`](docs/guide/index.html) en tu navegador.
GitHub muestra el código del HTML al abrir ese archivo, no la página renderizada.
El contenido y el estilo funcionan sin red; los enlaces a fuentes requieren conexión.

## Publicar con GitHub Pages

1. En el repositorio de GitHub, selecciona **Settings → Pages → Build and deployment
   → Source: GitHub Actions**.
2. Integra y sube los cambios a `main` cuando autorices su publicación.
3. En **Actions**, comprueba el workflow **Publicar guía**. Si los archivos ya estaban
   subidos antes de activar Pages, usa **Run workflow** seleccionando `main`.

El workflow [`.github/workflows/pages.yml`](.github/workflows/pages.yml) publica
**sólo `docs/guide`**, sin build y sin copiar el resto del repositorio. No despliega
pull requests ni otras ramas. La URL resultante aparece en el despliegue de Actions;
con el nombre actual del repositorio será `https://vguillermo-developer.github.io/product-coach/`.

Estos archivos preparan la publicación; no activan Pages ni publican nada por sí
solos desde tu entorno local.

## Fuentes y desarrollo

- [Especificación del producto](docs/product/v4/PID.md)
- [Flujos](workflows/README.md) y [roles](agents/INDEX.md)
- [Instalación y uso de adaptadores](dist/README.md)
- Pruebas de la guía: `python3 -B -m unittest tests.test_static_guide -v`

Para actualizar la guía, edita directamente `docs/guide/index.html`.
