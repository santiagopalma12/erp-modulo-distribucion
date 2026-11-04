-- =============================================================================
-- ESQUEMA RELACIONAL MODULAR: DISTRIBUCIÓN Y DESPACHO (Tribu 2 · Equipo 4)
-- Motor: PostgreSQL 16
-- =============================================================================

CREATE SCHEMA IF NOT EXISTS distribucion;
SET search_path TO distribucion, public;

-- 1. TABLAS MAESTRAS (I4M_*)

CREATE TABLE I4M_VEHICULO (
    veh_id              SERIAL PRIMARY KEY,
    veh_placa           VARCHAR(12) NOT NULL UNIQUE,
    veh_modelo          VARCHAR(80) NOT NULL,
    veh_tipo            VARCHAR(30) NOT NULL,
    veh_cap_kg          NUMERIC(10, 2) NOT NULL CHECK (veh_cap_kg > 0),
    veh_cap_m3          NUMERIC(10, 3) NOT NULL CHECK (veh_cap_m3 > 0),
    veh_odometro_km     NUMERIC(12, 2) NOT NULL DEFAULT 0.00,
    veh_estado          VARCHAR(20) NOT NULL DEFAULT 'DISPONIBLE'
                        CHECK (veh_estado IN ('DISPONIBLE', 'EN_RUTA', 'MANTENIMIENTO', 'INACTIVO')),
    created_at          TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE I4M_CONDUCTOR (
    con_id              SERIAL PRIMARY KEY,
    con_dni             CHAR(8) NOT NULL UNIQUE,
    con_nombres         VARCHAR(120) NOT NULL,
    con_brevete         VARCHAR(20) NOT NULL UNIQUE,
    con_cat_licencia    VARCHAR(10) NOT NULL,
    con_venc_licencia   DATE NOT NULL,
    con_estado          VARCHAR(20) NOT NULL DEFAULT 'DISPONIBLE'
                        CHECK (con_estado IN ('DISPONIBLE', 'EN_RUTA', 'DESCANSO', 'INACTIVO')),
    created_at          TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE I4M_ZONA_TARIFARIA (
    zon_id              SERIAL PRIMARY KEY,
    zon_codigo          VARCHAR(15) NOT NULL UNIQUE,
    zon_ubigeo          CHAR(6) NOT NULL,
    zon_nombre          VARCHAR(100) NOT NULL,
    zon_distrito        VARCHAR(80) NOT NULL,
    zon_tarifa_base     NUMERIC(10, 2) NOT NULL CHECK (zon_tarifa_base >= 0),
    zon_tarifa_kg_extra NUMERIC(10, 2) NOT NULL DEFAULT 0.50
);

CREATE TABLE I4M_COSTO_TARIFA (
    tar_id              SERIAL PRIMARY KEY,
    zon_id              INTEGER NOT NULL REFERENCES I4M_ZONA_TARIFARIA(zon_id),
    tar_peso_min_kg     NUMERIC(10, 2) NOT NULL DEFAULT 0,
    tar_peso_max_kg     NUMERIC(10, 2) NOT NULL,
    tar_monto_flete     NUMERIC(14, 2) NOT NULL CHECK (tar_monto_flete >= 0),
    tar_vigente         BOOLEAN NOT NULL DEFAULT TRUE
);

-- 2. TABLAS TRANSACCIONALES (I4T_*)

CREATE TABLE I4T_DESPACHO (
    des_id              SERIAL PRIMARY KEY,
    des_codigo          VARCHAR(30) NOT NULL UNIQUE,
    ped_sol_cod         VARCHAR(40) NOT NULL,
    idempotency_key     VARCHAR(64) NOT NULL UNIQUE,
    veh_id              INTEGER REFERENCES I4M_VEHICULO(veh_id),
    con_id              INTEGER REFERENCES I4M_CONDUCTOR(con_id),
    zon_id              INTEGER REFERENCES I4M_ZONA_TARIFARIA(zon_id),
    des_ubigeo_destino  CHAR(6) NOT NULL,
    des_dir_destino     VARCHAR(250) NOT NULL,
    des_peso_total_kg   NUMERIC(10, 2) NOT NULL DEFAULT 0.00,
    des_vol_total_m3    NUMERIC(10, 3) NOT NULL DEFAULT 0.000,
    des_costo_flete     NUMERIC(14, 2) NOT NULL DEFAULT 0.00,
    des_km_recorridos   NUMERIC(10, 2) NOT NULL DEFAULT 0.00,
    des_intentos_visita INTEGER NOT NULL DEFAULT 0 CHECK (des_intentos_visita BETWEEN 0 AND 2),
    des_estado          VARCHAR(25) NOT NULL DEFAULT 'PROGRAMADO'
                        CHECK (des_estado IN ('PROGRAMADO', 'EN_CARGA', 'EN_RUTA', 'ENTREGA_PARCIAL', 'ENTREGADO', 'INCIDENCIA', 'DEVUELTO')),
    des_fecha_prog      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    des_fecha_salida    TIMESTAMP,
    des_fecha_cierre    TIMESTAMP
);

CREATE TABLE I4T_DESPACHO_DETALLE (
    det_id              SERIAL PRIMARY KEY,
    des_id              INTEGER NOT NULL REFERENCES I4T_DESPACHO(des_id) ON DELETE CASCADE,
    ped_item_id         VARCHAR(40) NOT NULL,
    det_descripcion     VARCHAR(180) NOT NULL,
    det_cant_solicitada INTEGER NOT NULL CHECK (det_cant_solicitada > 0),
    det_cant_despachada INTEGER NOT NULL CHECK (det_cant_despachada >= 0),
    det_peso_kg         NUMERIC(10, 2) NOT NULL CHECK (det_peso_kg > 0),
    det_volumen_m3      NUMERIC(10, 3) NOT NULL CHECK (det_volumen_m3 > 0)
);

CREATE TABLE I4T_BULTO (
    bul_id              SERIAL PRIMARY KEY,
    des_id              INTEGER NOT NULL REFERENCES I4T_DESPACHO(des_id) ON DELETE CASCADE,
    bul_codigo_qr       VARCHAR(80) NOT NULL UNIQUE,
    bul_peso_kg         NUMERIC(10, 2) NOT NULL CHECK (bul_peso_kg > 0),
    bul_volumen_m3      NUMERIC(10, 3) NOT NULL CHECK (bul_volumen_m3 > 0),
    bul_estado          VARCHAR(20) NOT NULL DEFAULT 'EMPACADO'
                        CHECK (bul_estado IN ('EMPACADO', 'CARGADO', 'ENTREGADO', 'DEVUELTO'))
);

CREATE TABLE I4T_GUIA_REMISION (
    gre_id              SERIAL PRIMARY KEY,
    des_id              INTEGER NOT NULL UNIQUE REFERENCES I4T_DESPACHO(des_id),
    gre_serie           VARCHAR(4) NOT NULL DEFAULT 'T001',
    gre_correlativo     VARCHAR(12) NOT NULL,
    gre_comprobante_ref VARCHAR(30) NOT NULL,
    gre_cdr_codigo      VARCHAR(10) NOT NULL,
    gre_cdr_mensaje     VARCHAR(250) NOT NULL,
    gre_hash_qr         VARCHAR(128) NOT NULL,
    gre_estado_sunat    VARCHAR(20) NOT NULL DEFAULT 'ACEPTADO'
                        CHECK (gre_estado_sunat IN ('PENDIENTE', 'ACEPTADO', 'RECHAZADO')),
    gre_fecha_emision   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE I4T_SEGUIMIENTO (
    seg_id              SERIAL PRIMARY KEY,
    des_id              INTEGER NOT NULL REFERENCES I4T_DESPACHO(des_id) ON DELETE CASCADE,
    seg_latitud         NUMERIC(10, 6) NOT NULL,
    seg_longitud        NUMERIC(10, 6) NOT NULL,
    seg_evento          VARCHAR(40) NOT NULL,
    seg_eta_minutos     INTEGER,
    seg_observacion     VARCHAR(250),
    seg_timestamp       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE I4T_ENTREGA_POD (
    pod_id              SERIAL PRIMARY KEY,
    des_id              INTEGER NOT NULL UNIQUE REFERENCES I4T_DESPACHO(des_id),
    pod_receptor_dni    CHAR(8) NOT NULL,
    pod_receptor_nombre VARCHAR(120) NOT NULL,
    pod_firma_hash      VARCHAR(128) NOT NULL,
    pod_foto_url        VARCHAR(255) NOT NULL,
    pod_latitud         NUMERIC(10, 6) NOT NULL,
    pod_longitud        NUMERIC(10, 6) NOT NULL,
    pod_inmutable       BOOLEAN NOT NULL DEFAULT TRUE,
    pod_fecha_entrega   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 3. PATRÓN TRANSACTIONAL OUTBOX (I4T_EVENTO)

CREATE TABLE I4T_EVENTO (
    evt_id              SERIAL PRIMARY KEY,
    des_id              INTEGER REFERENCES I4T_DESPACHO(des_id),
    evt_tipo            VARCHAR(40) NOT NULL
                        CHECK (evt_tipo IN ('DESPACHO_INICIADO', 'ENTREGA_CONFORME', 'INCIDENCIA_REINTENTO', 'DESPACHO_FALLIDO')),
    evt_modulo_destino  VARCHAR(50) NOT NULL,
    evt_payload         JSONB NOT NULL,
    evt_estado          VARCHAR(20) NOT NULL DEFAULT 'PENDIENTE'
                        CHECK (evt_estado IN ('PENDIENTE', 'PUBLICADO', 'FALLIDO')),
    evt_reintentos      INTEGER NOT NULL DEFAULT 0,
    created_at          TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    published_at        TIMESTAMP
);

-- 4. TRIGGER AUTOMÁTICO DE ODÓMETRO AL COMPLETAR DESPACHO

CREATE OR REPLACE FUNCTION fn_actualizar_odometro_vehiculo()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.des_estado = 'ENTREGADO' AND OLD.des_estado IS DISTINCT FROM 'ENTREGADO' THEN
        UPDATE I4M_VEHICULO
        SET veh_odometro_km = veh_odometro_km + COALESCE(NEW.des_km_recorridos, 0),
            veh_estado = 'DISPONIBLE'
        WHERE veh_id = NEW.veh_id;

        UPDATE I4M_CONDUCTOR
        SET con_estado = 'DISPONIBLE'
        WHERE con_id = NEW.con_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_actualizar_odometro
AFTER UPDATE ON I4T_DESPACHO
FOR EACH ROW
EXECUTE FUNCTION fn_actualizar_odometro_vehiculo();
