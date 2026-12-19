# S3 – Versionado y publicación de imágenes Docker

**Repositorio:** `Ramos_Sebastian_Tarea3`  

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
<img width="975" height="110" alt="image" src="https://github.com/user-attachments/assets/b34a368b-5e09-4b56-8ded-f10e22a35a22" />
<img width="975" height="288" alt="image" src="https://github.com/user-attachments/assets/30024725-e286-40c6-bd11-2b9672873d90" />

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
<img width="975" height="388" alt="image" src="https://github.com/user-attachments/assets/390bf6bd-f6b0-4eb2-93f0-447dbe2c5bbe" />
<img width="975" height="137" alt="image" src="https://github.com/user-attachments/assets/c7e9bd64-ef50-437a-bd50-c39bb60b96e5" />
<img width="975" height="104" alt="image" src="https://github.com/user-attachments/assets/3e452d51-8016-444d-93ea-c8040a84c0af" />
<img width="975" height="193" alt="image" src="https://github.com/user-attachments/assets/3c8ccb8a-5ca5-461b-9857-6b638db371d4" />

## Publicación GHCR
El workflow `.github/workflows/publish.yml` ejecuta las pruebas, construye ambas imágenes, prueba los límites por defecto y publica esas mismas imágenes en GitHub Container Registry (GHCR). No reconstruye una segunda imagen para publicar.

En GitHub, revisar el artefacto `image-digests` y registrar aquí los digest reales:
<img width="975" height="530" alt="image" src="https://github.com/user-attachments/assets/4823ae6c-608f-481f-ba98-06ebf8a9398c" />

- Ejecución de publicación: 

## Evidencia de recuperación
| Escenario | DEV | TEST | Resultado |
|---|---:|---:|---|
| Inicial | v2.0, configurado 5 | v2.0, predeterminado 20 | Ambos responden con sus valores |
| Recuperación | v2.0, configurado 5 | v1.0, predeterminado 10 | Solo TEST cambia; DEV permanece en 5 |


<img width="975" height="301" alt="image" src="https://github.com/user-attachments/assets/086b29a5-ff40-422e-a985-d45e457bd9ec" />

