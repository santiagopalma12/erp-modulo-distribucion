# UNIVERSIDAD NACIONAL DE SAN AGUSTÍN DE AREQUIPA
## FACULTAD DE INGENIERÍA DE PRODUCCIÓN Y SERVICIOS
### ESCUELA PROFESIONAL DE INGENIERÍA DE SISTEMAS

**ASIGNATURA:** FUNDAMENTOS DE SISTEMAS DE INFORMACIÓN (2026-B)  
**DOCENTE:** Mg. Juan Carlos Juárez Bueno  
**TEMA:** INFORME TÉCNICO Y ARQUITECTURAL DE INICIO DE PROYECTO — MÓDULO DE DISTRIBUCIÓN Y DESPACHO  
**TRIBU:** Tribu 2: Ingresos · **Equipo 4**  

---

### Integrantes del Equipo

| Integrante / Alumno | Rol en la Metodología | Responsabilidades Principales | Correo Institucional |
| :--- | :--- | :--- | :--- |
| **Palma Apaza, Santiago Enrique** | **Product Owner & Frontend** | Gestión del backlog de producto, especificación de requerimientos e historias de usuario, interfaz de usuario en React y coordinación inter-tribu. | `spalmaa@unsa.edu.pe` |
| **Chipana Jerónimo, Germán Arturo** | **Arquitecto de Software & DevOps** | Definición de patrones de diseño arquitectural (Clean Architecture), modelado C4, diccionario de datos y orquestación con Docker Compose. | `gchipanaj@unsa.edu.pe` |
| **Mejía Rondán, Giovanni Patrick** | **Desarrollador Backend & DB** | Implementación de controladores REST en FastAPI, validaciones tributarias GRE SUNAT y modelado relacional en PostgreSQL. | `gmejiar@unsa.edu.pe` |
| **Baca Calsin, Leonardo Juan José** | **Scrum Master & QA** | Facilitación ágil, seguimiento de entregables, matrices de aseguramiento de calidad (QA) y diseño de casos de prueba. | `lbacac@unsa.edu.pe` |

---

## 1. Introducción y Contexto del Proyecto

El presente informe expone la fundamentación técnica, organizacional y arquitectural del **Módulo de Distribución y Despacho**, desarrollado en el marco del proyecto formativo del **ERP General Universitario** para la asignatura de **Fundamentos de Sistemas de Información (FSI)** de la Universidad Nacional de San Agustín de Arequipa (UNSA).

El sistema ERP institucional se encuentra estructurado en tres grandes tribus de desarrollo: **Tribu 1 (Egresos)**, **Tribu 2 (Ingresos)** y **Tribu 3 (Finanzas)**. El Módulo de Distribución corresponde al **Equipo 4 de la Tribu 2 (Ingresos)**, asumiendo la responsabilidad crítica de gestionar el ciclo de entrega física de bienes comercializados por la organización, asegurando la satisfacción del cliente y el cumplimiento estricto de la normativa tributaria peruana fijada por la SUNAT.

En un sistema ERP moderno, la distribución de mercadería trasciende el simple transporte físico: constituye el nexo transaccional que valida la venta, descuenta los inventarios en almacén y da origen al reconocimiento legal de la cuenta por cobrar. Por consiguiente, el módulo ha sido concebido bajo los principios de **Clean Architecture** y aislamiento de esquemas en bases de datos relacionales, garantizando su autonomía y su integración ordenada con el ecosistema global del ERP.

---

## 2. Alcance y Dominio del Módulo de Distribución

El subsistema de Distribución abarca desde la recepción de la orden de venta autorizada hasta la liquidación formal del despacho mediante la firma de conformidad del destinatario. Sus procesos esenciales son:

* **Planificación y Consolidación de Carga:** Agrupación de pedidos por zonas geográficas y cálculo de pesos brutos y volúmenes.
* **Gestión de Transportistas y Vehículos:** Asignación de operadores de carga habilitados por el Ministerio de Transportes y Comunicaciones (MTC).
* **Trazabilidad en Ruta:** Seguimiento del estado del despacho en tres fases operativas: `PROGRAMADO`, `EN_TRANSITO` y `ENTREGADO`.
* **Liquidación y Gestión de Incidencias:** Registro de recepciones conformes o reporte de anomalías (averías, cliente ausente o rechazos parciales).

### 2.1 Matriz de Integración con Otros Módulos del ERP

