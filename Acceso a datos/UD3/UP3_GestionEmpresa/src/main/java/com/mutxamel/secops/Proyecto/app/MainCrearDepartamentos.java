package com.mutxamel.secops.Proyecto.app;

import com.mutxamel.secops.Proyecto.modelo.Departamento;
import com.mutxamel.secops.Proyecto.util.GestionPersistencia;
import jakarta.persistence.EntityManager;
import jakarta.persistence.EntityTransaction;

public class MainCrearDepartamentos {

    public static void main(String[] args) {
        EntityManager em = GestionPersistencia.crearEntityManager();
        EntityTransaction tx = null;
        try {
            tx = em.getTransaction();
            tx.begin();

            Departamento dep1 = new Departamento("I+D");
            em.persist(dep1);

            Departamento dep2 = new Departamento("MARKETING");
            em.persist(dep2);

            Departamento dep3 = new Departamento("SISTEMAS");
            em.persist(dep3);

            tx.commit();
            System.out.printf("Creados: %s | %s | %s%n", dep1, dep2, dep3);
        } catch (Exception e) {
            // Reto 1: al repetir la ejecución salta la restricción UNIQUE
            if (tx != null && tx.isActive()) {
                tx.rollback();
                System.out.println("Rollback: no se ha guardado ningún departamento.");
            }
            e.printStackTrace();
        } finally {
            em.close();
            GestionPersistencia.cerrar();
        }
    }
}
