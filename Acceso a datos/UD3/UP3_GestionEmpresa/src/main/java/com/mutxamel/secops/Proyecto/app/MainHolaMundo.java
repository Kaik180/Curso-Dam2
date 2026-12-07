package com.mutxamel.secops.Proyecto.app;

import com.mutxamel.secops.Proyecto.util.GestionPersistencia;
import jakarta.persistence.EntityManager;

public class MainHolaMundo {

    public static void main(String[] args) {
        EntityManager em = GestionPersistencia.crearEntityManager();
        try {
            Object resultado = em.createNativeQuery("SELECT 1")
                    .getSingleResult();

            System.out.println("PostgreSQL responde: " + resultado);
            System.out.println("¡Hola mundo desde Hibernate!");
        } finally {
            em.close();
            GestionPersistencia.cerrar();
        }
    }
}