| Módulo Relacionado | Tribu de Origen | Sentido del Flujo | Datos / Evento Transaccional Intercambiado |
| :--- | :--- | :--- | :--- |
| **Ventas y Facturación** | Tribu 2 (Ingresos) | Entrada | Recepción de orden de venta aprobada con datos de cliente, destino y detalle de productos. |
| **Inventario / Almacén** | Operaciones / Logística | Bidireccional | Solicitud de picking, reserva física de mercadería y confirmación de bultos empaquetados. |
| **Cuentas por Cobrar** | Tribu 3 (Finanzas) | Salida | Notificación de entrega conforme para habilitar la liquidación y cobro de factura. |
| **SUNAT (GRE)** | Regulador Externo | Salida / Retorno | Transmisión de comprobante electrónico UBL 2.1 y recepción del CDR de aceptación. |

---

## 3. Cumplimiento de Normativa Tributaria: Guía de Remisión Electrónica (GRE)

Conforme a la **Resolución de Superintendencia N.° 123-2022/SUNAT**, toda movilización de carga comercial en el territorio peruano debe ser sustentada mediante una **Guía de Remisión Electrónica - Remitente (GRE-Remitente)** emitida con anterioridad al inicio del traslado.

### 3.1 Catálogos y Requisitos Técnicos SUNAT
* **Comprobante Tipo 09:** Guía de Remisión Remitente, con serie autorizada `T001` y numeración correlativa de 8 dígitos.
* **Catálogo 18 (Modalidad de Transporte):** Código `01` (Transporte público, tercerizado a empresa de transportes) y Código `02` (Transporte privado, con vehículos de la empresa).
* **Catálogo 20 (Motivo de Traslado):** Código `01` (Venta comercial con entrega a domicilio) o Código `04` (Traslado entre sedes y almacenes internos).
* **Catálogo 03 (Unidades de Medida):** Homologación de unidades físicas, como `KGM` para peso bruto total y `NIU` para unidades estándar.

### 3.2 Resumen Criptográfico Hash SHA-256
El comprobante calcula de manera determinista un hash criptográfico SHA-256 para garantizar la inalterabilidad de la información:

$$\text{Hash}_{\text{GRE}} = \text{SHA256}(\text{RUC}_{\text{Emisor}} \parallel \text{TipoComprobante} \parallel \text{Serie} \parallel \text{Numero} \parallel \text{FechaEmision} \parallel \text{RUC}_{\text{Destinatario}})$$

Este código se incluye en el código de barras bidimensional (QR) de la representación impresa y en la trama XML oficial para validación en ruta ante la Policía Nacional y los inspectores de SUNAT.

---

## 4. Arquitectura de Software y Modelado C4

El módulo implementa los principios de **Clean Architecture**, asegurando que la lógica de negocio y las validaciones tributarias permanezcan independientes de los mecanismos de entrega (API REST) o de persistencia (PostgreSQL).

### 4.1 Diagrama de Contexto del Sistema (C4 Nivel 1)

```text
+-----------------------+              +------------------------------+
|  Operador Logístico   |              |    Cliente / Destinatario    |
| (Planifica despachos) |              | (Firma recepción de entrega) |
+-----------+-----------+              +--------------+---------------+
            |                                         |
            v                                         v
+---------------------------------------------------------------------+
|                     MÓDULO DE DISTRIBUCIÓN (UNSA)                   |
|        Control de Envíos, Asignación de Rutas y Emisión GRE         |
+-----------+-----------------------------+---------------------------+
            |                             |
            v                             v
+-----------------------+              +------------------------------+
| SUNAT (Servicios GRE) |              |   Módulos ERP Integrados     |
| (Valida y emite CDR)  |              | (Ventas, Inventario, Cobro)  |
+-----------------------+              +------------------------------+
```

### 4.2 Diagrama de Secuencia del Flujo de Despacho

```text
Ventas             Distribución Backend           SUNAT Service          Conductor/Cliente
  |                         |                           |                        |
  |-- 1. Orden Venta Aprob ->|                           |                        |
  |                         |-- 2. Asigna Vehículo/Ruta |                        |
  |                         |-- 3. Emite GRE (T001) --->|                        |
  |                         |                           |-- 4. Valida y Acepta ->|
  |                         |<-- 5. CDR Aceptado -------|                        |
  |                         |                                                    |
  |                         |-- 6. Pasa a 'EN_TRANSITO' ------------------------>|
  |                         |                                                    |-- 7. Entrega Mercadería
  |                         |<-- 8. Confirma Entrega ('ENTREGADO') --------------|
  |                         |                                                    |
  |<-- 9. Notifica Cierre --|                                                    |
```

