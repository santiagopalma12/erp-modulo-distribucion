-- =============================================================================
-- DATOS SEMILLA (SEEDERS) — MÓDULO DE DISTRIBUCIÓN Y DESPACHO (AREQUIPA)
-- =============================================================================

SET search_path TO distribucion, public;

-- Flota vehicular propia (I4M_VEHICULO)
INSERT INTO I4M_VEHICULO (veh_placa, veh_modelo, veh_tipo, veh_cap_kg, veh_cap_m3, veh_odometro_km, veh_estado) VALUES
('V1A-842', 'Hyundai H100', 'Furgoneta', 800.00, 5.500, 45210.50, 'DISPONIBLE'),
('V2B-915', 'Isuzu NPR', 'Camion Ligero', 3500.00, 18.000, 81340.00, 'DISPONIBLE'),
('V3C-401', 'Mitsubishi Canter', 'Camion Mediano', 5000.00, 24.000, 112050.75, 'DISPONIBLE'),
('V4D-229', 'Toyota Hilux Cargo', 'Pick-up', 1000.00, 3.200, 28900.00, 'MANTENIMIENTO');

-- Conductores habilitados MTC (I4M_CONDUCTOR)
INSERT INTO I4M_CONDUCTOR (con_dni, con_nombres, con_brevete, con_cat_licencia, con_venc_licencia, con_estado) VALUES
('45891234', 'Carlos Alberto Mendoza Quispe', 'Q45891234', 'A-IIb', '2028-06-30', 'DISPONIBLE'),
('47123980', 'Luis Miguel Mamani Condori', 'Q47123980', 'A-IIIc', '2027-11-15', 'DISPONIBLE'),
('43901122', 'Jorge Luis Huamani Ccahuana', 'Q43901122', 'A-IIb', '2028-03-20', 'DISPONIBLE');

-- Zonas tarifarias de Arequipa con UBIGEO oficial (I4M_ZONA_TARIFARIA)
INSERT INTO I4M_ZONA_TARIFARIA (zon_codigo, zon_ubigeo, zon_nombre, zon_distrito, zon_tarifa_base, zon_tarifa_kg_extra) VALUES
('ZON-AQP-01', '040101', 'Zona 1 - Centro Histórico', 'Arequipa (Cercado)', 18.00, 0.40),
('ZON-AQP-02', '040103', 'Zona 1 - Cayma Residencial', 'Cayma', 22.00, 0.45),
('ZON-AQP-03', '040104', 'Zona 2 - Cerro Colorado Norte', 'Cerro Colorado', 26.00, 0.50),
('ZON-AQP-04', '040129', 'Zona 2 - José Luis Bustamante', 'J.L. Bustamante y Rivero', 20.00, 0.45),
('ZON-AQP-05', '040128', 'Zona 3 - Yura Industrial', 'Yura', 42.00, 0.70);

-- Costos de flete por rango de peso (I4M_COSTO_TARIFA)
INSERT INTO I4M_COSTO_TARIFA (zon_id, tar_peso_min_kg, tar_peso_max_kg, tar_monto_flete, tar_vigente) VALUES
(1, 0.00, 50.00, 18.00, TRUE),
(1, 50.01, 500.00, 45.00, TRUE),
(2, 0.00, 50.00, 22.00, TRUE),
(2, 50.01, 500.00, 52.00, TRUE),
(3, 0.00, 100.00, 35.00, TRUE),
(4, 0.00, 100.00, 28.00, TRUE),
(5, 0.00, 500.00, 85.00, TRUE);
