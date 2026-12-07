package com.mutxamel.secops.Proyecto.util;

import jakarta.persistence.EntityManager;
import jakarta.persistence.EntityManagerFactory;
import jakarta.persistence.Persistence;

import java.io.IOException;
import java.io.Reader;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.Map;
import java.util.Properties;

public final class GestionPersistencia {

    private static final EntityManagerFactory EMF =
            Persistence.createEntityManagerFactory("up3_pu", leerConfiguracion());

    private GestionPersistencia() { }

    public static EntityManager crearEntityManager() {
        return EMF.createEntityManager();
    }

    public static void cerrar() {
        if (EMF.isOpen()) {
            EMF.close();
        }
    }

    /** Lee config.properties (no versionado) para no escribir la contraseña en persistence.xml. */
    private static Map<String, String> leerConfiguracion() {
        Path ruta = Path.of("config.properties");
        if (!Files.exists(ruta)) {
            // Ejecución desde la raíz del repositorio
            ruta = Path.of("Acceso a datos/UD3/UP3_GestionEmpresa/config.properties");
        }

        Map<String, String> configuracion = new HashMap<>();
        if (!Files.exists(ruta)) {
            return configuracion;
        }

        Properties propiedades = new Properties();
        try (Reader entrada = Files.newBufferedReader(ruta)) {
            propiedades.load(entrada);
        } catch (IOException e) {
            throw new UncheckedIOException("No se puede leer " + ruta, e);
        }

        copiar(propiedades, "db.url", configuracion, "jakarta.persistence.jdbc.url");
        copiar(propiedades, "db.user", configuracion, "jakarta.persistence.jdbc.user");
        copiar(propiedades, "db.password", configuracion, "jakarta.persistence.jdbc.password");
        return configuracion;
    }

    private static void copiar(Properties origen, String claveOrigen,
                               Map<String, String> destino, String claveDestino) {
        String valor = origen.getProperty(claveOrigen);
        if (valor != null) {
            destino.put(claveDestino, valor);
        }
    }
}