### 4.3 Estructura del Proyecto

```text
/
├── backend/
├── frontend/
├── database/
├── docs/
└── tests/
```

---

## 5. Diseño de Base de Datos y Diccionario Preliminar

Para garantizar la autonomía del módulo y prevenir conflictos de nombres con las demás tribus, el subsistema se almacena en el esquema aislado `distribucion` dentro de PostgreSQL (`CREATE SCHEMA IF NOT EXISTS distribucion;`).

### 5.1 Tabla: `distribucion.despachos`

| Campo | Tipo de Dato | Restricción | Descripción |
| :--- | :--- | :--- | :--- |
| `id` | `SERIAL` | PK, NOT NULL | Identificador único autoincremental de la orden de despacho. |
| `codigo_despacho` | `VARCHAR(20)` | UNIQUE, NOT NULL | Código correlativo de despacho (ej. `DSP-2026-0001`). |
| `pedido_venta_id` | `INT` | NULLABLE | Referencia a la orden de venta origen (Tribu 2 - Ingresos). |
| `cliente_id` | `INT` | NOT NULL | Identificador del cliente receptor. |
| `cliente_razon_social` | `VARCHAR(150)` | NOT NULL | Nombre o razón social del cliente destinatario. |
| `cliente_documento` | `VARCHAR(15)` | NOT NULL | RUC o DNI del cliente. |
| `estado` | `VARCHAR(20)` | CHECK, NOT NULL | `PROGRAMADO`, `EN_TRANSITO`, `ENTREGADO`, `INCIDENCIA`, `CANCELADO`. |
| `fecha_programada` | `DATE` | NOT NULL | Fecha planificada para la salida de almacén. |
| `fecha_salida` | `TIMESTAMP` | NULLABLE | Fecha y hora exacta de salida. |
| `fecha_entrega` | `TIMESTAMP` | NULLABLE | Fecha y hora de recepción confirmada. |
| `transportista_id` | `INT` | FK NULLABLE | Clave foránea hacia `distribucion.transportistas(id)`. |
| `vehiculo_placa` | `VARCHAR(10)` | NOT NULL | Placa de rodaje autorizada por el MTC. |
| `conductor_nombre` | `VARCHAR(100)` | NOT NULL | Nombres completos del chofer. |
| `conductor_licencia` | `VARCHAR(15)` | NOT NULL | Número de brevete o licencia MTC. |
| `peso_total_kg` | `NUMERIC(10,2)` | CHECK >= 0 | Peso bruto total en kilogramos. |
| `bultos_total` | `INT` | CHECK >= 1 | Cantidad total de paquetes trasladados. |

### 5.2 Tabla: `distribucion.guias_remision`

| Campo | Tipo de Dato | Restricción | Descripción |
| :--- | :--- | :--- | :--- |
| `id` | `SERIAL` | PK, NOT NULL | Identificador único de la guía electrónica. |
| `despacho_id` | `INT` | FK UNIQUE | Relación 1:1 con `distribucion.despachos(id)`. |
| `serie` | `VARCHAR(4)` | NOT NULL | Serie electrónica autorizada SUNAT (ej. `T001`). |
| `numero` | `INT` | NOT NULL | Correlativo numérico de emisión. |
| `tipo_comprobante` | `VARCHAR(2)` | DEFAULT '09' | Catálogo 01 SUNAT (`09` = Guía de Remisión Remitente). |
| `fecha_emision` | `DATE` | NOT NULL | Fecha de generación fiscal del comprobante. |
| `codigo_hash_sunat` | `VARCHAR(64)` | NULLABLE | Resumen hash criptográfico SHA-256. |
| `estado_sunat` | `VARCHAR(20)` | CHECK | `PENDIENTE`, `ACEPTADO`, `RECHAZADO`, `BAJA`. |
| `mensaje_sunat` | `TEXT` | NULLABLE | Mensaje o glosa de respuesta devuelta por SUNAT. |

---

## 6. Evaluación y Justificación Tecnológica

