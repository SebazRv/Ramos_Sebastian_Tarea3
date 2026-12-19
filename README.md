# S3 – Versionado y publicación de imágenes Docker

**Repositorio:** `Apellido_Nombre_Tarea3`  
**Continuidad:** conserva el portal de pedidos y las pruebas de la Tarea 2.

## Funcionalidad
- `GET /salud`: HTTP 200 y `estado: activo`.
- `GET /pedidos/limite`: devuelve el límite configurado.
- Versión `1.0`: valor predeterminado 10 pedidos.
- Versión `2.0`: valor predeterminado 20 pedidos.
- `LIMITE_PEDIDOS` explícito sobrescribe el valor predeterminado de la versión.
- `MAINTENANCE_MODE` debe permanecer en `false`.

## Construcción y prueba local
```powershell
python -m unittest discover -s tests -v
docker build --build-arg APP_VERSION=1.0 -t portal-pedidos:1.0 .
docker build --build-arg APP_VERSION=2.0 -t portal-pedidos:2.0 .
```

## Escenarios requeridos
Ejecutar en dos terminales/contenedores separados:
```powershell
docker run -d --name dev -p 8081:8080 -e APP_VERSION=2.0 -e LIMITE_PEDIDOS=5 portal-pedidos:2.0
docker run -d --name test -p 8082:8080 -e APP_VERSION=2.0 portal-pedidos:2.0
curl.exe http://localhost:8081/pedidos/limite
curl.exe http://localhost:8082/pedidos/limite
```
Resultado inicial: DEV=5 y TEST=20.

Recuperar únicamente TEST, sin reconstruir ni modificar DEV:
```powershell
docker rm -f test
docker run -d --name test -p 8082:8080 -e APP_VERSION=1.0 portal-pedidos:1.0
curl.exe http://localhost:8081/pedidos/limite
curl.exe http://localhost:8082/pedidos/limite
```
Resultado recuperado: DEV=5 y TEST=10. La recuperación usa la imagen `1.0` ya construida y publicada.

## Publicación GHCR
El workflow `.github/workflows/publish.yml` ejecuta las pruebas, construye ambas imágenes, prueba los límites por defecto y publica esas mismas imágenes en GitHub Container Registry (GHCR). No reconstruye una segunda imagen para publicar.

En GitHub, revisar el artefacto `image-digests` y registrar aquí los digest reales:
- Imagen `1.0`: **[PEGAR DIGEST REAL]**
- Imagen `2.0`: **[PEGAR DIGEST REAL]**
- Ejecución de publicación: **[PEGAR URL REAL DE ACTIONS]**

## Evidencia de recuperación
| Escenario | DEV | TEST | Resultado |
|---|---:|---:|---|
| Inicial | v2.0, configurado 5 | v2.0, predeterminado 20 | Ambos responden con sus valores |
| Recuperación | v2.0, configurado 5 | v1.0, predeterminado 10 | Solo TEST cambia; DEV permanece en 5 |

Pegar aquí el enlace real de la ejecución de GitHub Actions.