Para responder a la solicitud de los Scrum Masters sobre la definición y votación del stack tecnológico, el Equipo 4 analizó las alternativas y seleccionó las siguientes tecnologías:

| Capa del Sistema | Tecnología Seleccionada | Justificación Técnica |
| :--- | :--- | :--- |
| **Frontend** | **React 18 + TypeScript + Vite + Tailwind CSS** | Compilación instantánea (Vite), seguridad en tipos de datos para prevenir inconsistencias en bultos y pesos (TypeScript), y coherencia con los módulos de Compras y Cuentas por Pagar. |
| **Backend** | **Python 3.11+ / FastAPI** | Alto rendimiento asíncrono (ASGI), documentación interactiva automática en Swagger UI (`/docs`) para facilitar la integración con otras tribus, y agilidad para validación tributaria y generación de tramas SHA-256. |
| **Base de Datos** | **PostgreSQL 16** | Soporte estricto de transacciones ACID, aislamiento por esquemas (`distribucion`) que previene colisiones entre equipos, y columnas JSONB para metadatos de auditoría. |
| **Infraestructura** | **Docker y Docker Compose** | Reproducibilidad total del entorno de desarrollo y pruebas en cualquier máquina con un único comando (`docker compose up`). |
| **Aseguramiento de Calidad** | **pytest + HTTPX** | Ejecución desatendida y veloz de pruebas unitarias sobre las reglas de negocio y pruebas de integración sobre los endpoints HTTP. |

---

## 7. Historias de Usuario para el Primer CRUD (Bloque 3)

* **HU-01: Registrar Orden de Despacho y Emitir GRE:**  
  *Como* encargado de almacén y despacho, *quiero* registrar una orden de despacho a partir de una orden de venta, *para* generar automáticamente la Guía de Remisión Electrónica (GRE-Remitente) con su serie `T001` y código Hash SHA-256 según normativa SUNAT.  
  *Criterios de Aceptación:* Valida formato de placa y brevete MTC, calcula el peso total en kg, y genera la orden en estado `PROGRAMADO` con su comprobante fiscal asociado.

* **HU-02: Consultar Programación de Entregas y Estados en Ruta:**  
  *Como* supervisor logístico, *quiero* consultar y filtrar las órdenes de despacho por estado (`PROGRAMADO`, `EN_TRANSITO`, `ENTREGADO`, `INCIDENCIA`), fecha y cliente, *para* monitorear la puntualidad y trazabilidad de los envíos en tránsito.

* **HU-03: Registrar Entrega en Destino y Actualizar Estado:**  
  *Como* conductor o despachador, *quiero* confirmar la recepción conforme del cliente en destino, *para* liquidar el despacho pasando a estado `ENTREGADO` (registrando `fecha_entrega`) y notificar al módulo de Cuentas por Cobrar para habilitar la facturación.

---

## 8. Estrategia de Versionamiento y Flujo de Trabajo en GitHub

El equipo gestiona el desarrollo de manera centralizada en el repositorio de GitHub:

**URL Oficial:** [https://github.com/santiagopalma12/erp-modulo-distribucion](https://github.com/santiagopalma12/erp-modulo-distribucion)

* **Modelo de Ramas:** Se emplea `main` como rama principal de producción. Las actividades se desarrollan en ramas específicas (`feat/backend`, `feat/frontend`, `feat/base-datos`, `docs/arquitectura`, `test/qa`).
* **Convención de Commits:** Se aplica el estándar **Conventional Commits** (`feat:`, `docs:`, `fix:`, `test:`, `chore:`) con atribución de autoría individual a cada miembro.
* **Gestión por Issues:** Las Historias de Usuario y tareas técnicas se gestionan mediante GitHub Issues con etiquetas formales (`historia-usuario`, `tarea-tecnica`).

---

## 9. Conclusiones

1. Se estableció una fundamentación técnica sólida para el Módulo de Distribución de la Tribu 2 (Ingresos), articulando la logística física con el ciclo comercial del ERP de la UNSA.
2. La arquitectura por capas (Clean Architecture) y el esquema aislado en PostgreSQL garantizan que el equipo desarrolle de manera autónoma sin generar bloqueos con otros equipos.
3. La incorporación de los requisitos tributarios de la Guía de Remisión Electrónica (GRE SUNAT) eleva el rigor profesional del sistema, alineándolo con las normativas legales peruanas vigentes.
